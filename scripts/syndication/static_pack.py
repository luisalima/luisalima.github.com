#!/usr/bin/env python3
"""Interactive essay -> static syndication pack (dev.to, Medium, Substack).

Each interactive figure becomes what its point needs: a still, a GIF (when the change IS the point)
or a table (when it's a lookup). Controls and "press/pick" wording are removed; the title states the claim;
the caption ends with a link to the interactive version.

  source ~/.cache/wp-render/env.sh
  python3 website/scripts/syndication/static_pack.py <slug> [--base http://localhost:4330]

Recipe: recipes/<slug>.py defines FIGS = [ {...}, ... ] (see three-numbers-open-weights.py).
Output: website/public/social/<slug>/static/NN.(png|gif) + pack.json (title, alt, caption, markdown table).
"""
import importlib.util, io, json, pathlib, sys
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
W, SCALE, GIF_W = 700, 2, 700          # page width, retina for stills, GIF pixel width (1x keeps files small)

PREP = """([sel, title, caption, hide]) => {
  const f = document.querySelector(sel); f.scrollIntoView();
  const t = f.querySelector('.ow-t'); if (t) t.textContent = title;
  let n = f.querySelector('.ow-n'); if (!n) { n = document.createElement('figcaption'); n.className = 'ow-n'; f.appendChild(n); }
  n.innerHTML = caption + ' <b>Interactive version: luisalima.com</b>';
  for (const s of hide) f.querySelectorAll(s).forEach(e => e.style.display = 'none');
  for (const e of document.querySelectorAll('body *')) { const p = getComputedStyle(e).position; if ((p === 'fixed' || p === 'sticky') && !f.contains(e)) e.style.visibility = 'hidden'; }
  return true; }"""

def clean(s): return s.replace(" [mine]", "").replace("[mine]", "").strip()

def load_recipe(slug):
    spec = importlib.util.spec_from_file_location("r", HERE / "recipes" / f"{slug}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def shot(el):
    return Image.open(io.BytesIO(el.screenshot(animations="allow")))

def save_gif(frames, durations, path):
    small = [f.resize((GIF_W, round(f.height * GIF_W / f.width)), Image.LANCZOS).convert("RGB") for f in frames]
    pal = small[-1].quantize(colors=128, method=Image.MEDIANCUT)          # one palette for all frames: no flicker
    q = [s.quantize(palette=pal, dither=Image.Dither.NONE) for s in small]
    q[0].save(path, save_all=True, append_images=q[1:], duration=durations, loop=0, optimize=True, disposal=1)

def main():
    slug = sys.argv[1]
    base = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else "https://luisalima.com"
    r = load_recipe(slug)
    out = ROOT / "website" / "public" / "social" / slug / "static"; out.mkdir(parents=True, exist_ok=True)
    pack = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for i, fig in enumerate(r.FIGS, 1):
            scale = 1 if fig["kind"] == "gif" else SCALE
            pg = b.new_page(viewport={"width": W, "height": 1000}, device_scale_factor=scale)
            pg.goto(f"{base}{r.PATH}"); pg.wait_for_timeout(2000)
            sel = fig["sel"]
            if fig.get("setup"): fig["setup"](pg, sel)
            pg.evaluate(PREP, [sel, clean(fig["title"]), clean(fig["caption"]), fig.get("hide", [])]); pg.wait_for_timeout(300)
            el = pg.query_selector(sel)
            entry = {k: clean(fig[k]) for k in ("title", "alt", "caption")}
            entry["mine"] = [k for k in ("title", "caption") if "[mine]" in fig[k]]
            if fig["kind"] == "gif":
                frames, durs = [], []
                for action, hold in fig["frames"]:
                    if action: action(pg, sel)
                    pg.wait_for_timeout(fig.get("settle", 700)); frames.append(shot(el)); durs.append(hold)
                path = out / f"{i:02d}.gif"; save_gif(frames, durs, path)
            else:
                if fig["kind"] == "table": entry["markdown"] = fig["build"](pg, sel)
                pg.wait_for_timeout(400)
                path = out / f"{i:02d}.png"; shot(el).save(path, optimize=True)
            entry["file"] = f"/social/{slug}/static/{path.name}"; entry["kb"] = round(path.stat().st_size / 1024)
            pack.append(entry); print(f"{path.name}  {entry['kb']} KB  {fig['kind']}  {fig['title']}")
            pg.close()
    (out / "pack.json").write_text(json.dumps({"slug": slug, "url": f"https://luisalima.com{r.PATH}", "figs": pack}, indent=1))

if __name__ == "__main__":
    main()
