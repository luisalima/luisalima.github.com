# Static pack recipe for "Which open-weight model to run?" (open weights, part 1).
# Titles/captions marked [mine] are Claude's proposals for Luisa to approve or rewrite.
import base64, pathlib, re

PATH = "/essays/three-numbers-open-weights/"
CROPS = pathlib.Path("/tmp/claude-1000/-Users-lu-code-write-publish/b61733e8-bcb3-4411-a640-f41e93157a8d/scratchpad/owcards")

TABLE_CSS = ("width:100%;border-collapse:collapse;font-size:14px;line-height:1.45;color:var(--ink)")
def table_html(head, rows):
    th = "".join(f'<th style="text-align:left;padding:8px 10px;border:0;border-bottom:1px solid #33404f;color:var(--muted);font-weight:600;text-transform:uppercase;font-size:12px;letter-spacing:.06em">{h}</th>' for h in head)
    tr = "".join("<tr>" + "".join(f'<td style="padding:9px 10px;border:0;border-bottom:1px solid #1d2530;vertical-align:top">{c}</td>' for c in r) + "</tr>" for r in rows)
    return f'<table style="{TABLE_CSS}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'
def table_md(head, rows):
    clean = lambda s: re.sub(r"<[^>]+>", "", s)
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(clean(c) for c in r) + " |" for r in rows])
def click(pg, sel, css): pg.evaluate("s => document.querySelector(s).click()", f"{sel} {css}")  # JS click: works on hidden controls

# --- 3. the model table ------------------------------------------------------------
MODELS = [("gpt-oss-20b", "gpt-oss-20b"), ("gemma-3-27b", "Gemma 3 27B"), ("gpt-oss-120b", "gpt-oss-120b"),
          ("qwen3-235b", "Qwen3-235B-A22B"), ("deepseek-v3", "DeepSeek-V3"), ("ergo", "Amazon Ergo")]
def read_tn(pg, sel):
    t = pg.inner_text(f"{sel} .stage")
    mem = re.search(r"MEMORY\s*\n+\s*([\d,.]+ (?:GB|TB))", t, re.I)[1]
    fits = re.search(r"fits: ([^\n.]*(?:\([^)]*\))?)", t)
    spd = re.search(r"SPEED\s*\n+\s*(≤ ?[\d,]+ tok/s)", t, re.I)
    return mem, (fits[1].strip() if fits else "–"), (spd[1] if spd else "–")
def build_tn(pg, sel):
    click(pg, sel, 'button[data-v="short"]')
    rows = []
    for v, name in MODELS:
        click(pg, sel, f'button[data-v="{v}"]'); click(pg, sel, 'button[data-v="16"]'); pg.wait_for_timeout(150)
        m16, _, _ = read_tn(pg, sel)
        click(pg, sel, 'button[data-v="4"]'); pg.wait_for_timeout(150)
        m4, fits4, s4 = read_tn(pg, sel)
        rows.append([f"<b>{name}</b>", m16, f"<b>{m4}</b>", fits4, s4])
    head = ["Model", "Weights 16-bit", "Weights 4-bit", "Smallest setup, 4-bit", "Speed ceiling, 4-bit"]
    pg.evaluate("([sel, h]) => { document.querySelector(sel + ' .stage').innerHTML = h }", [sel, table_html(head, rows)])
    return table_md(head, rows)

# --- 4. the levers table -----------------------------------------------------------
def build_lv(pg, sel):
    rows = []
    for v in ["params", "active", "precision", "context", "hardware", "tests"]:
        click(pg, sel, f'button[data-v="{v}"]'); pg.wait_for_timeout(150)
        d = pg.evaluate("""([sel, v]) => { const f = document.querySelector(sel);
            const b = f.querySelector(`button[data-v="${v}"]`);
            const cells = {}; f.querySelectorAll('.lv-n').forEach(n => cells[n.dataset.n] = n.classList.contains('on') ? n.querySelector('.lv-fx').textContent.trim() : '');
            return [b.querySelector('b').textContent, b.querySelector('small').textContent, cells]; }""", [sel, v])
        rows.append([f"<b>{d[0]}</b><br><span style='color:var(--muted)'>{d[1]}</span>"] + [d[2].get(k) or "–" for k in ("memory", "speed", "quality")])
    head = ["Lever", "Memory", "Speed", "Quality"]
    pg.evaluate("([sel, h]) => { document.querySelector(sel + ' .stage').innerHTML = h }", [sel, table_html(head, rows)])
    return table_md(head, rows)

