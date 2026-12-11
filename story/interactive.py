"""Interactive chart 2 for the page: the headline scatter as SVG with hover, drawn at build time.

Same encoding as chart_code/chart2_headline.py (one dot per region; x = within-region link with
inactivity, y = with walk share; dot area = ZCTA count; grey = 20-99 ZCTAs, blue = 100+), plus:
  - hover or tap a dot for its region, ZCTA count and both links;
  - the New York City & Long Island region in orange, as in chart 3, and the 40 large regions named
    (chart_code/region_names.py) in the hover box and the table;
  - a table of the 40 large regions under the chart, for readers who cannot use the hover.
No outside library: the dots are plain SVG written here from the R output, so the chart shows
even with JavaScript off; the script only adds the hover box.

Used by story/build.py, which swaps the line [[chart2_interactive]] in story.md for chart2().
Reads output/regions_walkshare.csv from 02_falsification_test.R.
"""
import html
import json
import math
import pathlib
import sys

import pandas as pd

INK, INK2, GRID, AXIS = "#191919", "#666666", "#e6e6e6", "#8c8c8c"
NYC = "40 -74"
BLUE, GRAY, ORANGE = "#257de0", "#b3b3b3", "#d9762b"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "chart_code"))
from region_names import NAMES  # noqa: E402
W, H, L, R_, T, B = 680, 590, 64, 16, 18, 92        # size and margins of the plot, in SVG units


def fmt(v):
    return f"{round(v, 2) + 0.0:+.2f}"   # no '-0.00'


def cell_label(cell):
    lat, lon = (int(v) for v in cell.split())
    return f"{lat}°N {abs(lon)}°W"


