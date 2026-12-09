"""Listează titlurile unei secțiuni sau ale unui subiect, ca să alegi topul.

Folosire:  python3 -I tools/list.py OUT_DIR/all.json ro|w        (prima pagină)
           python3 -I tools/list.py OUT_DIR/all.json CHEIE_SUBIECT (suplimente: it, ai, sport...)
Afișează:  id | sursă (țara) | ora UTC | titlu
"""
import json
import sys

items = json.load(open(sys.argv[1], encoding="utf-8"))
key = sys.argv[2] if len(sys.argv) > 2 else "ro"
for o in items:
    if (o["sec"] == key and key in ("ro", "w")) or key in o.get("topics", []):
        print(o["id"], f"{o['src']} ({o['cc']})", o["t"][5:16].replace("T", " "), o["title"][:130], sep=" | ")
