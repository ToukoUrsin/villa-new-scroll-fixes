#!/usr/bin/env python3
"""HTTP status of every absolute link on a docs page, and existence of every tool the page names.
  50_links.py PAGE.md REPO_DIR"""
import re, subprocess, sys, time, urllib.request, urllib.error
text = open(sys.argv[1], encoding="utf-8").read(); repo = sys.argv[2]
links = sorted(set(re.findall(r"\]\((https?://[^)\s]+)\)", text)))
bad = 0
for u in links:
    time.sleep(0.5)
    try:
        code = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (link check)"}), timeout=30).status
    except urllib.error.HTTPError as e: code = e.code
    except Exception as e: code = type(e).__name__
    bad += code != 200
    print(code, u)
print(f"{len(links)} links, {bad} not 200")
tree = set(subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", "HEAD"], capture_output=True, text=True).stdout.split("\n"))
for s in sorted(set(re.findall(r"\b([a-z_0-9]+\.py)\b", text))):
    hits = [p for p in tree if p.endswith("/" + s)]
    print("script", s, hits[:3] or "NOT IN THE TREE")
