"""Arată textul din feed (titlu, link, descriere sau conținut) pentru câteva articole.

Folosire:  python3 -I tools/show.py OUT_DIR/all.json 12,57,203 [CARACTERE=900]
"""
import json
import sys

items = json.load(open(sys.argv[1], encoding="utf-8"))
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 900
for i in sys.argv[2].split(","):
    o = items[int(i)]
    print(f"## {o['id']} | {o['src']} ({o['cc']}) | {o['t']} | {o['title']}\nURL: {o['url']}\n"
          f"{(o['body'] or o['desc'])[:limit]}\n")
