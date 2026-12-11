"""Build the scrolling page: story/story.md + charts/ -> docs/index.html (+ docs/charts/).

GitHub Pages serves docs/ (Settings -> Pages -> Deploy from a branch -> main, /docs), so the
published page is whatever the last commit of docs/ holds. Rebuild and commit after every edit
to the essay or the charts.

From the capstone folder:
    python story/build.py

Charts are referenced in story.md as ![alt text](charts/name.png), relative to the capstone folder;
the build copies each one it finds into docs/charts/. A line holding only [[chart2_interactive]] becomes
the hover version of chart 2 (story/interactive.py), drawn from output/regions_walkshare.csv, and a
line holding only [[places_diagram]] becomes the step-through PLACES diagram (story/diagram.py).
Lines starting "> WRITE:" are drafting notes:
they render as yellow boxes so they cannot be missed, and the build lists how many remain.
Needs the markdown package (requirements.txt).
"""
import html
import pathlib
import re
import shutil
import sys

import markdown

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import interactive
import diagram

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "story" / "story.md", ROOT / "docs"

text = SRC.read_text(encoding="utf-8")
title = re.search(r"^# (.+)$", text, re.M)
title = title.group(1).strip() if title else "Capstone"

(OUT / "charts").mkdir(parents=True, exist_ok=True)
missing = []
for ref in sorted(set(re.findall(r"\]\((charts/[^)\s]+)\)", text))):
    src = ROOT / ref
    if src.exists():
        shutil.copy2(src, OUT / ref)
    else:
        missing.append(ref)

todo = len(re.findall(r"^> WRITE:", text, re.M))
body = markdown.markdown(text, extensions=["tables", "footnotes", "attr_list"])
body = re.sub(r"<blockquote>\s*<p>WRITE:", '<blockquote class="todo"><p>WRITE:', body)
body = re.sub(r"<p>(<img [^>]+>)</p>", r'<figure>\1</figure>', body)
if "[[chart2_interactive]]" in body:
    body = body.replace("<p>[[chart2_interactive]]</p>",
                        interactive.chart2(ROOT / "output" / "regions_walkshare.csv"))
if "[[places_diagram]]" in body:
    body = body.replace("<p>[[places_diagram]]</p>", diagram.diagram(ROOT / "output" / "walkshare_zcta.csv"))

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
  :root {{ --ink: #191919; --ink2: #5c5c5c; --rule: #e6e6e6; --accent: #257de0; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; color: var(--ink); background: #fff;
         font: 18px/1.65 Georgia, "Iowan Old Style", "Times New Roman", serif; }}
  main {{ max-width: 680px; margin: 0 auto; padding: 56px 22px 96px; }}
  h1 {{ font: 700 2.1rem/1.2 system-ui, -apple-system, "Segoe UI", sans-serif; margin: 0 0 .4em; }}
  h2 {{ font: 700 1.3rem/1.3 system-ui, -apple-system, "Segoe UI", sans-serif; margin: 2.2em 0 .5em; }}
  h1 + p em, .dek {{ color: var(--ink2); }}
  p, li {{ margin: 0 0 1em; }}
  a {{ color: var(--accent); }}
  figure {{ margin: 2em -60px; text-align: center; }}
  figure img {{ max-width: 100%; height: auto; }}
  table {{ border-collapse: collapse; margin: 1.5em 0; font: .85rem/1.4 system-ui, sans-serif; width: 100%; }}
  th, td {{ border-bottom: 1px solid var(--rule); padding: .45em .6em; text-align: left; }}
  td:not(:first-child), th:not(:first-child) {{ text-align: right; }}
  blockquote {{ margin: 1.5em 0; padding: .2em 1em; border-left: 3px solid var(--rule); color: var(--ink2); }}
  blockquote.todo {{ background: #fff6d6; border-left-color: #e0b400; color: #5a4800;
                     font: .85rem/1.5 system-ui, sans-serif; }}
  .footnote, footer {{ font: .8rem/1.5 system-ui, sans-serif; color: var(--ink2); }}
  footer {{ border-top: 1px solid var(--rule); margin-top: 3em; padding-top: 1em; }}
  @media (max-width: 800px) {{ figure {{ margin: 2em 0; }} }}
{interactive.CSS}
{diagram.CSS}
</style>
</head>
<body>
<main>
{body}
<footer>Code, data and every number on this page:
<a href="https://github.com/eatonshao99-sys/shaoeaton_capstone">github.com/eatonshao99-sys/shaoeaton_capstone</a>.</footer>
</main>
</body>
</html>
"""
(OUT / "index.html").write_text(page, encoding="utf-8")
(OUT / ".nojekyll").write_text("", encoding="utf-8")   # serve files as they are, no Jekyll step

words = len(re.findall(r"[A-Za-z0-9'’+\-.%]+", re.sub(r"^>.*$|!\[.*?\]\(.*?\)|^#.*$", "", text, flags=re.M)))
print(f"wrote {OUT / 'index.html'}: about {words} words of essay, {todo} WRITE notes left")
if missing:
    print("MISSING charts (draw them first):", ", ".join(missing))
    sys.exit(1)
