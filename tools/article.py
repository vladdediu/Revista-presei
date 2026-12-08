"""Descarcă pagina articolului și extrage paragrafele de text, pentru rezumat.

Folosire:  python3 -I tools/article.py OUT_DIR/all.json 12,57,203 [CARACTERE=2500]
Rezultatele se păstrează în OUT_DIR/articles.json, ca să nu fie descărcate de două ori.
Unele site-uri nu pot fi citite (domeniu blocat de rețea, paywall, protecție anti-bot):
atunci se afișează doar descrierea din feed. Nu încerca să ocolești aceste blocaje.
"""
import html
import json
import os
import re
import subprocess
import sys

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
NOISE = re.compile(r"(newsletter|subscription|subscribe|abonează|cookie|comments have to be|community guidelines"
                   r"|commenting platform|sign up|toggle play|add al jazeera|urmărește-ne|sursă preferată"
                   r"|looking at world affairs|news and reviews from the world|your download of the top"
                   r"|writes to you on|books of the week|takes the jargon out)", re.I)

src = sys.argv[1]
items = json.load(open(src, encoding="utf-8"))
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 2500
cache_path = os.path.join(os.path.dirname(src), "articles.json")
try:
    cache = json.load(open(cache_path, encoding="utf-8"))
except Exception:
    cache = {}

for i in sys.argv[2].split(","):
    o = items[int(i)]
    if str(o["id"]) not in cache:
        try:
            raw = subprocess.run(["curl", "-s", "-L", "--max-redirs", "4", "-m", "20", "-A", UA, o["url"]],
                                 capture_output=True, timeout=30).stdout.decode("utf-8", "replace")
        except Exception:
            raw = ""
        raw = re.sub(r"(?is)<(script|style|noscript|figure|aside|nav|footer|form)[^>]*>.*?</\1>", " ", raw)
        paras = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", p))).strip()
                 for p in re.findall(r"(?is)<p[^>]*>(.*?)</p>", raw)]
        cache[str(o["id"])] = "\n".join(p for p in paras if len(p) >= 70 and not NOISE.search(p))
    body = cache[str(o["id"])]
    print(f"## {o['id']} | {o['src']} ({o['cc']}) | {o['t']} | {o['title']}\nURL: {o['url']}\n"
          f"{body[:limit] if body else '(articolul nu a putut fi citit; descrierea din feed:) ' + (o['body'] or o['desc'])[:600]}\n")

json.dump(cache, open(cache_path, "w", encoding="utf-8"), ensure_ascii=False)
