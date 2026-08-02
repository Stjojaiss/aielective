#!/usr/bin/env python3
"""Second Brain — plug and play launcher.

One friendly menu for the whole system. It checks that Ollama is running,
lets you pick a model, and runs the ingest / curate / ask / web UI steps
for you, so you never have to remember a command.

    python3 start.py

Zero dependencies: standard library only, same as the rest of the project.
"""
from __future__ import annotations

import getpass
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

# An API key pasted at the prompt lives here for this session only.
# It is deliberately never written to disk.
CLOUD_ENV: dict[str, str] = {}

ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / "scripts"
INBOX = ROOT / "inbox"
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
PORT = 8765

# Models we suggest, best first. The 14b is the sweet spot on a laptop;
# the 3b is the fallback for a machine with little memory.
RECOMMENDED = ["qwen2.5-coder:14b", "qwen2.5:3b"]
IMPORT_TYPES = {".md", ".txt", ".pdf", ".docx", ".rtf", ".html",
                ".pptx", ".png", ".jpg", ".jpeg", ".webp"}

# ---- small terminal helpers ------------------------------------------------
BOLD, DIM, BLUE, GREEN, RED, END = (
    "\033[1m", "\033[2m", "\033[94m", "\033[92m", "\033[91m", "\033[0m")


def say(msg: str = "") -> None:
    print(msg)


def ask(prompt: str) -> str:
    try:
        return input(f"{BLUE}{prompt}{END} ").strip()
    except (EOFError, KeyboardInterrupt):
        say()
        return ""


# ---- Ollama ----------------------------------------------------------------
def ollama_models() -> list[str] | None:
    """Return installed model names, or None if Ollama is not reachable."""
    try:
        with urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=3) as r:
            data = json.load(r)
        return [m["name"] for m in data.get("models", [])]
    except (urllib.error.URLError, OSError, ValueError):
        return None


def ollama_hint() -> None:
    say(f"{RED}Ollama is not running.{END} It is what runs the AI model on your own machine.")
    say()
    say("  1. Install it once from  https://ollama.com  (free, no account).")
    say("  2. Start it:  " + BOLD + "ollama serve" + END + "   (or just open the Ollama app)")
    say(f"  3. Pull the recommended model:  {BOLD}ollama pull {RECOMMENDED[0]}{END}")
    say()
    say("Then run this launcher again. Nothing else to set up.")


def pull_model(name: str) -> bool:
    if not shutil.which("ollama"):
        say(f"{RED}The 'ollama' command was not found.{END} Install from https://ollama.com first.")
        return False
    say(f"Downloading {BOLD}{name}{END}. This happens once and can take a few minutes.")
    return subprocess.run(["ollama", "pull", name]).returncode == 0


def choose_model(installed: list[str]) -> str:
    """Pick a model, defaulting to the best recommended one that is installed."""
    for rec in RECOMMENDED:
        if rec in installed:
            return rec
    # nothing recommended installed: offer to pull the top pick
    say(f"{DIM}No recommended model is installed yet.{END}")
    if ask(f"Download the recommended model {RECOMMENDED[0]} now? [Y/n]").lower() in ("", "y", "yes"):
        if pull_model(RECOMMENDED[0]):
            return RECOMMENDED[0]
    return installed[0] if installed else RECOMMENDED[0]


def model_menu(installed: list[str], current: str) -> str:
    say()
    say(f"{BOLD}Choose a model{END}   (running locally through Ollama)")
    for i, m in enumerate(installed, 1):
        tag = f"  {GREEN}recommended{END}" if m == RECOMMENDED[0] else (
            f"  {DIM}light, for low memory{END}" if m == RECOMMENDED[1] else "")
        star = "*" if m == current else " "
        say(f"  {star}{i}) {m}{tag}")
    say(f"   0) pull a different model by name")
    pick = ask("Number:")
    if pick == "0":
        name = ask("Model name to pull (e.g. llama3.1:8b):")
        if name and pull_model(name):
            return name
        return current
    if pick.isdigit() and 1 <= int(pick) <= len(installed):
        return installed[int(pick) - 1]
    return current


# ---- actions ---------------------------------------------------------------
def run_script(name: str, model: str, *args: str) -> None:
    env = {**os.environ, **CLOUD_ENV, "OLLAMA_MODEL": model}
    subprocess.run([sys.executable, str(SCRIPTS / name), *args], env=env)


def do_import(model: str) -> None:
    src = ask("Folder to import notes from (drag it into the terminal):").strip().strip("'\"")
    if not src:
        return
    folder = Path(src).expanduser()
    if not folder.is_dir():
        say(f"{RED}Not a folder:{END} {folder}")
        return
    INBOX.mkdir(exist_ok=True)
    copied = 0
    for p in folder.rglob("*"):
        if p.is_file() and p.suffix.lower() in IMPORT_TYPES:
            dest = INBOX / p.name
            n = 1
            while dest.exists():
                dest = INBOX / f"{p.stem}-{n}{p.suffix}"
                n += 1
            shutil.copy2(p, dest)
            copied += 1
    say(f"{GREEN}Copied {copied} file(s) into inbox/.{END}")
    if copied and ask("Ingest them into the vault now? [Y/n]").lower() in ("", "y", "yes"):
        run_script("ingest.py", model)


