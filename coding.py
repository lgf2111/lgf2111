"""Builds github-coding.svg: the drawn Jeff from hello.py sits behind his laptop and types,
while the editor beside him fills with code and ends on a deploy line. Footer banner for the
GitHub profile README; the README wraps it in a link to leeguanfeng.com. Loops.

Reuses head(), torso() and arm() from hello.py so both drawings stay the same person.
CSS-only (GitHub strips scripts), cover-rect typing (works in Safari), prefers-reduced-motion still frame.
Run: python3 github-coding.py  (writes github-coding.svg next to this file)
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("hello", Path(__file__).with_name("hello.py"))
h = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(h)

T = 10.0
W, H = 800, 220
X, WAIST_Y = 210, 236
MONO, FS = 0.6, 13
EX, EY, EW, EH = 380, 22, 390, 176      # editor window

# (indent, [(text, colour)...]) one code line each; typed one after another
C_KW, C_FN, C_STR, C_TX, C_CM, C_OK = "#ff7b72", "#d2a8ff", "#a5d6ff", "#e6edf3", "#8b949e", "#3fb950"
CODE = [
    (0, [("// build something people use every day", C_CM)]),
    (0, [("const ", C_KW), ("idea", C_TX), (" = ", C_KW), ("listen", C_FN), ("(", C_TX), ("everyday.problems", C_TX), (")", C_TX)]),
    (0, [("const ", C_KW), ("tool", C_TX), (" = ", C_KW), ("build", C_FN), ("(idea, { free: ", C_TX), ("true", C_KW), (" })", C_TX)]),
    (0, [("ship", C_FN), ("(tool)", C_TX)]),
    (0, [("polish", C_FN), ("(tool)  ", C_TX), ("// again, and again", C_CM)]),
]
DEPLOY = "✓ live at leeguanfeng.com"
TYPE_START, CPS, GAP = 0.6, 30, 0.3    # chars per second, pause between lines
HOLD_END = 9.4                          # everything fades before the loop restarts


def line_times():
    t, out = TYPE_START, []
    for _, parts in CODE:
        n = sum(len(s) for s, _ in parts)
        out.append((t, t + n / CPS, n))
        t += n / CPS + GAP
    return out, t


def kf(name, frames):
    """frames: list of (time s, css); held steps between them."""
    body = "".join(f"{t / T * 100:.2f}%{{{css}}}" for t, css in frames)
    return f"@keyframes {name}{{{body}}}"


def build():
    times, t_deploy = line_times()
    css = []
    lines = []
    for i, ((indent, parts), (a, b, n)) in enumerate(zip(CODE, times)):
        y = EY + 50 + i * 21
        x0 = EX + 40 + indent * FS * MONO
        tw = n * FS * MONO
        spans, cx = [], x0
        for s, col in parts:
            w = len(s) * FS * MONO
            spans.append(f'<text x="{cx:.1f}" y="{y}" fill="{col}" textLength="{w:.1f}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{s}</text>')
            cx += w
        lines.append(f'<text x="{EX + 14}" y="{y}" fill="#6e7681">{i + 1}</text>' + "".join(spans)
                     + f'<rect class="a cov" style="animation-name:ty{i}" x="{x0 - 1:.1f}" y="{y - 13}" width="{tw + 3:.1f}" height="18"/>')
        steps = [(0, "transform:scaleX(1)"), (a, "transform:scaleX(1)")]
        k = max(1, n // 2)                                   # two chars per step keeps the CSS small
        steps += [(a + (b - a) * j / k, f"transform:scaleX({1 - j / k:.3f})") for j in range(1, k + 1)]
        steps += [(HOLD_END + 0.4, "transform:scaleX(0)"), (T, "transform:scaleX(1)")]
        css.append(kf(f"ty{i}", steps))

    dy = EY + 50 + len(CODE) * 21 + 12
    css.append(kf("dp", [(0, "opacity:0"), (t_deploy + 0.2, "opacity:0"), (t_deploy + 0.5, "opacity:1"), (HOLD_END, "opacity:1"), (HOLD_END + 0.4, "opacity:0"), (T, "opacity:0")]))
    css.append(kf("cd", [(0, "opacity:1"), (HOLD_END, "opacity:1"), (HOLD_END + 0.4, "opacity:0"), (T, "opacity:1")]))
    # typing: shoulders and head tick a little while code appears; still once it's done
    tick = []
    t = TYPE_START
    while t < t_deploy:
        tick += [(t, "transform:translateY(0)"), (t + 0.12, "transform:translateY(1.2px)")]
        t += 0.24
    tick += [(t_deploy, "transform:translateY(0)"), (T, "transform:translateY(0)")]
    css.append(kf("tk", tick))
    css.append(kf("bl", [(0, "transform:scaleY(1)"), (2.8, "transform:scaleY(1)"), (2.85, "transform:scaleY(.12)"), (2.95, "transform:scaleY(1)"),
                         (7.6, "transform:scaleY(1)"), (7.65, "transform:scaleY(.12)"), (7.75, "transform:scaleY(1)"), (T, "transform:scaleY(1)")]))
    # arms reach forward to the keyboard, hidden by the lid below the elbow
    css.append("@keyframes uaL{0%,100%{transform:rotate(14deg)}} @keyframes uaR{0%,100%{transform:rotate(-14deg)}}")
    css.append(kf("gl", [(0, "opacity:.18"), (TYPE_START, "opacity:.18"), (TYPE_START + .1, "opacity:.3"), (t_deploy + .5, "opacity:.42"), (HOLD_END, "opacity:.42"), (T, "opacity:.18")]))
    css.append(kf("st", [(0, "transform:translateY(0);opacity:0"), (1, "transform:translateY(-3px);opacity:.7"), (3, "transform:translateY(-12px);opacity:0"), (T, "transform:translateY(-12px);opacity:0")]))

    lid_top, lid_bot = 150, 220
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="A drawing of Guan Feng typing on his laptop while an editor fills with code: build something people use every day, ship it, polish it again and again. It ends with: live at leeguanfeng.com. Click to open his portfolio.">
<style>
:root{{--ink:#24292f;--soft:#57606a;--desk:#d0d7de;--line:#0e0f12}}
@media (prefers-color-scheme:dark){{:root{{--ink:#e6edf3;--soft:#8b949e;--desk:#3d444d;--line:#6b7280}}}}
text{{font:600 {FS}px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.shirt{{stroke:var(--line);stroke-width:1}}
.a{{animation-duration:{T}s;animation-iteration-count:infinite;animation-timing-function:steps(1,end)}}
.cov{{fill:#0d1117;transform-box:fill-box;transform-origin:100% 0}}
.fb{{transform-box:fill-box;transform-origin:50% 50%}}
.smooth{{animation-timing-function:linear}}
@media (prefers-reduced-motion:reduce){{.a{{animation:none!important}} .cov{{display:none}} .show{{opacity:1!important}}}}
{chr(10).join(css)}
</style>
<defs>
 <clipPath id="fcl"><path d="M-28 -46 C-28 -70 28 -70 28 -46 C28 -33 26 -23 22 -15 L13 -5 Q7 -1 0 -1 Q-7 -1 -13 -5 L-22 -15 C-26 -23 -28 -33 -28 -46 Z"/></clipPath>
 <linearGradient id="iris" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a140a"/><stop offset=".55" stop-color="#7a3d1a"/><stop offset="1" stop-color="#c8783a"/></linearGradient>
 <linearGradient id="lid" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c9ced6"/><stop offset="1" stop-color="#9aa1ab"/></linearGradient>
 <radialGradient id="glow"><stop offset="0" stop-color="#9cc7ff"/><stop offset="1" stop-color="#9cc7ff" stop-opacity="0"/></radialGradient>
</defs>

<!-- mug -->
<g transform="translate(70,186)">
 <g class="a smooth" style="animation-name:st;opacity:0"><path d="M6 -6 q-4 -6 0 -12 q4 -6 0 -12 M14 -6 q-4 -6 0 -12 q4 -6 0 -12" fill="none" stroke="var(--soft)" stroke-width="2" stroke-linecap="round"/></g>
 <path d="M0 0 h22 v20 a6 6 0 0 1 -6 6 h-10 a6 6 0 0 1 -6 -6 z" fill="#5a3fd6" stroke="var(--line)" stroke-width="1"/>
 <path d="M22 5 a6 6 0 0 1 0 12" fill="none" stroke="#5a3fd6" stroke-width="4"/>
</g>

<g transform="translate({X},{WAIST_Y})">
 <g class="a" style="animation-name:tk">{h.torso()}{h.arm("L")}{h.arm("R")}
  <g transform="translate(0,-138)">{h.head()}
   <ellipse class="a smooth" style="animation-name:gl" cx="0" cy="-20" rx="44" ry="34" fill="url(#glow)" opacity=".2"/>
  </g>
 </g>
</g>

<!-- laptop lid, seen from behind, with the Kara sticker -->
<path d="M{X - 92} {lid_bot} L{X - 84} {lid_top} Q{X - 83} {lid_top - 6} {X - 77} {lid_top - 6} H{X + 77} Q{X + 83} {lid_top - 6} {X + 84} {lid_top} L{X + 92} {lid_bot} Z" fill="url(#lid)" stroke="var(--line)" stroke-width="1"/>
<svg x="{X - 12}" y="{lid_top + 16}" width="24" height="24" viewBox="0 0 128 128">{h.logo("kara")}</svg>
<path d="M30 {lid_bot - 6} H{EX - 20}" stroke="var(--desk)" stroke-width="3" stroke-linecap="round"/>

<!-- editor -->
<rect x="{EX}" y="{EY}" width="{EW}" height="{EH}" rx="10" fill="#0d1117" stroke="#30363d"/>
<path d="M{EX} {EY + 26} H{EX + EW}" stroke="#30363d"/>
<g fill="#ff5f57"><circle cx="{EX + 16}" cy="{EY + 13}" r="5"/></g><circle cx="{EX + 32}" cy="{EY + 13}" r="5" fill="#febc2e"/><circle cx="{EX + 48}" cy="{EY + 13}" r="5" fill="#28c840"/>
<text x="{EX + EW / 2}" y="{EY + 17}" fill="#8b949e" text-anchor="middle" style="font-size:11px">next-tool.ts</text>
<g class="a show" style="animation-name:cd">
{chr(10).join(lines)}
 <text class="a show" style="animation-name:dp;opacity:0" x="{EX + 40}" y="{dy}" fill="{C_OK}">{DEPLOY}</text>
</g>
<text x="{EX + EW - 12}" y="{EY + EH - 10}" fill="#8b949e" text-anchor="end" style="font-size:11px">see my portfolio ↗</text>
</svg>'''


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".svg")
    out.write_text(build())
    _, end = line_times()
    assert end + 0.5 < HOLD_END, "code doesn't finish typing before the fade"
    assert all(EX + 40 + sum(len(t) for t, _ in p) * FS * MONO < EX + EW - 10 for _, p in CODE), "a code line overflows the editor"
    print(out, out.stat().st_size, "bytes")
