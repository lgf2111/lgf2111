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
DESK_Y = 206          # where things stand on the table
TABLE_Y = 190         # far edge of the table top
UA, FA = 36, -128     # arm angles: elbows out, forearms in toward the keyboard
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
    """Large CHAGEE paper cup, after the official product photo: black lid with an overhanging rim
    and a raised top, white band, navy body with dense white florals at the top and bottom, a thin
    roundel with a wreath of small motifs, and a wide CHAGEE wordmark curving round the cylinder."""
    import random
    rnd = random.Random(7)                       # fixed seed: same pattern every build
    hgt, wt, wb = 84, 42, 33
    top = base - hgt
    half = lambda y: (wt + (wb - wt) * (y - top) / hgt) / 2
    sag = 2.2                                    # how far a horizontal line dips at the cup's centre (we look down a little)
    def ring(y):                                 # front half of the cup's circumference at height y
        w = half(y)
        return f"{x - w:.1f} {y:.1f} Q{x:.1f} {y + 2 * sag:.1f} {x + w:.1f} {y:.1f}"
    body = f"M{x - wt / 2} {top} L{x - wb / 2} {base} Q{x} {base + 2 * sag} {x + wb / 2} {base} L{x + wt / 2} {top} Z"
    band = lambda y0, y1: f"M{ring(y0)} L{x + half(y1):.1f} {y1} Q{x:.1f} {y1 + 2 * sag:.1f} {x - half(y1):.1f} {y1} Z"
    # florals: short white branches and dots, dense near the top and bottom, sparse in the middle
    marks = []
    for _ in range(260):
        y = top + 9 + hgt * (rnd.random() ** 1.6 * .32 if rnd.random() < .5 else 1 - rnd.random() ** 1.6 * .3 - .1)
        u = rnd.uniform(-1, 1)
        px = x + u * half(y) * .96
        py = y + sag * (1 - u * u)
        if rnd.random() < .3:
            marks.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rnd.uniform(.18, .42):.2f}"/>')
        else:
            a1 = rnd.uniform(0, 6.28)
            l = rnd.uniform(1.2, 3.2)
            import math
            marks.append(f'<path d="M{px:.1f} {py:.1f} q{l * math.cos(a1) * .6:.1f} {l * math.sin(a1) * .6:.1f} {l * math.cos(a1 + .5):.1f} {l * math.sin(a1 + .5):.1f}" fill="none" stroke-width=".35"/>')
    cy = top + 45
    wreath = "".join(f'<ellipse cx="0" cy="-10.6" rx="{1.1 if i % 2 else 1.7}" ry=".8" opacity=".85" transform="rotate({a})"/>'
                     for i, a in enumerate(range(-160, 161, 20)) if abs(a) > 55 and abs(a) < 125 or abs(a) > 140 or abs(a) < 40)
    return f'''<g>
 <defs>
  <clipPath id="cup"><path d="{body}"/></clipPath>
  <linearGradient id="cyl" x1="0" x2="1"><stop offset="0" stop-color="#000" stop-opacity=".45"/><stop offset=".3" stop-color="#fff" stop-opacity=".18"/><stop offset=".42" stop-color="#fff" stop-opacity=".05"/><stop offset=".8" stop-color="#000" stop-opacity=".2"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></linearGradient>
  <path id="cupt" d="M{ring(cy + 2.6)}"/>
 </defs>
 <path d="{body}" fill="#22407e"/>
 <g clip-path="url(#cup)">
  <g fill="#dfe6f5" stroke="#dfe6f5" opacity=".75">{"".join(marks)}</g>
  <g transform="translate({x},{cy}) scale(.9,1)" fill="#eef2fa">
   <circle r="16" fill="none" stroke="#c9d3ea" stroke-width=".5"/>
   <circle r="13" fill="none" stroke="#c9d3ea" stroke-width=".35"/>
   {wreath}
  </g>
  <text style="font:500 6.4px -apple-system,Helvetica,Arial,sans-serif;letter-spacing:.9px;fill:#f6f8fc;paint-order:stroke;stroke:#152c5e;stroke-width:1.8px;stroke-linejoin:round"><textPath href="#cupt" startOffset="50%" text-anchor="middle">CHAGEE</textPath></text>
  <path d="{band(top, top + 7)}" fill="#f1f3f6"/>
  <path d="{band(base - 4, base + 1)}" fill="#f1f3f6"/>
  <path d="{body}" fill="url(#cyl)"/>
 </g>
 <path d="M{x - wt / 2 - 2.5} {top + .5} Q{x} {top + 2 * sag + 1} {x + wt / 2 + 2.5} {top + .5} L{x + wt / 2 + 2.5} {top - 2.5} Q{x + wt / 2 + 2.5} {top - 5} {x + wt / 2} {top - 5} H{x - wt / 2} Q{x - wt / 2 - 2.5} {top - 5} {x - wt / 2 - 2.5} {top - 2.5} Z" fill="#161616"/>
 <path d="M{x - wt / 2 - 2} {top - 1.5} Q{x} {top + 2.4} {x + wt / 2 + 2} {top - 1.5}" fill="none" stroke="#3a3a3a" stroke-width=".7"/>
 <path d="M{x - 17} {top - 5} Q{x - 16.5} {top - 11} {x - 11} {top - 11.5} H{x + 11} Q{x + 16.5} {top - 11} {x + 17} {top - 5} Z" fill="#1e1e1e"/>
 <path d="M{x - 13} {top - 9.6} H{x + 6}" stroke="#4a4a4a" stroke-width=".9" stroke-linecap="round"/>
 <rect x="{x - 3.5}" y="{top - 14}" width="7" height="3" rx="1.2" fill="#0c0c0c"/>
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
    css.append(f"@keyframes uaL{{0%,100%{{transform:rotate({UA}deg)}}}} @keyframes uaR{{0%,100%{{transform:rotate({-UA}deg)}}}}")
    # forearms tap while typing (left and right out of step), then hold
    for side, sgn, off in (("L", 1, 0), ("R", -1, 0.12)):
        fr, t, k = [(0, f"transform:rotate({sgn * FA}deg)")], TYPING[0] + off, 0
        while t < TYPING[1]:
            fr.append((t, f"transform:rotate({sgn * (FA + (5 if k % 2 else 0))}deg)"))
            t, k = t + 0.24, k + 1
        fr += [(TYPING[1] + 0.1, f"transform:rotate({sgn * FA}deg)"), (T, f"transform:rotate({sgn * FA}deg)")]
        css.append(kf(f"fa{side}", fr))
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
    lid_top, lid_bot = 150, H + 2   # lid runs to the bottom edge; the keyboard and his typing hands sit behind it
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="A drawing of Guan Feng typing on his MacBook next to a large CHAGEE cup, beside a window showing his portfolio. He says: Click the screen to view my portfolio!">
<style>
:root{{--ink:#24292f;--card:#ffffff;--edge:#d0d7de;--desk:#d0d7de;--line:#0e0f12;--table:#e3c9a4;--table-edge:#c9a77a}}
@media (prefers-color-scheme:dark){{:root{{--ink:#e6edf3;--card:#161b22;--edge:#3d444d;--desk:#3d444d;--line:#6b7280;--table:#5b4632;--table-edge:#7a5f44}}}}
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
<g transform="translate({X},{WAIST_Y})"><g class="a" style="animation-name:tk">{h.torso()}</g></g>
<!-- table: the top recedes from the near edge (bottom) to the far edge behind the laptop -->
<path d="M0 {H} L14 {TABLE_Y} H{SX - 22} L{SX - 8} {H} Z" fill="var(--table)"/>
<path d="M14 {TABLE_Y} H{SX - 22}" stroke="var(--table-edge)" stroke-width="2" stroke-linecap="round"/>
<g transform="translate({X},{WAIST_Y})"><g class="a" style="animation-name:tk">{h.arm("L")}{h.arm("R")}
 <g transform="translate(0,-138)">{h.head()}<ellipse cx="0" cy="-20" rx="44" ry="34" fill="url(#glow)" opacity=".3"/></g>
</g></g>
<!-- MacBook from behind: lid leaning back (top edge longer), base on the table, Apple logo -->
<path d="M{X - 76} {lid_bot} L{X - 80} {lid_top + 6} Q{X - 80} {lid_top} {X - 74} {lid_top} H{X + 74} Q{X + 80} {lid_top} {X + 80} {lid_top + 6} L{X + 76} {lid_bot} Z" fill="url(#lid)" stroke="var(--line)" stroke-width="1"/>
<g transform="translate({X},{lid_top + 40}) matrix(1.04,0,0,.86,0,0)"><path transform="translate(-10.5,-13)" d="{APPLE}" fill="#eef1f5"/></g>
{chagee_cup(62, DESK_Y + 4)}
{portfolio()}
{bubble}
</svg>'''


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".svg")
    out.write_text(build())
    assert SAY[2] < BUBBLE[1] and TYPING[1] < SAY[1], "talking overlaps typing or outlasts the bubble"
    print(out, out.stat().st_size, "bytes")