def do_ask(model: str) -> None:
    say(f"{DIM}Ask anything your vault might know. Empty line returns to the menu.{END}")
    while True:
        q = ask("?")
        if not q:
            return
        run_script("query.py", model, q)


def do_serve() -> None:
    say(f"Opening the web UI at {BOLD}http://localhost:{PORT}{END} . Press Ctrl-C to stop it.")
    try:
        webbrowser.open(f"http://localhost:{PORT}")
    except Exception:
        pass
    try:
        subprocess.run([sys.executable, str(SCRIPTS / "serve.py")])
    except KeyboardInterrupt:
        say("\nStopped the web UI.")


# ---- cloud fallback --------------------------------------------------------
def cloud_key() -> str | None:
    """The API key in play, if any. Environment first, then this session."""
    for var in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY"):
        value = CLOUD_ENV.get(var) or os.environ.get(var, "")
        if value.strip():
            return var
    return None


def offer_cloud_key() -> bool:
    """Let someone try the project without a 9 GB download. Session only."""
    say()
    say(f"{BOLD}No local model, no problem.{END} You can paste an API key instead and")
    say("try the project right now. Two things to know before you do:")
    say(f"  {DIM}· The key is used for this session only and is never written to disk.{END}")
    say(f"  {DIM}· In this mode your notes ARE sent to that provider. Fine for the")
    say(f"    demo vault shipped here; use the local setup for your own notes.{END}")
    say()
    say(f"{DIM}Accepted: an Anthropic key (sk-ant-...) or an OpenAI-compatible key.{END}")
    key = getpass.getpass("Paste a key (or press Enter to skip): ").strip()
    if not key:
        return False
    var = "ANTHROPIC_API_KEY" if key.startswith("sk-ant-") else "OPENAI_API_KEY"
    CLOUD_ENV[var] = key
    say(f"{DIM}Key accepted for this session ({var}).{END}")
    return True


# ---- main loop -------------------------------------------------------------
def main() -> None:
    say()
    say(f"{BOLD}A Second Brain That Maintains Itself{END}")
    if cloud_key():
        say(f"{DIM}Running against a cloud model. Your notes are sent to that "
            f"provider.{END}")
    else:
        say(f"{DIM}Local, private, yours. Nothing leaves this machine.{END}")

    if cloud_key():
        run_menu(f"cloud model via {cloud_key()}")
        return

    installed = ollama_models()
    if installed is None:
        say()
        ollama_hint()
        if offer_cloud_key():
            run_menu(f"cloud model via {cloud_key()}")
        return
    if not installed:
        say(f"\n{DIM}No models installed yet.{END}")
        pull_model(RECOMMENDED[0])
        installed = ollama_models() or []

    model = choose_model(installed)
    run_menu(model, installed)


def run_menu(model: str, installed: list[str] | None = None) -> None:
    say()
    say(f"{DIM}The vault already contains notes, so you can try 4) Ask a question right away.{END}")
    say(f"{DIM}To add your own: drop files in inbox/ and pick 1, or use 2) Import.{END}")

    while True:
        say()
        say(f"{DIM}Model: {model}   ·   vault: {ROOT.name}/vault{END}")
        say(f"  1) Add files          {DIM}distill everything in inbox/ into the vault{END}")
        say(f"  2) Import notes       {DIM}copy notes from another folder, then add them{END}")
        say(f"  3) Clean up           {DIM}merge duplicates, flag contradictions{END}")
        say(f"  4) Ask a question     {DIM}answered from your notes, with a source path{END}")
        say(f"  5) Open the web UI    {DIM}the graph view at localhost:{PORT}{END}")
        say(f"  6) Change model")
        say(f"  0) Quit")
        choice = ask("Choose:")
        if choice == "1":
            files = [p for p in INBOX.glob("*") if p.is_file()] if INBOX.exists() else []
            if not files:
                say(f"{DIM}inbox/ is empty. Drop files into it, or use 2) Import.{END}")
            else:
                say(f"{DIM}Distilling {len(files)} file(s) from inbox...{END}")
                run_script("ingest.py", model)
        elif choice == "2":
            do_import(model)
        elif choice == "3":
            run_script("curate.py", model)
            say(f"{DIM}Review the changes with:  git diff vault/{END}")
        elif choice == "4":
            do_ask(model)
        elif choice == "5":
            do_serve()
        elif choice == "6":
            if installed:
                model = model_menu(installed, model)
            else:
                say(f"{DIM}Nothing to switch: the cloud model is set by the key "
                    f"and the ANTHROPIC_MODEL / OPENAI_MODEL variables.{END}")
        elif choice in ("0", "q", ""):
            say("Bye.")
            return


if __name__ == "__main__":
    main()
