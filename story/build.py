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
Each "## " heading becomes an entry in the sticky section menu at the top of the page (with a reading
progress bar); a heading can give a shorter menu label with {: data-short="Label" } after it.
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
for ref in sorted(set(re.findall(r"\]\((charts/[^)\s]+)\)", text) + re.findall(r'src="(charts/[^"]+)"', text))):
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
# ---- section menu: one link per "## " heading, plus the opening ----
toc, used = [("top", "Opening")], set()
def _h2(m):
    attrs, inner = m.group(1), m.group(2)
    short = re.search(r'data-short="([^"]+)"', attrs)
    plain = re.sub(r"<[^>]+>", "", inner)
    slug = re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-") or "section"
    while slug in used:
        slug += "-x"
    used.add(slug)
    toc.append((slug, short.group(1) if short else plain))
    attrs = re.sub(r'\s*data-short="[^"]*"', "", attrs)
    return f'<h2 id="{slug}"{attrs}>{inner}</h2>'
body = re.sub(r"<h2([^>]*)>(.*?)</h2>", _h2, body, flags=re.S)
body = re.sub(r"<h1([^>]*)>", r'<h1 id="top"\1>', body, count=1)
nav = ('<nav class="toc" aria-label="Sections"><div class="tprog"><i></i></div><div class="tlinks">'
       + "".join(f'<a href="#{i}" data-t="{i}">{html.escape(t)}</a>' for i, t in toc) + "</div></nav>")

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
  html {{ scroll-behavior: smooth; }}
  @media (prefers-reduced-motion: reduce) {{ html {{ scroll-behavior: auto; }} }}
  .toc {{ position: sticky; top: 0; z-index: 10; background: #fff; border-bottom: 1px solid var(--rule); }}
  .tprog {{ height: 3px; background: #eef2f7; }} .tprog i {{ display: block; height: 3px; width: 0; background: var(--accent); }}
  .tlinks {{ display: flex; gap: 4px; max-width: 900px; margin: 0 auto; padding: 6px 14px; overflow-x: auto;
             white-space: nowrap; scrollbar-width: none; font: .8rem/1.4 system-ui, -apple-system, "Segoe UI", sans-serif; }}
  .tlinks::-webkit-scrollbar {{ display: none; }}
  .tlinks a {{ color: var(--ink2); text-decoration: none; padding: 4px 10px; border-radius: 6px; }}
  .tlinks a:hover {{ background: #f3f6fa; }}
  .tlinks a.on {{ background: #e8f1fc; color: #185fa5; }}
  h1, h2 {{ scroll-margin-top: 64px; }}
  details.more {{ margin: -1em 0 2em; font: .9rem/1.5 system-ui, sans-serif; }}
  details.more summary {{ cursor: pointer; color: var(--accent); display: inline-block; padding: .35em .9em;
                          border: 1px solid #cfe0f7; border-radius: 6px; }}
  details.more summary:hover {{ background: #f1f7fe; }}
  details.more[open] summary {{ margin-bottom: .8em; }}
  details.more img {{ max-width: 100%; height: auto; display: block; margin: 0 auto; }}
{interactive.CSS}
{diagram.CSS}
</style>
</head>
<body>
{nav}
<main>
{body}
<footer>Code, data and every number on this page:
<a href="https://github.com/eatonshao99-sys/shaoeaton_capstone">github.com/eatonshao99-sys/shaoeaton_capstone</a>.</footer>
</main>
<script>
(() => {{
  const bar = document.querySelector(".tprog i"), links = [...document.querySelectorAll(".tlinks a")],
        box = document.querySelector(".tlinks"), heads = links.map(a => document.getElementById(a.dataset.t));
  let cur = -1, busy = false;
  function update() {{
    busy = false;
    const max = document.documentElement.scrollHeight - innerHeight;
    bar.style.width = (max > 0 ? Math.min(100, scrollY / max * 100) : 0).toFixed(1) + "%";
    let k = 0;
    heads.forEach((h, i) => {{ if (h && h.getBoundingClientRect().top <= 90) k = i; }});
    if (scrollY + innerHeight >= document.documentElement.scrollHeight - 4) k = heads.length - 1;
    if (k !== cur) {{
      cur = k; links.forEach((a, i) => a.classList.toggle("on", i === k));
      const a = links[k], l = a.offsetLeft - box.offsetLeft;
      if (l < box.scrollLeft || l + a.offsetWidth > box.scrollLeft + box.clientWidth)
        box.scrollTo({{ left: l - 20, behavior: "smooth" }});
    }}
  }}
  addEventListener("scroll", () => {{ if (!busy) {{ busy = true; requestAnimationFrame(update); }} }}, {{ passive: true }});
  addEventListener("resize", update); update();
}})();
</script>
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