def chart2(csv_path):
    R = pd.read_csv(csv_path).dropna(subset=["r_ws", "r_lpa"]).copy()
    comb = lambda col: (R[col] * R.n).sum() / R.n.sum()
    cx, cy = comb("r_lpa"), comb("r_ws")
    R = R.sort_values("n", ascending=False)         # big dots first, so small ones sit on top

    px = lambda v: L + (v + 1) / 2 * (W - L - R_)
    py = lambda v: T + (1 - (v + 1) / 2) * (H - T - B)
    rad = lambda n: 0.55 * math.sqrt(n)

    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="c2t c2d" class="c2svg">',
         f'<title id="c2t">Inside regions, walking to work tracks walkability; modelled inactivity does not</title>',
         f'<desc id="c2d">{len(R)} regions. Combined: inactivity {cx:+.2f}, walk share {cy:+.2f}. '
         f'The New York City region is the large exception at {R.set_index("CELL").loc["40 -74", "r_ws"]:+.2f}.</desc>']
    for v in [x / 4 for x in range(-4, 5)]:          # grid and tick labels
        col = AXIS if v == 0 else GRID
        s.append(f'<line x1="{px(v):.1f}" y1="{T}" x2="{px(v):.1f}" y2="{H - B}" stroke="{col}"/>')
        s.append(f'<line x1="{L}" y1="{py(v):.1f}" x2="{W - R_}" y2="{py(v):.1f}" stroke="{col}"/>')
        if v in (-1, -0.5, 0, 0.5, 1):
            s.append(f'<text x="{px(v):.1f}" y="{H - B + 16}" class="tk" text-anchor="middle">{v:+.1f}</text>'.replace("+0.0", "0"))
            s.append(f'<text x="{L - 6}" y="{py(v) + 4:.1f}" class="tk" text-anchor="end">{v:+.1f}</text>'.replace("+0.0", "0"))
    s.append(f'<text x="{W - R_ - 4}" y="{T + 14}" class="q" text-anchor="end">walk share rises with walkability ↑</text>')
    s.append(f'<text x="{W - R_ - 4}" y="{H - B - 8}" class="q" text-anchor="end">walk share falls with walkability ↓</text>')
    s.append(f'<text x="{(L + W - R_) / 2}" y="{H - B + 38}" class="ax" text-anchor="middle">'
             'Inside a region: walkability vs physical inactivity (Spearman r)</text>')
    s.append(f'<text transform="translate(16 {(T + H - B) / 2}) rotate(-90)" class="ax" text-anchor="middle">'
             'Inside a region: walkability vs share who walk to work (Spearman r)</text>')

    pts = []
    for i, r in enumerate(R.itertuples()):
        big, ny = r.n >= 100, r.CELL == NYC
        fill = ORANGE if ny else BLUE if big else GRAY
        op = 0.95 if (big or ny) else 0.65
        name = NAMES.get(r.CELL, "")
        tip = f"{cell_label(r.CELL)}{' · ' + name if name else ''} · {r.n} ZCTAs · walk share {fmt(r.r_ws)} · inactivity {fmt(r.r_lpa)}"
        s.append(f'<circle data-i="{i}" cx="{px(r.r_lpa):.1f}" cy="{py(r.r_ws):.1f}" r="{rad(r.n):.1f}" fill="{fill}" '
                 f'fill-opacity="{op}" stroke="#fff" stroke-width="1"><title>{html.escape(tip)}</title></circle>')
        pts.append([round(px(r.r_lpa), 1), round(py(r.r_ws), 1), cell_label(r.CELL), name, int(r.n),
                    round(r.r_ws, 3), round(r.r_lpa, 3)])

    ny = R.set_index("CELL").loc["40 -74"]           # direct label for New York
    s.append(f'<text x="{px(ny.r_lpa) + rad(ny.n) + 6:.1f}" y="{py(ny.r_ws) + 4:.1f}" class="lb">New York City & Long Island</text>')
    X, Y = px(cx), py(cy)                            # the combined point, as an X
    s.append(f'<path d="M{X - 7} {Y - 7} L{X + 7} {Y + 7} M{X - 7} {Y + 7} L{X + 7} {Y - 7}" stroke="#fff" stroke-width="6"/>'
             f'<path d="M{X - 7} {Y - 7} L{X + 7} {Y + 7} M{X - 7} {Y + 7} L{X + 7} {Y - 7}" stroke="{INK}" stroke-width="3"/>')
    s.append(f'<line x1="{X + 6}" y1="{Y + 6}" x2="{px(0.22)}" y2="{py(-0.14) - 12}" stroke="{INK2}"/>'
             f'<text x="{px(0.23)}" y="{py(-0.14)}" class="lb">All regions combined</text>'
             f'<text x="{px(0.23)}" y="{py(-0.14) + 15}" class="tk">inactivity {cx:+.2f}, walk share {cy:+.2f}</text>')
    ly = H - 30                                       # legend, one row under the axis title
    for j, (col, txt) in enumerate([(GRAY, f"20–99 ZCTAs ({int((R.n < 100).sum())})"),
                                    (BLUE, f"100+ ZCTAs ({int((R.n >= 100).sum()) - 1})"),
                                    (ORANGE, "New York City & Long Island")]):
        x0 = L + j * 190
        s.append(f'<circle cx="{x0 + 6}" cy="{ly}" r="5" fill="{col}"/><text x="{x0 + 16}" y="{ly + 4}" class="tk">{txt}</text>')
    s.append("</svg>")

    big = R[R.n >= 100].sort_values("r_ws")
    rows = "".join(f"<tr><td>{NAMES.get(c, cell_label(c))} <span class=\"cc\">{cell_label(c)}</span></td><td>{n}</td>"
                   f"<td>{round(ws, 2) + 0.0:+.2f}</td><td>{round(lpa, 2) + 0.0:+.2f}</td></tr>"
                   for c, n, ws, lpa in zip(big.CELL, big.n, big.r_ws, big.r_lpa))

    return f"""<figure class="c2">
<div class="c2head"><strong>Inside regions, walking to work tracks walkability; modelled inactivity does not</strong><br>
<span>{len(R)} regions (1×1 degree cells with 20+ ZCTAs), {int(R.n.sum()):,} ZCTAs. Dot size = number of ZCTAs. Hover or tap a dot.</span></div>
<div class="c2wrap">{''.join(s)}<div class="c2tip" hidden></div></div>
<figcaption>Sources: EPA Smart Location Database v3 (walkability without transit), CDC PLACES 2025 (inactivity),
ACS 2020–2024 B08301 (walk to work). Data: <a href="https://github.com/eatonshao99-sys/shaoeaton_capstone/blob/main/output/regions_walkshare.csv">output/regions_walkshare.csv</a>.</figcaption>
<details><summary>The 40 large regions as a table</summary>
<table><thead><tr><th>Region</th><th>ZCTAs</th><th>Walk share link</th><th>Inactivity link</th></tr></thead>
<tbody>{rows}</tbody></table></details>
</figure>
<script>
(() => {{
  const P = {json.dumps(pts, ensure_ascii=False)};
  const wrap = document.currentScript.previousElementSibling.querySelector(".c2wrap");
  const svg = wrap.querySelector("svg"), tip = wrap.querySelector(".c2tip");
  const dots = svg.querySelectorAll("circle[data-i]");
  let on = -1;
  const sgn = v => {{ const r = Math.round(v * 100) / 100; return (r > 0 ? "+" : r < 0 ? "−" : "") + Math.abs(r).toFixed(2); }};
  function show(e) {{
    const pt = svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY;
    const p = pt.matrixTransform(svg.getScreenCTM().inverse());
    let best = -1, bd = 18 * 18;                       // nearest dot within 18 units
    P.forEach((d, i) => {{ const dd = (d[0] - p.x) ** 2 + (d[1] - p.y) ** 2; if (dd < bd) {{ bd = dd; best = i; }} }});
    if (best !== on) {{
      if (on >= 0) dots[on].setAttribute("stroke", "#fff"), dots[on].setAttribute("stroke-width", "1");
      on = best;
      if (on >= 0) dots[on].setAttribute("stroke", "{INK}"), dots[on].setAttribute("stroke-width", "2");
    }}
    if (on < 0) {{ tip.hidden = true; return; }}
    const d = P[on];
    tip.innerHTML = `<b>${{d[2]}}</b>${{d[3] ? "<br>" + d[3] : ""}}<br>${{d[4]}} ZCTAs` +
      `<br>Walk share link <b>${{sgn(d[5])}}</b><br>Inactivity link ${{sgn(d[6])}}`;
    tip.hidden = false;
    const box = wrap.getBoundingClientRect(), x = e.clientX - box.left, y = e.clientY - box.top;
    tip.style.left = Math.min(x + 14, box.width - tip.offsetWidth - 4) + "px";
    tip.style.top = Math.max(y - tip.offsetHeight - 10, 4) + "px";
  }}
  svg.addEventListener("pointermove", show);
  svg.addEventListener("pointerdown", show);
  svg.addEventListener("pointerleave", () => {{ tip.hidden = true; if (on >= 0) dots[on].setAttribute("stroke", "#fff"), dots[on].setAttribute("stroke-width", "1"); on = -1; }});
  dots.forEach(c => c.querySelector("title").remove()); // the hover box replaces the browser tooltip
}})();
</script>
"""

