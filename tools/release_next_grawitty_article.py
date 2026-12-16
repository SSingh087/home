#!/usr/bin/env python3
"""Publish the next queued GRA-WITTY article (one per run, meant to run daily).

Reads homepage/nonac/grawitty/_queue/order.txt (one slug per line, first = next),
moves that article from _queue/ into articles/, removes it from the list and
rebuilds the article index and homepage cards.
To queue a new article: put <slug>.html in _queue/ and append <slug> to order.txt.
"""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
G = ROOT / "homepage/nonac/grawitty"
Q = G / "_queue"
order = Q / "order.txt"

slugs = [s.strip() for s in order.read_text().splitlines() if s.strip()]
if not slugs:
    print("queue empty, nothing to release"); sys.exit(0)
slug, rest = slugs[0], slugs[1:]
src = Q / f"{slug}.html"
if not src.exists():
    sys.exit(f"queued article missing: {src}")
src.rename(G / "articles" / f"{slug}.html")
order.write_text("".join(s + "\n" for s in rest))
subprocess.run([sys.executable, str(ROOT / "tools/build_grawitty_index.py")], check=True)
print(f"released: {slug} ({len(rest)} left in queue)")
