> **Note for readers.** This is the original, unedited session journal as I wrote it in my
> own vault while building, in German. It is kept here as the raw source rather than
> tidied up, because a portfolio should show the actual trail.
>
> The translated and extended version, which also covers the sessions after M3, is
> [02 · Build log](02-build-log.md).

---

# AIElective Journal

Session-Log fürs Portfolio. Pro Session: was gemacht, warum, was gelernt. Neueste unten.

## 2026-07-07 · Kickoff

- **Was:** Projekt gewählt, OnePager geschrieben (4 Iterationen: Struktur → Design-PDF → weniger Text → Prof-Rahmen eingearbeitet). Repo `aielective` angelegt, M1 Ingest-Pipeline gebaut und mit lokalem qwen2.5:3b end-to-end getestet.
- **Warum:** Prof will bis nächste Woche OnePager; früher M1-Start entschärft die knappe Timeline (Deadline 27.07. parallel zur Hauptprojekt-Abgabe).
- **Gelernt:** macOS-System-Python ist 3.9 → `from __future__ import annotations` nötig. Kleines 3B-Modell reicht schon für brauchbare atomare Notizen, verlinkt aber noch nicht proaktiv — Prompt-Tuning für M1-Feinschliff nötig.

## 2026-07-07 · M1 v0.2: Multi-Format + Wikilinks

- **Was:** Ingest kann jetzt PDF (pdftotext), PPTX (stdlib-zipfile, Slide-XML), Bilder (gemma4:26b Vision, komplett lokal). Wikilink-Regel mit Beispiel in System-Prompt. End-to-end auf allen 3 Formaten getestet, 6 Notizen generiert.
- **Warum:** "No format left behind" ist das M1-Erfolgskriterium aus dem OnePager.
- **Gelernt:** Lokales Vision-Modell liest Whiteboard-Fotos zuverlässig (Bullets korrekt transkribiert). 14B setzt Wikilinks, aber verrauscht ([[curator]] statt [[Curator Agent]], erfundenes [[wikiloop]]) → bewusst NICHT mechanisch nachgebessert, das Aufräumen ist genau der Job des Curator Agent (M2). Rauschen = Testdaten.

## 2026-07-07 · M2 Curator gebaut

- **Was:** `scripts/curate.py` — Duplikat-Merge (inkl. Link-Rewiring auf die behaltene Notiz), Widerspruchs-Flags (Callout in beiden Notizen + `_conflicts.md`, nie auto-aufgelöst), Link-Fixes, Orphan-Verlinkung. Getestet mit geplanztem Duplikat + geplanztem Datums-Widerspruch (20. vs 27. Juli): beides erwischt.
- **Warum:** Das M1-Link-Rauschen war die Testdata; Curator ist das Herzstück der "memory hygiene"-These.
- **Gelernt (wichtigster Portfolio-Punkt bisher):** V1 mit einem großen Prompt für alles hat den Widerspruch ÜBERSEHEN und Orphans falsch beurteilt. V2 macht Graph-Analyse (Orphans, kaputte Links) deterministisch in Python und gibt dem Modell nur enge Urteils-Jobs in zwei getrennten Calls → beides sofort korrekt. Lektion: kleinen Modellen schmale Aufgaben geben, Buchhaltung in Code. Genau der "small-model skill", den der Prof meint.

## 2026-07-08 · M3 Query Agent + Web-UI

- **Was:** `scripts/query.py` (Modell wählt Einstiegsnotizen, Python macht BFS über den Wikilink-Graphen, Modell antwortet nur aus dem Subgraphen, Antwort endet mit Traversierungspfad) + `scripts/serve.py` (Web-UI, eine stdlib-Datei, localhost:8765). Screenshot in `portfolio/`.
- **Warum:** Kern-These des Projekts: "answers with receipts" statt RAG-Chunks.
- **Getestet:** Deadline-Frage korrekt beantwortet UND der geplanzte 20./27.-Juli-Konflikt wurde in der Antwort offengelegt statt stillschweigend eine Seite zu wählen. "Capital of France" → sauber verweigert, kein Außenwissen.
- **Damit sind M1–M3 komplett — 19 Tage vor Deadline.** Rest: Pitch, Portfolio-Bündelung, Stretch (TTS).
