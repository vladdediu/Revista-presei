"""Descarcă feed-urile și păstrează articolele din ultimele N ore.

Folosire:  python3 -I tools/fetch.py OUT_DIR [ORE=24] [CONFIG=tools/feeds.json]
           CONFIG e tools/feeds.json (prima pagină) sau tools/subiecte.json (suplimentele pe subiecte).
Scrie:     OUT_DIR/all.json      (articolele, cu id numeric; la subiecte, și lista "topics")
           OUT_DIR/sources.json  (fiecare feed: name, country, ok, items)
           OUT_DIR/topics.json   (doar la subiecte: cheia, numele și sursele citite pentru fiecare subiect)
Un articol care apare în mai multe feed-uri e păstrat o singură dată, cu subiectele adunate.
"""
import html
import json
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"


def text(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def local(tag):
    return tag.rsplit("}", 1)[-1]


def parse_date(s):
    s = (s or "").strip()
    if not s:
        return None
    try:
        d = parsedate_to_datetime(s)
    except Exception:
        try:
            d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        except Exception:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc)


def base_host(url):
    h = (urlparse(url).hostname or "").lower()
    parts = h.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else h


def download(url, path, retry=True):
    """Descarcă un feed. Refuză redirecționările spre alt domeniu (ex. agregatoare terțe).
    La 429 (prea multe cereri) sau 5xx mai încearcă o singură dată, după 20 de secunde."""
    r = subprocess.run(
        ["curl", "-sS", "-L", "--max-redirs", "4", "-m", "25", "-A", UA,
         "-o", path, "-w", "%{http_code} %{url_effective}", url],
        capture_output=True, text=True, timeout=40)
    code, _, final = r.stdout.strip().partition(" ")
    if retry and (code == "429" or code.startswith("5")):
        time.sleep(20)
        return download(url, path, retry=False)
    if code != "200":
        return f"HTTP {code or 'eroare'} {r.stderr.strip()[:120]}"
    if base_host(final) != base_host(url):
        return f"redirecționat spre alt domeniu: {final}"
    return None


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    hours = float(sys.argv[2]) if len(sys.argv) > 2 else 24
    os.makedirs(os.path.join(out, "feeds"), exist_ok=True)
    cfg_path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "feeds.json")
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    topics = cfg.get("topics", []) if isinstance(cfg, dict) else []
    feeds = cfg["feeds"] if isinstance(cfg, dict) else cfg
    by_link = {}
    now = datetime.now(timezone.utc)
    cut = now - timedelta(hours=hours)
    items, sources = [], []
    for f in feeds:
        path = os.path.join(out, "feeds", f["key"] + ".xml")
        err = download(f["url"], path)
        n = 0
        if not err:
            try:
                root = ET.parse(path).getroot()
            except Exception as e:
                err = f"XML invalid: {e}"
        if not err:
            for it in root.iter():
                if local(it.tag) not in ("item", "entry"):
                    continue
                fields = {}
                for ch in it:
                    k = local(ch.tag)
                    v = ch.text or ""
                    if k == "link" and not v.strip():
                        v = ch.get("href", "")
                    fields.setdefault(k, v)
                d = parse_date(fields.get("pubDate") or fields.get("date")
                               or fields.get("published") or fields.get("updated"))
                link = (fields.get("link") or "").strip()
                if not d or d < cut or d > now + timedelta(hours=2) or not link.startswith("https://"):
                    continue
                if link in by_link:
                    o = by_link[link]
                    o["topics"] = sorted(set(o.get("topics", [])) | set(f.get("topics", [])))
                    continue
                o = {
                    "src": f["name"], "cc": f["country"],
                    "sec": f.get("section") or ("ro" if f["country"] == "RO" else "w"),
                    "t": d.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "title": text(fields.get("title")), "url": link,
                    "desc": text(fields.get("description") or fields.get("summary"))[:700],
                    "body": text(fields.get("encoded"))[:3000],
                }
                if f.get("topics"):
                    o["topics"] = list(f["topics"])
                by_link[link] = o
                items.append(o)
                n += 1
        label = f["name"] + (" · " + f["label"] if f.get("label") else "")
        sources.append({"name": f["name"], "country": f["country"], "ok": err is None, "items": n,
                        **({"feed": f["label"]} if f.get("label") else {}),
                        **({"topics": f["topics"]} if f.get("topics") else {}),
                        **({"error": err} if err else {})})
        print(f"{'OK ' if not err else 'EȘEC'} {label:<40} {n:>4} articole{'  — ' + err if err else ''}")
    for i, o in enumerate(items):
        o["id"] = i
    json.dump(items, open(os.path.join(out, "all.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(sources, open(os.path.join(out, "sources.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if topics:
        summary = []
        for t in topics:
            names = []
            for s_ in sources:
                if s_["ok"] and t["key"] in s_.get("topics", []) and s_["name"] not in names:
                    names.append(s_["name"])
            summary.append({"key": t["key"], "name": t["name"], "sources": names,
                            "items": sum(1 for o in items if t["key"] in o.get("topics", []))})
            print(f"Subiect {t['name']:<26} {summary[-1]['items']:>4} articole din {len(names)} redacții")
        json.dump(summary, open(os.path.join(out, "topics.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ok = sum(s["ok"] for s in sources)
    print(f"\nSurse citite: {ok}/{len(sources)}  ·  articole din ultimele {hours:g} ore: {len(items)}"
          f"  ·  ora UTC: {now.strftime('%Y-%m-%dT%H:%M:%SZ')}")


if __name__ == "__main__":
    main()
