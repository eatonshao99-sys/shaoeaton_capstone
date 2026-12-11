"""Interactive diagram: where a ZIP code's inactivity number comes from (adapted from A5's make_diagram.py).

A step-through of the CDC PLACES method. It starts with the final estimate; each click of Next adds
what feeds it, and the last step shows what is NOT an input (streets, density, walkability). Hovering
or tapping a box shows its source. Model inputs as confirmed on cdc.gov/places/methodology on
9 Dec 2026: individual age, sex, race/ethnicity and education (BRFSS); county share of adults below
150% of the poverty line (ACS); state and county effects.

No outside library: the boxes are plain SVG written here, so with JavaScript off the whole diagram
shows at once; the script only adds the steps and the hover box.
Used by story/build.py, which swaps the line [[places_diagram]] in story.md for diagram().
The example estimate is the median across the analysis ZCTAs, read from output/walkshare_zcta.csv.
"""
import html
import json

import pandas as pd

INK, INK2, GRID, BLUE, GRAY = "#191919", "#666666", "#e6e6e6", "#257de0", "#8c8c8c"
W, H = 708, 432

NARRATION = [
    "Each ZIP code's inactivity figure is an estimate, not a count. Where does it come from?",
    "A national model, fitted on survey answers, predicts inactivity from who lives in a place: "
    "their age, sex, race/ethnicity and education.",
    "It adds one number per county: the share of adults below 150% of the poverty line.",
    "County and state adjustments are the only parts estimated from survey answers about each place.",
    "Nothing about the streets goes in. And the measure counts only leisure-time activity, "
    "so a walk to work does not count.",
]


def diagram(zcta_csv):
    med = pd.read_csv(zcta_csv).LPA.median()
    boxes = [  # key, step it appears, x, y, w, h, title, body lines, style, hover text
        ("est", 0, 494, 138, 200, 112, "This ZIP code's estimate",
         [f"Median ZIP code: {med:.1f}% of", "adults report no leisure-time", "physical activity"], "est",
         "CDC PLACES 2025, 'no leisure-time physical activity': adults who report no physical activity "
         "outside their regular job in the past month (BRFSS 2023)."),
        ("model", 1, 300, 148, 164, 92, "PLACES model", ["One model, fitted on", "national survey answers"], "model",
         "Multilevel regression and poststratification: one multilevel logistic regression fitted on "
         "BRFSS answers, then applied to each ZIP code's census population."),
        ("who", 1, 18, 34, 250, 82, "Who lives there", ["Age, sex, race/ethnicity and", "education of its residents"], "in",
         "Individual age, sex, race/ethnicity and education from the BRFSS 2023 survey, applied to the "
         "ZIP code's census population."),
        ("pov", 2, 18, 130, 250, 82, "County poverty", ["Share of adults below 150% of the", "poverty line, one value per county"], "in",
         "County share of adults below 150% of the federal poverty level, from ACS five-year estimates. "
         "Every ZIP code in a county gets the same value."),
        ("eff", 3, 18, 226, 250, 82, "County and state effects", ["Adjustments estimated from", "survey answers in each place"], "in",
         "State- and county-level effects in the model: the only parts estimated from survey answers "
         "about each particular place."),
        ("miss", 4, 18, 330, 250, 82, "Streets, density, walkability", ["Not an input to the model"], "miss",
         "None of these is in the PLACES model (cdc.gov/places/methodology, checked 9 Dec 2026). In this "
         "project, walkability comes only from the EPA index."),
    ]
    arrows = [  # step, x1, y1, x2, y2, missing?
        (1, 268, 75, 300, 172, False), (2, 268, 171, 300, 194, False), (3, 268, 267, 300, 216, False),
        (1, 464, 194, 494, 194, False), (4, 268, 371, 300, 234, True),
    ]

    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="pdT pdD" class="pdsvg">',
         '<title id="pdT">Where a ZIP code\'s inactivity number comes from</title>',
         '<desc id="pdD">The CDC estimate for each ZIP code comes from one national model using residents\' '
         'age, sex, race/ethnicity and education, county poverty, and county and state effects. Streets, '
         'density and walkability are not inputs.</desc>',
         f'<defs><marker id="pdA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
         f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{INK2}"/></marker></defs>']
    for st, x1, y1, x2, y2, miss in arrows:
        dash = ' stroke-dasharray="5 4"' if miss else ""
        s.append(f'<g class="pdst" data-step="{st}"><line x1="{x1}" y1="{y1}" x2="{x2 - 3}" y2="{y2}" '
                 f'stroke="{GRAY if miss else INK2}" stroke-width="1.6"{dash} marker-end="url(#pdA)"/>')
        if miss:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            s.append(f'<path d="M{mx - 7} {my - 7}L{mx + 7} {my + 7}M{mx - 7} {my + 7}L{mx + 7} {my - 7}" '
                     f'stroke="{INK}" stroke-width="2.6"/>')
        s.append("</g>")
    for key, st, x, y, w, h, title, body, style, tip in boxes:
        stroke, fill, dash, tcol = {"in": (BLUE, "#fff", "", INK), "model": (GRAY, "#f5f5f5", "", INK),
                                    "est": (INK, "#fff", "", INK),
                                    "miss": (GRAY, "#fafafa", ' stroke-dasharray="6 4"', INK2)}[style]
        sw = 2.2 if style == "est" else 1.6
        s.append(f'<g class="pdst pdbox" data-step="{st}" data-tip="{html.escape(tip)}" tabindex="0">'
                 f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{sw}"{dash}/>'
                 f'<text x="{x + 12}" y="{y + 24}" class="pdh" fill="{tcol}">{html.escape(title)}</text>')
        for i, line in enumerate(body):
            s.append(f'<text x="{x + 12}" y="{y + 46 + i * 17}" class="pdb">{html.escape(line)}</text>')
        if style == "miss":
            s.append(f'<line x1="{x + 12}" y1="{y + 19}" x2="{x + 12 + 7.0 * len(title)}" y2="{y + 19}" '
                     f'stroke="{INK2}" stroke-width="1.6"/>')
        s.append("</g>")
    s.append("</svg>")

    return f"""<figure class="pd">
<div class="pdhead"><strong>Where a ZIP code's inactivity number comes from</strong><br>
<span>The CDC's method for the inactivity estimates used here. Step through it, and hover or tap a box for its source.</span></div>
<div class="pdwrap">{''.join(s)}<div class="pdtip" hidden></div></div>
<p class="pdnar" aria-live="polite">{html.escape(NARRATION[-1])}</p>
<div class="pdctl" hidden>
<button type="button" data-go="-1">Back</button>
<button type="button" data-go="1" class="pdnext">Next</button>
<button type="button" data-go="all">Show all</button>
<span class="pdcount"></span></div>
<figcaption>Source: CDC PLACES <a href="https://www.cdc.gov/places/methodology">methodology</a> and
<a href="https://www.cdc.gov/places/measure-definitions/">measure definitions</a>, checked 9 December 2026.
Adapted from my A5 diagram.</figcaption>
</figure>
<script>
(() => {{
  const fig = document.currentScript.previousElementSibling, N = {json.dumps(NARRATION)};
  const parts = fig.querySelectorAll(".pdst"), nar = fig.querySelector(".pdnar"),
        ctl = fig.querySelector(".pdctl"), count = fig.querySelector(".pdcount"),
        wrap = fig.querySelector(".pdwrap"), tip = fig.querySelector(".pdtip");
  const last = N.length - 1; let step = 0;
  function show(k) {{
    step = Math.max(0, Math.min(last, k));
    parts.forEach(p => p.classList.toggle("pdoff", +p.dataset.step > step));
    nar.textContent = N[step];
    count.textContent = `Step ${{step + 1}} of ${{N.length}}`;
    ctl.querySelector('[data-go="-1"]').disabled = step === 0;
    ctl.querySelector(".pdnext").disabled = step === last;
  }}
  ctl.hidden = false;
  ctl.addEventListener("click", e => {{
    const g = e.target.dataset.go; if (!g) return;
    show(g === "all" ? last : step + Number(g));
  }});
  function tipOn(box, x, y) {{
    if (box.classList.contains("pdoff")) return tipOff();
    tip.textContent = box.dataset.tip; tip.hidden = false;
    const b = wrap.getBoundingClientRect();
    tip.style.left = Math.max(4, Math.min(x - b.left + 12, b.width - tip.offsetWidth - 4)) + "px";
    tip.style.top = Math.max(4, y - b.top - tip.offsetHeight - 10) + "px";
  }}
  function tipOff() {{ tip.hidden = true; }}
  fig.querySelectorAll(".pdbox").forEach(box => {{
    box.addEventListener("pointerenter", e => tipOn(box, e.clientX, e.clientY));
    box.addEventListener("pointermove", e => tipOn(box, e.clientX, e.clientY));
    box.addEventListener("pointerleave", tipOff);
    box.addEventListener("focus", () => {{ const r = box.getBoundingClientRect(); tipOn(box, r.left + 20, r.top); }});
    box.addEventListener("blur", tipOff);
  }});
  show(0);
}})();
</script>
"""