CSS = """
  figure.c2 { margin: 2em -60px; text-align: left; }
  .c2head { font: .95rem/1.4 system-ui, sans-serif; margin: 0 0 .4em 64px; }
  .c2head span { color: #666; font-size: .8rem; }
  .c2wrap { position: relative; }
  .c2svg { width: 100%; height: auto; display: block; font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
           touch-action: manipulation; }
  .c2svg .tk { font-size: 11px; fill: #666; } .c2svg .ax { font-size: 12px; fill: #191919; }
  .c2svg .q { font-size: 11px; fill: #666; } .c2svg .lb { font-size: 12px; fill: #191919; }
  .c2tip { position: absolute; pointer-events: none; background: #fff; border: 1px solid #ccc; border-radius: 6px;
           padding: .45em .65em; font: .8rem/1.45 system-ui, sans-serif; color: #191919;
           box-shadow: 0 2px 8px rgba(0,0,0,.12); white-space: nowrap; }
  @media (max-width: 500px) { .c2tip { font-size: .72rem; } }
  figure.c2 figcaption { font: .75rem/1.5 system-ui, sans-serif; color: #666; margin: .5em 0 0 64px; }
  figure.c2 details { font: .85rem/1.5 system-ui, sans-serif; margin: .8em 0 0 64px; }
  figure.c2 summary { cursor: pointer; color: #257de0; }
  figure.c2 td .cc { color: #999; font-size: .75rem; }
  @media (max-width: 800px) { figure.c2 { margin: 2em 0; } .c2head, figure.c2 figcaption, figure.c2 details { margin-left: 0; } }
"""
