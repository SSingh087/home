#!/usr/bin/env python3
"""Regenerate the GRA-WITTY on-site article index from each article's <!-- gw:meta ... --> comment.

Usage: python3 tools/build_grawitty_index.py
Writes homepage/nonac/grawitty/articles/index.html and refreshes the
<!-- gw:articles-start --> ... <!-- gw:articles-end --> block in Grawitty.html.
"""
import html, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "homepage/nonac/grawitty"
ART = ROOT / "articles"
META = re.compile(r'<!--\s*gw:meta\s+(.*?)-->', re.S)
ATTR = re.compile(r'(\w+)="([^"]*)"')

def load():
    items = []
    for f in sorted(ART.glob("*.html")):
        if f.name.startswith("_") or f.name == "index.html":
            continue
        m = META.search(f.read_text(encoding="utf-8"))
        if not m:
            print(f"skip (no gw:meta): {f.name}", file=sys.stderr); continue
        a = dict(ATTR.findall(m.group(1)))
        a["file"] = f.name
        items.append(a)
    return sorted(items, key=lambda a: (a.get("topic", ""), a.get("title", "")))

def card(a, prefix):
    return f'''      <a class="article" href="{prefix}{a['file']}">
        <span class="kicker">{html.escape(a.get('topic',''))}</span>
        <h3>{a['title']}</h3>
        <p class="dek-small">{a.get('dek','')}</p>
        <span class="read">Read here &rarr;</span>
      </a>
'''

def index_page(items):
    cards = "".join(card(a, "./") for a in items)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Articles | GRA-WITTY</title>
  <meta name="description" content="Short explainers on gravitational waves, black holes and the statistics of physics, from Project GRA-WITTY.">
  <link href="https://fonts.googleapis.com/css?family=Montserrat:200,300,700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../style.css">
  <link rel="icon" href="../Grawitty.ico" type="image/x-icon">
</head>
<body>
<header class="topbar">
  <a class="brand" href="../Grawitty.html">&larr; GRA-WITTY</a>
  <nav><a class="keep" href="https://medium.com/gra-witty">Also on Medium</a></nav>
</header>
<main class="container">
  <section>
    <h2>Articles</h2>
    <p>Short, free explainers written for curious readers, no background needed. Everything lives on this site.</p>
    <div class="articles">
{cards}    </div>
  </section>
</main>
<footer>&copy; Project GRA-WITTY</footer>
</body>
</html>
'''

def main():
    items = load()
    (ART / "index.html").write_text(index_page(items), encoding="utf-8")
    g = ROOT / "Grawitty.html"
    s = g.read_text(encoding="utf-8")
    block = "<!-- gw:articles-start -->\n" + "".join(card(a, "./articles/") for a in items) + "      <!-- gw:articles-end -->"
    s2 = re.sub(r"<!-- gw:articles-start -->.*?<!-- gw:articles-end -->", lambda _: block, s, flags=re.S)
    g.write_text(s2, encoding="utf-8")
    print(f"{len(items)} articles indexed")

if __name__ == "__main__":
    main()
