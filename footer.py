"""Builds footer.svg: the drawn Jeff from header.py works on his MacBook, turned
three-quarter toward it. The screen faces him and shows a placeholder of his portfolio; a large
CHAGEE cup stands on the desk. He stops typing and says "Click the screen to view my portfolio!".
Footer banner for the GitHub profile README, which wraps it in a link to leeguanfeng.com. Loops.

Reuses head(), torso(), arm() and logo() from header.py so both drawings stay the same person.
CHAGEE cup drawn from the official product photo (chagee.com.sg/en/product/fresh-milk-tea-series):
tall tapered paper cup, black domed lid, white rim band, navy floral body, white wreath roundel
with CHAGEE across it, white base rim.
CSS-only (GitHub strips scripts), cover-rect typing (works in Safari), prefers-reduced-motion still frame.
Run: python3 footer.py  (writes footer.svg next to this file)
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("hello", Path(__file__).with_name("header.py"))
h = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(h)

T = 10.0
W, H = 800, 220
X, WAIST_Y = 140, 236            # Jeff
DESK_Y = 206
MONO, FS = 0.6, 14
LINES = [("Click the screen", 1.2, 1.9), ("to view my portfolio!", 2.0, 2.9)]
TALK = (1.15, 2.95)
BUBBLE = (1.0, 8.6)
TYPING = [(0.0, 1.0), (8.8, T)]   # his hands move only here; otherwise he holds still
TILES = [0.4, 0.6, 0.8, 1.0]


def kf(name, frames):
    """frames: (time s, css) pairs, held until the next one (steps timing)."""
    return "@keyframes %s{%s}" % (name, "".join(f"{t / T * 100:.2f}%{{{c}}}" for t, c in frames))


def typing_kf(name, a, b, n):
    steps = [(0, "transform:scaleX(1)"), (a, "transform:scaleX(1)")]
    steps += [(a + (b - a) * j / n, f"transform:scaleX({1 - j / n:.3f})") for j in range(1, n + 1)]
    steps += [(BUBBLE[1], "transform:scaleX(0)"), (T, "transform:scaleX(1)")]
    return kf(name, steps)


def jitter(name, base, amp):
    """Small alternating rotation while typing, held at base otherwise."""
    fr = []
    for a, b in TYPING:
        t, k = a, 0
        while t < b:
            fr.append((t, f"transform:rotate({base + (amp if k % 2 else 0)}deg)"))
            t += 0.13
            k += 1
        fr.append((b, f"transform:rotate({base}deg)"))
    fr = sorted({round(t, 3): c for t, c in fr}.items())
    return kf(name, [(0, f"transform:rotate({base}deg)")] + fr + [(T, f"transform:rotate({base}deg)")])


def pop(at):
    return kf("", [])  # unused placeholder (kept out of output)


def macbook():
    """Space-grey MacBook, three-quarter view, lid open with the screen facing Jeff (left)."""
    # screen: parallelogram, right edge nearer the viewer so a little taller
    sx0, sx1 = 262, 560
    top_l, top_r, bot = 66, 54, 188
    lid = f"M{sx0} {top_l} L{sx1} {top_r} L{sx1} {bot} L{sx0} {bot} Z"
    # content is laid out in a 300x125 box, then mapped onto the screen with an affine skew
    sw, sh = 300, 125
    m = f"matrix({(sx1 - sx0 - 16) / sw:.4f},{(top_r - top_l) / sw:.4f},0,{(bot - top_l - 18) / sh:.4f},{sx0 + 8},{top_l + 8})"
    tiles = []
    for i, (k, name) in enumerate([("kara", "Kara"), ("nlb", "NLB Seat Booking+"), ("lintel", "Lintel"), ("snapbite", "SnapBite")]):
        x = 18 + i * 68
        tiles.append(f'''<g class="a" style="animation-name:t{i};opacity:0"><rect x="{x}" y="72" width="60" height="44" rx="6" fill="#f6f8fa" stroke="#d0d7de"/>
   <svg x="{x + 21}" y="77" width="18" height="18" viewBox="0 0 128 128">{h.logo(k)}</svg>
   <text x="{x + 30}" y="108" text-anchor="middle" style="font:600 6.5px -apple-system,Helvetica,Arial,sans-serif;fill:#57606a">{name}</text></g>''')
    page = f'''<rect width="{sw}" height="{sh}" fill="#ffffff"/>
  <rect width="{sw}" height="13" fill="#eaeef2"/><circle cx="8" cy="6.5" r="2.3" fill="#ff5f57"/><circle cx="15" cy="6.5" r="2.3" fill="#febc2e"/><circle cx="22" cy="6.5" r="2.3" fill="#28c840"/>
  <rect x="90" y="2.5" width="120" height="8" rx="4" fill="#fff"/><text x="150" y="9" text-anchor="middle" style="font:500 6px -apple-system,Helvetica,Arial,sans-serif;fill:#57606a">leeguanfeng.com</text>
  <text x="18" y="30" style="font:700 8px -apple-system,Helvetica,Arial,sans-serif;fill:#24292f">Lee Guan Feng</text>
  <text x="206" y="30" style="font:500 6px -apple-system,Helvetica,Arial,sans-serif;fill:#57606a">Projects</text><text x="238" y="30" style="font:500 6px -apple-system,Helvetica,Arial,sans-serif;fill:#57606a">About</text><text x="262" y="30" style="font:500 6px -apple-system,Helvetica,Arial,sans-serif;fill:#57606a">Contact</text>
  <text x="18" y="50" style="font:800 12px -apple-system,Helvetica,Arial,sans-serif;fill:#24292f">Free tools for everyday problems.</text>
  <rect x="18" y="56" width="120" height="4" rx="2" fill="#d0d7de"/>
  {"".join(tiles)}'''
    return f'''<g>
 <path d="{lid}" fill="#2b2d31" stroke="#111" stroke-width="1" stroke-linejoin="round"/>
 <g transform="{m}">{page}</g>
 <path d="M{sx0 + 8} {top_l + 8} L{sx1 - 8} {top_r + 8}" stroke="#000" stroke-width="2" opacity=".25"/>
 <path d="M{sx0 - 30} {DESK_Y} L{sx0} {bot} L{sx1} {bot} L{sx1 + 34} {DESK_Y} Z" fill="#b8bcc4" stroke="#6b7078" stroke-width="1" stroke-linejoin="round"/>
 <path d="M{sx0 - 30} {DESK_Y} H{sx1 + 34} v3 H{sx0 - 30} Z" fill="#8c9098"/>
 <path d="M{sx0 - 6} {bot + 4} H{sx1 + 6} L{sx1 + 16} {bot + 11} H{sx0 - 15} Z" fill="#3a3d43"/>
 <path d="M{(sx0 + sx1) / 2 - 34} {DESK_Y - 4} H{(sx0 + sx1) / 2 + 34} L{(sx0 + sx1) / 2 + 37} {DESK_Y - 1} H{(sx0 + sx1) / 2 - 37} Z" fill="#a4a8b0"/>
</g>'''


def chagee_cup(x, base):
    """Large CHAGEE paper cup (about 2.4:1 tall), from the official product photo."""
    hgt, wt, wb = 112, 46, 36
    top = base - hgt
    body = f"M{x - wt / 2} {top} L{x + wt / 2} {top} L{x + wb / 2} {base} L{x - wb / 2} {base} Z"
    half = lambda y: (wt + (wb - wt) * (y - top) / hgt) / 2
    band = lambda y0, y1: f"M{x - half(y0):.1f} {y0} L{x + half(y0):.1f} {y0} L{x + half(y1):.1f} {y1} L{x - half(y1):.1f} {y1} Z"
    cy = top + 56
    leaves = "".join(f'<path d="M0 -16 q2.6 -2 0 -5 q-2.6 3 0 5z" transform="rotate({a})" fill="#fff"/>' for a in range(-150, 151, 30) if abs(a) > 25)
    return f'''<g>
 <clipPath id="cup"><path d="{body}"/></clipPath>
 <path d="{body}" fill="#1e3a78" stroke="#0e1d40" stroke-width="1"/>
 <g clip-path="url(#cup)" fill="none" stroke="#9fb4dd" stroke-width=".8" opacity=".55">
  <path d="M{x - 26} {top + 26} q8 -6 14 2 q6 8 14 0 q6 -6 14 2 M{x - 26} {top + 92} q8 -6 14 2 q6 8 14 0 q6 -6 14 2"/>
  <path d="M{x - 20} {top + 34} q4 6 0 12 M{x + 16} {top + 30} q-4 6 0 12 M{x - 16} {top + 78} q4 6 0 12 M{x + 18} {top + 82} q-4 6 0 12"/>
  <circle cx="{x - 12}" cy="{top + 98}" r="3"/><circle cx="{x + 10}" cy="{top + 24}" r="3"/>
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


def build():
    css = [
        # three-quarter turn toward the laptop, held
        "@keyframes fc{0%,100%{transform:translateX(7px)}} @keyframes er{0%,100%{transform:translateX(-4px)}}",
        "@keyframes uaL{0%,100%{transform:rotate(-38deg)}}",
        jitter("faL", -38, -4), jitter("uaR", -55, 2), jitter("faR", -28, -5),
        kf("mo", [(0, "transform:scaleY(0)")] + [(TALK[0] + i * 0.09, f"transform:scaleY({.35 + .65 * (i % 3 == 1):.2f})") for i in range(int((TALK[1] - TALK[0]) / 0.09))] + [(TALK[1], "transform:scaleY(0)"), (T, "transform:scaleY(0)")]),
        kf("sm", [(0, "opacity:1"), (TALK[0], "opacity:0"), (TALK[1], "opacity:1"), (T, "opacity:1")]),
        kf("bl", [(0, "transform:scaleY(1)"), (3.6, "transform:scaleY(.12)"), (3.7, "transform:scaleY(1)"), (7.2, "transform:scaleY(.12)"), (7.3, "transform:scaleY(1)"), (T, "transform:scaleY(1)")]),
        kf("bub", [(0, "opacity:0"), (BUBBLE[0], "opacity:1"), (BUBBLE[1], "opacity:0"), (T, "opacity:0")]),
        *[typing_kf(f"ty{i}", a, b, len(s)) for i, (s, a, b) in enumerate(LINES)],
        *[kf(f"t{i}", [(0, "opacity:0"), (at, "opacity:1"), (T, "opacity:1")]) for i, at in enumerate(TILES)],
    ]
    # speech bubble between his head and the screen, tail pointing at his mouth
    bx, by = 214, 6
    bw = max(len(s) for s, _, _ in LINES) * FS * MONO + 32
    texts = []
    for i, (s, _, _) in enumerate(LINES):
        y = 25 + i * 19
        tw = len(s) * FS * MONO
        texts.append(f'<text x="16" y="{y}" textLength="{tw:.1f}" lengthAdjust="spacingAndGlyphs">{s}</text><rect class="a cov" style="animation-name:ty{i}" x="15" y="{y - 15}" width="{tw + 3:.1f}" height="20"/>')
    bubble = f'''<g class="a show" style="animation-name:bub;opacity:0" transform="translate({bx},{by})">
 <path class="bub" d="M12 0h{bw - 24:.0f}a12 12 0 0 1 12 12v22a12 12 0 0 1-12 12h-{bw - 24:.0f}a12 12 0 0 1-12-12v-4l-14 4l14 -14v-8a12 12 0 0 1 12-12z"/>
 {"".join(texts)}
</g>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="A drawing of Guan Feng at his MacBook, which shows his portfolio, with a large CHAGEE cup beside it. He says: Click the screen to view my portfolio!">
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
</defs>
<path d="M20 {DESK_Y + 3} H780" stroke="var(--desk)" stroke-width="3" stroke-linecap="round"/>
<g transform="translate({X},{WAIST_Y})">{h.arm("L")}{h.torso()}{h.arm("R")}
 <g transform="translate(0,-138) rotate(4)">{h.head()}</g>
</g>
{macbook()}
{chagee_cup(680, DESK_Y + 2)}
{bubble}
</svg>'''


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".svg")
    out.write_text(build())
    assert LINES[-1][2] < TALK[1] <= BUBBLE[1], "bubble closes before he finishes talking"
    print(out, out.stat().st_size, "bytes")