# --- 6. photo + zoom ---------------------------------------------------------------
def add_zoom(pg, sel):
    u = lambda n: "data:image/png;base64," + base64.b64encode((CROPS / f"{n}.png").read_bytes()).decode()
    html = (f'<p class="lab" style="margin-top:18px">Zoom on the café</p><div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">'
            f'<div><img src="{u("crop-big")}" style="width:100%;image-rendering:pixelated;border-radius:6px"><p style="font-size:13px;color:var(--muted)">Big image, 16 shades: you can read CAFE</p></div>'
            f'<div><img src="{u("crop-small")}" style="width:100%;border-radius:6px"><p style="font-size:13px;color:var(--muted)">Small image, exact colours: a blur</p></div></div>')
    pg.evaluate("([sel, h]) => { document.querySelector(sel + ' .stage').insertAdjacentHTML('beforeend', h) }", [sel, html])

STEP = lambda pg, sel: click(pg, sel, "button")
FIGS = [
 {"kind": "gif", "sel": "figure.st", "hide": ["button"],
  "title": "Start at the top and step down",
  "alt": "Bars step down from a frontier model to smaller models and fewer bits; the last step above the 'good enough' line and fast enough is the one to buy",
  "caption": "Illustrative numbers: the real ones come from the test set.",
  "settle": 220, "frames": [(STEP, 120)] + [(None, 120)] * 12 + [(None, 3500)]},
 {"kind": "gif", "sel": "figure.sd", "hide": ["button"],
  "title": "What the model learned versus what’s on the desk",
  "alt": "A grid of parameters stays the same while the context changes with each new request",
  "caption": "The parameters stay the same for every request; only the context on the desk changes. [mine]",
  "frames": [(None, 2200)] + [(lambda pg, sel: click(pg, sel, "button"), 2200)] * 3},
 {"kind": "table", "sel": "figure.tn", "build": build_tn,
  "title": "Memory and speed for six open-weight models, at 16-bit and 4-bit [mine]",
  "alt": "Table: weights in GB at 16-bit and 4-bit, the smallest setup that fits at 4-bit, and the speed ceiling for six open-weight models",
  "caption": "Estimated ceilings for a short question. How much a long input adds depends on the model’s architecture (next post). Parameter counts are from each model card; bandwidth comes from vendor spec sheets."},
 {"kind": "table", "sel": "figure.lv", "build": build_lv,
  "title": "Which of the three numbers each lever moves [mine]",
  "alt": "Table: six levers (parameters, active parameters, precision, context, hardware, your test set) and how each moves memory, speed and quality",
  "caption": "Precision and context move all three. Everything else moves one or two."},
 {"kind": "gif", "sel": "figure.rw",
  "title": "Rounding every parameter, for the '0.5208' parameter example",
  "alt": "As precision drops from 16 to 2 bits, the parameter snaps further from its value and at 2-bit the model's top next word flips from 'mat' to 'keyboard'",
  "caption": "A toy example: 5 words with 64 made-up parameters each, rounded the simplest way. Real models have billions of parameters and round in small blocks, each with its own scale, so they lose much less than this toy example at the same number of bits.",
  "frames": [(lambda pg, sel, b=b: click(pg, sel, f'button[data-b="{b}"]'), 1800 if b != 2 else 3500) for b in (16, 8, 4, 3, 2)]},
 {"kind": "still", "sel": "figure.pq", "hide": [".pills", ".lab:first-child"], "setup": add_zoom,
  "title": "Same memory: a big image with rounded colours beats a small exact one [mine]",
  "alt": "A big image at 4-bit colour next to a small image with exact colours, same memory; zoomed in, the café sign is readable only in the big one",
  "caption": "Colour depth works like precision: bits per value. Zoomed in, only the big image keeps the sign readable. [mine]"},
]
