"""Where the model runs.

Local through Ollama by default: private, free, nothing leaves the machine.
That is the point of the project and stays the default.

If an API key is present in the environment, the same calls go to a cloud model
instead. That exists for one reason: so somebody can try this project without
first downloading nine gigabytes of model weights. It is a convenience for
reviewers, not the intended way to run it.

    ANTHROPIC_API_KEY   -> Anthropic Messages API
    OPENAI_API_KEY      -> any OpenAI-compatible endpoint (OPENAI_BASE_URL)
    neither             -> Ollama on localhost (the default)

Zero dependencies here too: urllib and json only.
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5-coder:14b")

ANTHROPIC_KEY = os.environ.get("ANTHROPIC_API_KEY", "").strip()
ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-opus-5")
ANTHROPIC_BASE = os.environ.get(
    "ANTHROPIC_BASE_URL", "https://api.anthropic.com").rstrip("/")

OPENAI_KEY = os.environ.get("OPENAI_API_KEY", "").strip()
OPENAI_BASE = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

TIMEOUT = 900


def provider() -> tuple[str, str]:
    """Which backend is active, and which model it will use."""
    if ANTHROPIC_KEY:
        return "anthropic", ANTHROPIC_MODEL
    if OPENAI_KEY:
        return "openai", OPENAI_MODEL
    return "ollama", OLLAMA_MODEL


def is_local() -> bool:
    return provider()[0] == "ollama"


def describe() -> str:
    """One line for the launcher and the scripts to print."""
    name, model = provider()
    if name == "ollama":
        return f"{model} · local, nothing leaves this machine"
    if name == "anthropic":
        return f"{model} · Anthropic API, notes are sent to the cloud"
    return f"{model} · {OPENAI_BASE}, notes are sent to the cloud"


def _post(url: str, payload: dict, headers: dict) -> dict:
    body = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=body, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:500]
        raise RuntimeError(f"{url} returned {e.code}: {detail}") from None


def _ollama(system: str, user: str, temperature: float) -> str:
    data = _post(
        f"{OLLAMA_URL}/api/chat",
        {
            "model": OLLAMA_MODEL,
            "stream": False,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
            "options": {"temperature": temperature},
        },
        {"Content-Type": "application/json"},
    )
    return data["message"]["content"]


def _anthropic(system: str, user: str) -> str:
    # No temperature: current Claude models reject sampling parameters with a 400.
    # Thinking is on by default and shares the max_tokens budget with the answer,
    # so the budget is generous and the effort low; these are short JSON jobs.
    data = _post(
        f"{ANTHROPIC_BASE}/v1/messages",
        {
            "model": ANTHROPIC_MODEL,
            "max_tokens": 8000,
            "system": system,
            "messages": [{"role": "user", "content": user}],
            "output_config": {"effort": "low"},
        },
        {
            "x-api-key": ANTHROPIC_KEY,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
    )
    if data.get("stop_reason") == "refusal":
        raise RuntimeError("the model declined this request")
    # content is a list of blocks; thinking blocks carry no text.
    return "".join(b.get("text", "") for b in data.get("content", [])
                   if b.get("type") == "text")


def _openai(system: str, user: str, temperature: float) -> str:
    data = _post(
        f"{OPENAI_BASE}/chat/completions",
        {
            "model": OPENAI_MODEL,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
            "temperature": temperature,
        },
        {"Authorization": f"Bearer {OPENAI_KEY}",
         "Content-Type": "application/json"},
    )
    return data["choices"][0]["message"]["content"]


def chat(system: str, user: str, temperature: float = 0.1) -> str:
    """One narrow judgment call. Returns the model's raw text."""
    name, _ = provider()
    if name == "anthropic":
        return _anthropic(system, user)
    if name == "openai":
        return _openai(system, user, temperature)
    return _ollama(system, user, temperature)


def chat_json(system: str, user: str, temperature: float = 0.1) -> dict:
    """chat(), then pull the JSON object out of whatever the model wrapped it in."""
    raw = chat(system, user, temperature)
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        raise ValueError(f"no JSON in model output:\n{raw[:500]}")
    return json.loads(match.group())


def available_models() -> list[str] | None:
    """Installed Ollama models, or None when Ollama is unreachable.

    Returns a single-item list on cloud backends: there is nothing to install.
    """
    name, model = provider()
    if name != "ollama":
        return [model]
    try:
        with urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=3) as r:
            return [m["name"] for m in json.load(r).get("models", [])]
    except Exception:
        return None