CSS = """
  figure.pd { margin: 2em -60px; text-align: left; }
  .pdhead { font: .95rem/1.4 system-ui, sans-serif; margin: 0 0 .5em 18px; }
  .pdhead span { color: #666; font-size: .8rem; }
  .pdwrap { position: relative; }
  .pdsvg { width: 100%; height: auto; display: block; font-family: system-ui, -apple-system, "Segoe UI", sans-serif; }
  .pdsvg .pdh { font-size: 14px; font-weight: 700; } .pdsvg .pdb { font-size: 12px; fill: #555; }
  .pdst { transition: opacity .35s ease; } .pdst.pdoff { opacity: 0; pointer-events: none; }
  .pdbox { cursor: help; outline: none; } .pdbox:focus rect { stroke-width: 3; }
  .pdtip { position: absolute; max-width: 280px; pointer-events: none; background: #fff; border: 1px solid #ccc;
           border-radius: 6px; padding: .45em .65em; font: .78rem/1.45 system-ui, sans-serif; color: #191919;
           box-shadow: 0 2px 8px rgba(0,0,0,.12); }
  .pdnar { font: .95rem/1.5 system-ui, sans-serif; color: #191919; min-height: 3em; margin: .6em 18px .4em; }
  .pdctl[hidden] { display: none; }
  .pdctl { margin: 0 18px; font: .85rem system-ui, sans-serif; display: flex; gap: .5em; align-items: center; }
  .pdctl button { font: inherit; padding: .35em .9em; border: 1px solid #ccc; border-radius: 6px; background: #fff;
                  cursor: pointer; } .pdctl button:disabled { opacity: .4; cursor: default; }
  .pdctl .pdnext { background: #257de0; border-color: #257de0; color: #fff; }
  .pdcount { color: #666; margin-left: .4em; }
  figure.pd figcaption { font: .75rem/1.5 system-ui, sans-serif; color: #666; margin: .7em 18px 0; }
  @media (max-width: 800px) { figure.pd { margin: 2em 0; } }
"""
