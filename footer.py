"""Builds footer.svg: the drawn Jeff from header.py sits behind his MacBook (lid leaning
back so its top edge is the longer one, Apple logo foreshortened to match) and types, a large CHAGEE cup beside him. The window to the right shows a
placeholder of his portfolio, and he says "Click the screen to view my portfolio!". The README
wraps the image in a link to leeguanfeng.com. Loops.

Reuses head(), torso(), arm() and logo() from header.py so both drawings stay the same person.
CHAGEE cup drawn from the official product photo (chagee.com.sg/en/product/fresh-milk-tea-series):
tall tapered paper cup, black domed lid, white rim band, navy floral body, white wreath roundel
with CHAGEE across it, white base rim.
CSS-only (GitHub strips scripts), cover-rect typing (works in Safari), prefers-reduced-motion still frame.
Run: python3 footer.py  (writes footer.svg next to this file)
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("header", Path(__file__).with_name("header.py"))
h = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(h)

T = 10.0
W, H = 800, 220
X, WAIST_Y = 210, 236
DESK_Y = 214
MONO, FS = 0.6, 14
SX, SY, SW, SH = 380, 58, 390, 150       # portfolio window
SAY = ("Click the screen to view my portfolio!", 3.0, 4.4)
BUBBLE = (2.8, 9.0)
TYPING = (0.3, 2.7)                      # he types, then stops and holds still while he talks
TILES = [0.6, 1.0, 1.4, 1.8]
APPLE = "M15.6 12.4c0-2.6 2.1-3.8 2.2-3.9-1.2-1.8-3.1-2-3.7-2-1.6-.2-3.1.9-3.9.9-.8 0-2-.9-3.4-.9-1.7 0-3.3 1-4.2 2.6-1.8 3.1-.5 7.7 1.3 10.2.9 1.2 1.9 2.6 3.2 2.6 1.3-.1 1.8-.8 3.3-.8 1.5 0 2 .8 3.4.8 1.4 0 2.3-1.3 3.1-2.5 1-1.4 1.4-2.8 1.4-2.9 0 0-2.7-1-2.7-4.1zM13.1 4.8c.7-.9 1.2-2 1-3.2-1 0-2.3.7-3 1.6-.7.8-1.2 2-1.1 3.1 1.2.1 2.3-.6 3.1-1.5z"


def kf(name, frames):
    """frames: (time s, css) pairs, held until the next one (steps timing)."""
    return "@keyframes %s{%s}" % (name, "".join(f"{t / T * 100:.2f}%{{{c}}}" for t, c in frames))


def chagee_cup(x, base):
    """Large CHAGEE paper cup (about 2.4:1 tall), from the official product photo."""
    hgt, wt, wb = 84, 42, 33
    top = base - hgt
    body = f"M{x - wt / 2} {top} L{x + wt / 2} {top} L{x + wb / 2} {base} L{x - wb / 2} {base} Z"
    half = lambda y: (wt + (wb - wt) * (y - top) / hgt) / 2
    band = lambda y0, y1: f"M{x - half(y0):.1f} {y0} L{x + half(y0):.1f} {y0} L{x + half(y1):.1f} {y1} L{x - half(y1):.1f} {y1} Z"
    cy = top + 44
    leaves = "".join(f'<path d="M0 -16 q2.6 -2 0 -5 q-2.6 3 0 5z" transform="rotate({a})" fill="#fff"/>' for a in range(-150, 151, 30) if abs(a) > 25)
    return f'''<g>
 <clipPath id="cup"><path d="{body}"/></clipPath>
 <path d="{body}" fill="#1e3a78" stroke="#0e1d40" stroke-width="1"/>
 <g clip-path="url(#cup)" fill="none" stroke="#9fb4dd" stroke-width=".8" opacity=".55">
  <path d="M{x - 26} {top + 22} q8 -6 14 2 q6 8 14 0 q6 -6 14 2 M{x - 26} {top + 68} q8 -6 14 2 q6 8 14 0 q6 -6 14 2"/>
  <path d="M{x - 20} {top + 26} q4 6 0 12 M{x + 16} {top + 24} q-4 6 0 12 M{x - 16} {top + 58} q4 6 0 12 M{x + 18} {top + 62} q-4 6 0 12"/>
  <circle cx="{x - 12}" cy="{top + 74}" r="3"/><circle cx="{x + 10}" cy="{top + 20}" r="3"/>
 </g>
 <path d="{band(top, top + 13)}" fill="#f4f6fa"/>
 <path d="{band(base - 6, base)}" fill="#f4f6fa" stroke="#c9ced8" stroke-width=".6"/>
 <g transform="translate({x},{cy})"><circle r="16" fill="none" stroke="#fff" stroke-width="1.3"/>{leaves}</g>
 <text x="{x}" y="{cy + 3.2}" text-anchor="middle" style="font:700 8px -apple-system,Helvetica,Arial,sans-serif;letter-spacing:.6px;fill:#fff;paint-order:stroke;stroke:#1e3a78;stroke-width:2.4px">CHAGEE</text>
 <path d="M{x - wt / 2 - 3} {top + 1} Q{x - wt / 2 - 3} {top - 5} {x - wt / 2 + 2} {top - 6} H{x + wt / 2 - 2} Q{x + wt / 2 + 3} {top - 5} {x + wt / 2 + 3} {top + 1} Z" fill="#141414"/>
 <path d="M{x - 17} {top - 6} Q{x - 16} {top - 15} {x - 8} {top - 15} H{x + 8} Q{x + 16} {top - 15} {x + 17} {top - 6} Z" fill="#1d1d1d"/>
 <ellipse cx="{x + 6}" cy="{top - 13.5}" rx="3.2" ry="1" fill="#000"/>
 <path d="M{x - 12} {top - 11} H{x - 2}" stroke="#444" stroke-width="1.2" stroke-linecap="round"/>
</g>'''


def portfolio():
    """Placeholder of leeguanfeng.com inside a browser window."""
    tiles = []
    for i, (k, name) in enumerate([("kara", "Kara"), ("nlb", "NLB Seat Booking+"), ("lintel", "Lintel"), ("snapbite", "SnapBite")]):
        x = SX + 18 + i * 90
        tiles.append(f'''<g class="a" style="animation-name:t{i};opacity:0"><rect x="{x}" y="{SY + 84}" width="80" height="56" rx="8" fill="#f6f8fa" stroke="#d0d7de"/>
  <svg x="{x + 28}" y="{SY + 91}" width="24" height="24" viewBox="0 0 128 128">{h.logo(k)}</svg>
  <text x="{x + 40}" y="{SY + 131}" text-anchor="middle" style="font:600 8.5px -apple-system,Helvetica,Arial,sans-serif;fill:#57606a">{name}</text></g>''')
    sans = "-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
    nav = "".join(f'<text x="{SX + SW - x}" y="{SY + 42}" style="font:500 9px {sans};fill:#57606a">{t}</text>' for x, t in [(132, "Projects"), (84, "About"), (50, "Contact")])
    return f'''<clipPath id="win"><rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" rx="10"/></clipPath>
<g clip-path="url(#win)">
 <rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" fill="#ffffff"/>
 <rect x="{SX}" y="{SY}" width="{SW}" height="24" fill="#eaeef2"/>
 <circle cx="{SX + 14}" cy="{SY + 12}" r="4.5" fill="#ff5f57"/><circle cx="{SX + 28}" cy="{SY + 12}" r="4.5" fill="#febc2e"/><circle cx="{SX + 42}" cy="{SY + 12}" r="4.5" fill="#28c840"/>
 <rect x="{SX + 115}" y="{SY + 5}" width="160" height="14" rx="7" fill="#fff"/>
 <text x="{SX + 195}" y="{SY + 15.5}" text-anchor="middle" style="font:500 9px {sans};fill:#57606a">leeguanfeng.com</text>
 <text x="{SX + 18}" y="{SY + 42}" style="font:700 10.5px {sans};fill:#24292f">Lee Guan Feng</text>{nav}
 <text x="{SX + 18}" y="{SY + 66}" style="font:800 16px {sans};fill:#24292f">Free tools for everyday problems.</text>
 <rect x="{SX + 18}" y="{SY + 73}" width="150" height="5" rx="2.5" fill="#d0d7de"/>
 {"".join(tiles)}
</g>
<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" rx="10" fill="none" stroke="var(--edge)"/>'''


def build():
    css = []
    # typing: shoulders tick while he types; still afterwards
    tick, t = [], TYPING[0]
    while t < TYPING[1]:
        tick += [(t, "transform:translateY(0)"), (t + 0.12, "transform:translateY(1.2px)")]
        t += 0.24
    css.append(kf("tk", [(0, "transform:translateY(0)")] + tick + [(TYPING[1], "transform:translateY(0)"), (T, "transform:translateY(0)")]))
    css.append(kf("bl", [(0, "transform:scaleY(1)"), (2.2, "transform:scaleY(.12)"), (2.3, "transform:scaleY(1)"), (7.6, "transform:scaleY(.12)"), (7.7, "transform:scaleY(1)"), (T, "transform:scaleY(1)")]))
    css.append("@keyframes uaL{0%,100%{transform:rotate(14deg)}} @keyframes uaR{0%,100%{transform:rotate(-14deg)}}")
    s, a, b = SAY
    mo = [(0, "transform:scaleY(0)")] + [(a + i * 0.09, f"transform:scaleY({.35 + .65 * (i % 3 == 1):.2f})") for i in range(int((b - a) / 0.09))] + [(b, "transform:scaleY(0)"), (T, "transform:scaleY(0)")]
    css.append(kf("mo", mo))
    css.append(kf("sm", [(0, "opacity:1"), (a, "opacity:0"), (b, "opacity:1"), (T, "opacity:1")]))
    css.append(kf("bub", [(0, "opacity:0"), (BUBBLE[0], "opacity:1"), (BUBBLE[1], "opacity:0"), (T, "opacity:0")]))
    n = len(s)
    css.append(kf("ty", [(0, "transform:scaleX(1)"), (a, "transform:scaleX(1)")] + [(a + (b - a) * j / n, f"transform:scaleX({1 - j / n:.3f})") for j in range(1, n + 1)] + [(BUBBLE[1], "transform:scaleX(0)"), (T, "transform:scaleX(1)")]))
    css += [kf(f"t{i}", [(0, "opacity:0"), (at, "opacity:1"), (T, "opacity:1")]) for i, at in enumerate(TILES)]

    tw = n * FS * MONO
    bx, by, bw = 300, 8, tw + 32
    bubble = f'''<g class="a show" style="animation-name:bub;opacity:0" transform="translate({bx},{by})">
 <path class="bub" d="M12 0h{bw - 24:.0f}a12 12 0 0 1 12 12v8a12 12 0 0 1-12 12h-{bw - 24:.0f}a12 12 0 0 1-12-12v-1l-24 6l24 -13a12 12 0 0 1 12-12z"/>
 <text x="16" y="21" textLength="{tw:.1f}" lengthAdjust="spacingAndGlyphs">{s}</text><rect class="a cov" style="animation-name:ty" x="15" y="6" width="{tw + 3:.1f}" height="20"/>
</g>'''
    lid_top, lid_bot = 140, DESK_Y
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="A drawing of Guan Feng typing on his MacBook next to a large CHAGEE cup, beside a window showing his portfolio. He says: Click the screen to view my portfolio!">
<style>
:root{{--ink:#24292f;--card:#ffffff;--edge:#d0d7de;--desk:#d0d7de;--line:#0e0f12}}
@media (prefers-color-scheme:dark){{:root{{--ink:#e6edf3;--card:#161b22;--edge:#3d444d;--desk:#3d444d;--line:#6b7280}}}}
text{{fill:var(--ink);font:600 {FS}px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.bub{{fill:var(--card);stroke:var(--edge);stroke-width:2}}
.shirt{{stroke:var(--line);stroke-width:1}}
.a{{animation-duration:{T}s;animation-iteration-count:infinite;animation-timing-function:steps(1,end)}}
.cov{{fill:var(--card);transform-box:fill-box;transform-origin:100% 0}}
.fb{{transform-box:fill-box;transform-origin:50% 50%}}
@media (prefers-reduced-motion:reduce){{.a{{animation:none!important}} .cov{{display:none}} .show{{opacity:1!important}} [style*="animation-name:t"]{{opacity:1!important}}}}
{chr(10).join(css)}
</style>
<defs>
 <clipPath id="fcl"><path d="M-28 -46 C-28 -70 28 -70 28 -46 C28 -33 26 -23 22 -15 L13 -5 Q7 -1 0 -1 Q-7 -1 -13 -5 L-22 -15 C-26 -23 -28 -33 -28 -46 Z"/></clipPath>
 <linearGradient id="iris" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a140a"/><stop offset=".55" stop-color="#7a3d1a"/><stop offset="1" stop-color="#c8783a"/></linearGradient>
 <linearGradient id="lid" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d5d9df"/><stop offset="1" stop-color="#a9aeb6"/></linearGradient>
 <radialGradient id="glow"><stop offset="0" stop-color="#9cc7ff"/><stop offset="1" stop-color="#9cc7ff" stop-opacity="0"/></radialGradient>
</defs>
<g transform="translate({X},{WAIST_Y})">
 <g class="a" style="animation-name:tk">{h.torso()}{h.arm("L")}{h.arm("R")}
  <g transform="translate(0,-138)">{h.head()}<ellipse cx="0" cy="-20" rx="44" ry="34" fill="url(#glow)" opacity=".3"/></g>
 </g>
</g>
<!-- MacBook lid from behind: rounded aluminium slab, Apple logo -->
<path d="M{X - 92} {lid_bot} L{X - 106} {lid_top + 6} Q{X - 106} {lid_top} {X - 99} {lid_top} H{X + 99} Q{X + 106} {lid_top} {X + 106} {lid_top + 6} L{X + 92} {lid_bot} Z" fill="url(#lid)" stroke="var(--line)" stroke-width="1"/>
<path d="M{X - 92} {lid_bot - 3} H{X + 92}" stroke="#8d939c" stroke-width="1.5"/>
<g transform="translate({X},{lid_top + 36}) matrix(1.08,0,0,.78,0,0)"><path transform="translate(-10.5,-13)" d="{APPLE}" fill="#eef1f5"/></g>
{chagee_cup(62, DESK_Y + 1)}
<path d="M20 {DESK_Y + 2} H{SX - 20}" stroke="var(--desk)" stroke-width="3" stroke-linecap="round"/>
{portfolio()}
{bubble}
</svg>'''


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".svg")
    out.write_text(build())
    assert SAY[2] < BUBBLE[1] and TYPING[1] < SAY[1], "talking overlaps typing or outlasts the bubble"
    print(out, out.stat().st_size, "bytes")
