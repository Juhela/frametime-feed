"""Checks feed.json before it is published. Usage: python3 validate.py feed.json"""
import json, re, sys
from datetime import date
from urllib.parse import urlparse
TOPICS = {"engines", "xr", "agents", "graphics", "tech"}
f = json.load(open(sys.argv[1], encoding="utf-8")); bad = []
def need(ok, msg):
    if not ok: bad.append(msg)
https = lambda u: isinstance(u, str) and urlparse(u).scheme == "https" and bool(urlparse(u).netloc)
text = lambda v, n: isinstance(v, str) and 0 < len(v.strip()) <= n
need(f.get("version") == 1, "version must be 1")
ids = [e["id"] for e in f["editions"]]
need(ids == sorted(set(ids), reverse=True), "editions must be newest first, no repeats")
need(1 <= len(ids) <= 8, "keep 1 to 8 editions")
for e in f["editions"]:
    date.fromisoformat(e["id"]); need(text(e["intro"], 400), e["id"] + " intro")
    need("note" not in e or text(e["note"], 500), e["id"] + " note")
    need(1 <= len(e["stories"]) <= 10, e["id"] + " needs 1 to 10 stories")
    sids = [s["id"] for s in e["stories"]]; need(len(set(sids)) == len(sids), "repeated story id")
    for s in e["stories"]:
        w = s["id"]
        need(re.fullmatch(r"[a-z0-9-]{3,80}", w), w + " id"); need(s["topic"] in TOPICS, w + " topic")
        for k, n in (("title", 200), ("dek", 300), ("why", 1200)): need(text(s[k], n), f"{w} {k}")
        need(s["body"] and all(text(p, 3000) for p in s["body"]), w + " body")
        need(s["sources"] and all(https(x["url"]) and text(x["name"], 80) and text(x["title"], 200) for x in s["sources"]), w + " sources")
        i = s.get("image"); need(i is None or (https(i["url"]) and text(i["alt"], 300) and text(i["credit"], 200)), w + " image")
print("\n".join(bad) or "feed is valid"); sys.exit(bool(bad))
