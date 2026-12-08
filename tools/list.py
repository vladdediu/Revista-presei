"""Listează titlurile unei secțiuni, ca să alegi topul.

Folosire:  python3 -I tools/list.py OUT_DIR/all.json ro|w
Afișează:  id | sursă | ora UTC | titlu
"""
import json
import sys

items = json.load(open(sys.argv[1], encoding="utf-8"))
section = sys.argv[2] if len(sys.argv) > 2 else "ro"
for o in items:
    if o["sec"] == section:
        print(o["id"], o["src"], o["t"][11:16], o["title"][:130], sep=" | ")
