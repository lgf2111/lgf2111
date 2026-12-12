"""Builds header.svg: a coloured, half-body drawing of Jeff leans in from the left and waves,
walks to the centre, talks (typed speech bubble + his three tools), then walks out to the right. Loops.

Drawn from code in TV-anime cel style (thin even line art, wispy strand hair, tall gradient eyes) to match Jeff's look (copper-brown undercut: short faded sides, longer top falling forward as a fringe that hangs with gravity and swings with spring physics, browline
glasses, round face, big smile, black short-sleeve shirt): flat base + one hard shadow tone, ink outlines,
big eyes with two catchlights, hair clumps with a highlight band. The cards use each app's real icon.
No AI imagery.
CSS-only (GitHub strips scripts from README images). Every pose is a function of time below,
sampled into @keyframes, so the motion is easy to retime here. Techniques from the
svg-animation skill: pathLength=1 draw-on, cover-rect typing (works in Safari too), prefers-reduced-motion still frame.
Run: python3 header.py  (writes header.svg next to this file)
"""
import math
from pathlib import Path

T = 14.5          # loop length, s
DT = 0.05         # keyframe sampling step, s
W, H = 800, 220
WAIST_Y = 232     # the waist sits just below the canvas: half body
STRIDE = 1.0      # one full walk cycle (two steps), s

X_OFF_L, X_PEEK, X_MID, X_OFF_R = -90, -45, 400, 885
LEAN_IN = (0.0, 0.7)        # leans in from the left edge
LEAN_DEG = 36
WAVE = (0.75, 2.15)
HI_BUBBLE = (0.85, 2.1)
WALK_IN = (2.2, 4.8)
WALK_OUT = (12.0, 14.3)
FACE_TURN = [(2.2, 2.5, 0, 1), (4.7, 5.0, 1, 0), (11.75, 12.05, 0, 1)]   # 0 front, 1 three-quarter right
BUBBLE = (5.0, 9.1)
WELCOME = ("Welcome to my GitHub profile!", 9.35, 10.15)   # sign-off line, typed in its own bubble
WELCOME_BUBBLE = (9.15, 12.2)   # stays up ~2 s after typing
LINES = [("Hi! I'm Guan Feng.", 5.15, 5.85), ("I build free tools", 6.15, 6.85), ("for everyday problems.", 6.9, 7.7)]
UNDERLINE = (7.75, 8.1)
GESTURE = (6.8, 9.0)
CARDS = [7.0, 7.3, 7.6]
FADE = (9.0, 9.4)
BLINKS = [1.6, 4.2, 6.0, 8.5, 10.6]
BROWS_UP = [(0.8, 1.7), (5.1, 5.7)]

MONO = 0.6
FS = 16           # bubble font size

INK = "#2e2424"                                                   # line art
SKIN, SKIN_SH, SKIN_DK = "#fde3d0", "#efbca4", "#c98a72"
HAIR, HAIR_SH, HAIR_HI, HAIR_INK = "#bf6431", "#8c4523", "#f0b07a", "#4a2112"
SHIRT, SHIRT_HI = "#2b2d33", "#40434b"


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def seg(t, a, b):
    return clamp((t - a) / (b - a))


def ease(k):
    return k * k * (3 - 2 * k)


def window(t, a, b, ramp=0.3):
    return ease(clamp(min(seg(t, a, a + ramp), 1 - seg(t, b - ramp, b))))


def phase(t):
    return 2 * math.pi * t / STRIDE


def x_at(t):
    if t < WALK_IN[0]:
        return X_OFF_L + (X_PEEK - X_OFF_L) * ease(seg(t, *LEAN_IN))
    if t <= WALK_IN[1]:
        return X_PEEK + (X_MID - X_PEEK) * ease(seg(t, *WALK_IN))
    if t < WALK_OUT[0]:
        return X_MID
    return X_MID + (X_OFF_R - X_MID) * ease(seg(t, *WALK_OUT))


def walk_amt(t):
    """0..1: how much walk motion; ramps with the speed so steps don't start at full stride."""
    for a, b in (WALK_IN, WALK_OUT):
        if a <= t <= b:
            return window(t, a, b, 0.35)
    return 0.0


def bob(t):
    return -4 * abs(math.sin(phase(t))) * walk_amt(t)   # lowest at each footfall


def lean(t):
    """Whole-body rotation about the waist. Positive tips the head right."""
    v = -3 * math.sin(math.pi * seg(t, WALK_IN[0] - 0.25, WALK_IN[0] + 0.15))   # anticipation: rocks back before the first step
    k = seg(t, WALK_IN[1] - 0.1, WALK_IN[1] + 0.5)
    v += 3 * math.sin(math.pi * k) * (1 - k)                                     # settles forward on stopping
    v += -2.5 * math.sin(math.pi * seg(t, WALK_OUT[0] - 0.25, WALK_OUT[0] + 0.15))
    v += LEAN_DEG * ease(seg(t, *LEAN_IN)) * (1 - ease(seg(t, WALK_IN[0], WALK_IN[0] + 0.7)))
    v += 4 * walk_amt(t)                                # lean into the walk
    v += 1.6 * math.sin(phase(t)) * walk_amt(t)          # shoulder roll per step
    return v


def head_tilt(t):
    v = -0.45 * lean(t)                                   # the neck keeps the head nearer upright than the body
    v += 0.9 * (lean(t - 0.12) - lean(t))                 # and lags behind it (overlapping action)
    v += -8 * window(t, *WAVE, 0.3)                       # tilts toward the viewer while waving
    v += 3 * window(t, 5.1, 6.15, 0.2) - 2.5 * window(t, 6.15, BUBBLE[1], 0.2)   # one tilt per line, held (no constant bobbing)
    return v


def breath(t):
    return 0.0   # anime: once he stops, he holds still (no idle breathing)


def hair_physics(hz, zeta, grav):
    """Hair clump as a damped pendulum hung from the head. Gravity pulls it toward hanging straight
    down (grav = share of the head's tilt it resists), and the head's sideways acceleration swings it
    (it lags when he sets off, overshoots and settles when he stops). Integrated for three loops so
    the motion is seamless; returns the clump's angle relative to the head, in degrees."""
    dt, h, w0 = 0.002, 0.02, 2 * math.pi * hz
    tilt = lambda u: lean(u) + head_tilt(u)
    hx = lambda u: x_at(clamp(u, 0, T)) + 170 * math.sin(math.radians(lean(clamp(u, 0, T))))   # head x
    n = int(round(T / dt))
    acc_x = [(hx(i * dt + h) - 2 * hx(i * dt) + hx(i * dt - h)) / h ** 2 for i in range(n)]
    tilts = [tilt(i * dt) for i in range(n)]
    phi = om = 0.0
    out = {}
    for loop in range(3):
        for i in range(n):
            rest = tilts[i] * (1 - grav)
            om += (-w0 * w0 * (phi - rest) - 2 * zeta * w0 * om + 0.6 * acc_x[i]) * dt
            phi += om * dt
            if loop == 2:
                out[i] = clamp(phi - tilts[i], -14, 14)
    return lambda t: out[min(n - 1, int(round(t / dt)))]


def hand_drag(t, side):
    """Hands trail the forearm (follow-through)."""
    tot = lambda u: arm_upper(u, side) + arm_fore(u, side)
    return clamp(0.6 * (tot(t - 0.08) - tot(t)), -25, 25)


def face_turn(t):
    v = 0
    for a, b, f0, f1 in FACE_TURN:
        if t >= a:
            v = f0 + (f1 - f0) * ease(seg(t, a, b))
    return v


def arm_upper(t, side):
    # rotate(+) swings a hanging arm toward -x. Facing right while walking, forward is -angle.
    rest = 3 if side == "L" else -3
    s = math.sin(phase(t)) * walk_amt(t)
    v = rest + (18 * s if side == "L" else -18 * s)
    if side == "R":
        v += (-150 - v) * window(t, *WAVE, 0.3)
    else:
        v += (62 - v) * window(t, *GESTURE, 0.35)
    return v


def arm_fore(t, side):
    s = math.sin(phase(t)) * walk_amt(t)
    fwd = max(0.0, -s) if side == "L" else max(0.0, s)
    v = -4 - 16 * fwd
    if side == "R":
        k = t - WAVE[0]
        wave = -25 + 28 * math.sin(2 * math.pi * k / 0.5) if k < 1.0 else -25   # two flicks, then hold the pose
        v += (wave - v) * window(t, *WAVE, 0.3)
    else:
        v += (22 - v) * window(t, *GESTURE, 0.35)
    return v


def talking(t):
    return any(a - 0.05 <= t <= b + 0.05 for _, a, b in LINES + [WELCOME])


def mouth_open(t):
    return 0.3 + 0.7 * abs(math.sin(t * 21.0) * math.cos(t * 6.3)) if talking(t) else 0


def blink(t):
    return 0.12 if any(b <= t < b + 0.1 for b in BLINKS) else 1


def brows(t):
    return -2 * max(window(t, a, b, 0.2) for a, b in BROWS_UP)


def pct(t):
    return f"{t / T * 100:.2f}%".replace(".00%", "%")


def keyframes(name, fn):
    """Sample fn over the loop; drop runs of identical values (keep each run's ends)."""
    ts = [round(i * DT, 3) for i in range(int(round(T / DT)) + 1)]
    vals = [fn(t) for t in ts]
    keep = [i for i in range(len(ts)) if i in (0, len(ts) - 1) or not (vals[i] == vals[i - 1] == vals[i + 1])]
    return "@keyframes %s{%s}" % (name, "".join(f"{pct(ts[i])}{{{vals[i]}}}" for i in keep))


def rot(fn):
    return lambda t: f"transform:rotate({fn(t):.1f}deg)"


def pop(at, out=FADE):
    def f(t):
        k = seg(t, at, at + 0.35)
        s = 0 if k == 0 else 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2   # back-out overshoot
        s *= 1 - ease(seg(t, *out))
        return f"transform:scale({max(0.0, s):.3f})"
    return f


def typing(a, b, n):
    """scaleX of a cover rect anchored at its right end, in n hard steps, so whole characters appear."""
    return lambda t: f"transform:scaleX({1 - math.floor(seg(t, a, b) * n) / n:.3f})"


def draw(a, b):
    return lambda t: f"stroke-dashoffset:{1 - ease(seg(t, a, b)):.3f}"


# ---------------------------------------------------------------- drawing (anime cel style)
# Cel shading: one flat base tone and one hard-edged shadow tone per material, light from the
# top left, dark-brown ink outlines (thicker on silhouettes, thinner inside).

# Hair as many thin strands (tip x, tip y, half-width at the crown), left to right. Long thin ones fall
# across the glasses and temples, as in TV-anime character sheets (thin even line art, wispy fringe).
STRANDS = [(-25, -52, 5), (-17, -45, 6.5), (-8, -49, 7), (1, -43, 7), (10, -48, 7), (18, -44, 6), (25, -53, 4.5)]


def strand(tx, ty, w):
    """A thin strand from the crown that arcs over the head and falls straight down (gravity) to a
    soft rounded tip; the right half takes the hard shadow."""
    cx, cy, w = tx * 0.4, -86, w * 1.7          # wide enough that neighbours overlap into one fringe
    r = max(1.0, w * 0.14)                      # tip: soft point, not a spike
    ox = (tx - cx) * 0.85                       # arc out over the dome first
    left = f"C{cx - w + ox:.1f} {cy + 4} {tx - r * 1.8:.1f} {ty - 14} {tx - r:.1f} {ty - r:.1f}"
    tip = f"Q{tx} {ty + r * 0.8:.1f} {tx + r:.1f} {ty - r:.1f}"
    right_up = f"C{tx + r * 1.8:.1f} {ty - 14} {cx + w + ox:.1f} {cy + 4} {cx + w} {cy}"
    return (f'<path d="M{cx - w} {cy} {left} {tip} {right_up} Z" fill="{HAIR}" stroke="{HAIR_INK}" stroke-width=".8" stroke-linejoin="round"/>'
            f'<path d="M{cx + w * .2:.1f} {cy + 3} C{cx + w * .3 + ox:.1f} {cy + 8} {tx + .2:.1f} {ty - 16} {tx + .2:.1f} {ty - r:.1f} {tip.replace(f"Q{tx} ", f"Q{tx + .6:.1f} ")} {right_up} Z" fill="{HAIR_SH}"/>')


# Undercut: the sides are clipped short, so only the top falls forward as two fringe clumps, each its own
# pendulum: (name, tip-x range, pivot, natural frequency Hz, damping ratio, gravity share).
CLUMPS = [("hfL", -99, 0, (-6, -72), 1.8, 0.4, 0.35), ("hfR", 0, 99, (6, -72), 1.7, 0.4, 0.35)]


def hair_clumps():
    out = []
    for name, lo, hi, (px, py), *_ in CLUMPS:
        body = "".join(strand(*c) for c in STRANDS if lo <= c[0] < hi)
        out.append(f'<g class="a" style="animation-name:{name};transform-origin:{px}px {py}px">{body}</g>')
    return "".join(out)


def head():
    """Jeff's head about the neck pivot, TV-anime style. Face features shift with the 3/4 turn."""
    face = "M-28 -46 C-28 -70 28 -70 28 -46 C28 -33 26 -23 22 -15 L13 -5 Q7 -1 0 -1 Q-7 -1 -13 -5 L-22 -15 C-26 -23 -28 -33 -28 -46 Z"
    fringe = "M" + " L".join(f"{x} {y}" for x, y, _ in STRANDS)
    almond = "M-7 1.2 C-6 -4.4 3.4 -5.6 7.2 -2.2 C5 2 -3 3 -7 1.2 Z"

    def eye(x, d):
        f = -1 if d == "L" else 1   # outer corner direction
        return f'''<g transform="translate({x},-31.5) scale({f},1)">
      <path d="{almond}" fill="#fffdfb"/>
      <clipPath id="ec{d}"><path d="{almond}"/></clipPath>
      <g clip-path="url(#ec{d})">
       <ellipse cx="-0.4" cy="-0.6" rx="3.9" ry="4.6" fill="url(#iris)" stroke="{INK}" stroke-width=".5"/>
       <ellipse cx="-0.4" cy="-0.9" rx="1.8" ry="2.3" fill="#1c0e08"/>
       <path d="M-3.6 1.6 Q-0.4 4.4 2.8 1.6 Q-0.4 3 -3.6 1.6 Z" fill="#e0a060" opacity=".8"/>
       <path d="M-8 -7 H8 V-2.6 Q0 -4.4 -8 -1.2 Z" fill="#5a3b46" opacity=".4"/>
      </g>
      <circle cx="{-1.9 * f}" cy="-2.3" r="1.15" fill="#fff"/><circle cx="{1.3 * f}" cy="1" r=".5" fill="#fff"/>
      <path d="M-7.4 1.6 C-6.2 -4.8 3.2 -6.2 7.6 -2.6 L8.2 -1.8 L6.9 -1.6 C3.2 -4.4 -5 -3.9 -6.6 1.8 Z" fill="{INK}"/>
     </g>'''

    return f'''
  <g class="a" style="animation-name:er">
   <path d="M-31.5 -36 C-35 -66 -20 -84 0 -84 C20 -84 35 -66 31.5 -36 L29 -28 L-29 -28 Z" fill="#8a6a56" stroke="{HAIR_INK}" stroke-width=".9"/>
   <path d="M-31 -40 C-31 -46 -31 -52 -30 -57 M31 -40 C31 -46 31 -52 30 -57" fill="none" stroke="#6c4e3d" stroke-width="2.2" stroke-linecap="round" opacity=".6"/>
   <ellipse cx="-27" cy="-33" rx="4.6" ry="7.5" fill="{SKIN}" stroke="{INK}" stroke-width=".9"/><ellipse cx="27" cy="-33" rx="4.6" ry="7.5" fill="{SKIN_SH}" stroke="{INK}" stroke-width=".9"/>
   <path d="M-28 -36.5 q-1.8 3.5 0 7 M28 -36.5 q1.8 3.5 0 7" fill="none" stroke="{SKIN_DK}" stroke-width=".8" stroke-linecap="round"/>
  </g>
  <path d="{face}" fill="{SKIN}"/>
  <g clip-path="url(#fcl)">
   <path d="M20 -70 C28 -52 27 -30 18 -14 Q10 -4 0 -2 L40 -2 L40 -70 Z" fill="{SKIN_SH}"/>
   <path d="{fringe} L40 -80 L-40 -80 Z" transform="translate(1.5,4)" fill="{SKIN_SH}"/>
  </g>
  <path d="{face}" fill="none" stroke="{INK}" stroke-width="1.1"/>
  <g class="a" style="animation-name:fc">
   <g class="a" style="animation-name:br" fill="{HAIR_INK}"><path d="M-19 -41.6 L-11 -44.2 L-4.6 -43.6 L-5 -41.8 L-11 -42.4 L-19 -40 Z"/><path d="M4.6 -43.6 L11 -44.2 L19 -41.6 L19 -40 L11 -42.4 L5 -41.8 Z"/></g>
   <g class="a fb" style="animation-name:bl">{eye(-11.5, "L")}{eye(11.5, "R")}</g>
   <path d="M0.8 -26 L2.6 -20.6 L0.4 -20" fill="none" stroke="{SKIN_DK}" stroke-width=".9" stroke-linecap="round" stroke-linejoin="round"/>
   <g class="a" style="animation-name:sm">
    <path d="M-7 -11.6 Q0 -12.2 7 -11.6 Q4.4 -8 0 -8 Q-4.4 -8 -7 -11.6 Z" fill="#8a3530" stroke="{INK}" stroke-width=".8" stroke-linejoin="round"/>
    <path d="M-6.2 -11.6 Q0 -12 6.2 -11.6 L5.6 -10.6 Q0 -10.3 -5.6 -10.6 Z" fill="#fff"/>
    <path d="M-2.6 -8.3 Q0 -9.8 2.6 -8.3 Q0 -7.6 -2.6 -8.3 Z" fill="#e3787a"/>
   </g>
   <g class="a fb" style="animation-name:mo;transform:scaleY(0)">
    <path d="M-4.6 -12 Q0 -12.6 4.6 -12 Q4.4 -5.4 0 -5.4 Q-4.4 -5.4 -4.6 -12 Z" fill="#8a3530" stroke="{INK}" stroke-width=".8"/>
    <path d="M-4 -11.8 Q0 -12.3 4 -11.8 L3.7 -10.8 Q0 -10.5 -3.7 -10.8 Z" fill="#fff"/>
    <path d="M-2.6 -6.4 Q0 -8.6 2.6 -6.4 Q0 -5.6 -2.6 -6.4 Z" fill="#e3787a"/>
   </g>
   <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path d="M-23 -25.5 Q-23 -22.5 -19 -22.5 L-6 -22.5 Q-2 -22.5 -2 -25.5 M2 -25.5 Q2 -22.5 6 -22.5 L19 -22.5 Q23 -22.5 23 -25.5" stroke="#8d939b" stroke-width=".8"/>
    <path d="M-23 -39 V-25.5 M-2 -39 V-25.5 M2 -39 V-25.5 M23 -39 V-25.5" stroke="#8d939b" stroke-width=".7"/>
    <path d="M-28.5 -37.6 L-23 -39.6 L-2 -39.6 M2 -39.6 L23 -39.6 L28.5 -37.6" stroke="{INK}" stroke-width="2.4"/>
    <path d="M-2 -37.4 Q0 -39.4 2 -37.4" stroke="#b9975c" stroke-width="1"/>
    <path d="M-18 -37 L-22 -30 M-14.5 -37 L-19 -28.5 M8 -37 L4 -30 M11.5 -37 L7 -28.5" stroke="#fff" stroke-width="1.2" opacity=".6"/>
   </g>
  </g>
  <g>
   <path d="M-33 -58 C-38 -80 -20 -94 0 -94 C20 -94 38 -80 33 -58 L29 -62 C25 -70 14 -74 0 -74 C-14 -74 -25 -70 -29 -62 Z" fill="{HAIR}" stroke="{HAIR_INK}" stroke-width="1.1"/>
   <path d="M14 -90 C28 -84 36 -72 33 -58 L29 -62 C27 -72 22 -80 10 -84 Z" fill="{HAIR_SH}"/>
   {hair_clumps()}
   <path d="M-31 -66 C-32 -84 -16 -93 0 -93 C16 -93 32 -84 31 -66 C20 -73 -20 -73 -31 -66 Z" fill="{HAIR}"/>
   <path d="M12 -91 C26 -86 32 -78 31 -66 C26 -70 20 -71.5 14 -72 Z" fill="{HAIR_SH}"/>
   <g stroke="{HAIR_HI}" stroke-width="1.3" stroke-linecap="round" fill="none"><path d="M-24 -80 l3 -3 M-17 -84 l2.6 -3.4 M-10 -86.5 l2 -3.4 M-3 -88 l1.6 -3.4 M4 -88 l1.2 -3.4 M11 -86.5 l.8 -3.2"/></g>
   <path d="M-6 -53 q-3 5 -1 10" fill="none" stroke="{HAIR_INK}" stroke-width=".7" stroke-linecap="round"/>
  </g>'''


def logo(kind):
    """The real app icons, copied from each repo, drawn in their 128-unit box."""
    if kind == "kara":   # kara/docs/brand/kara-tile.svg
        return '<rect width="128" height="128" rx="28" fill="#5a3fd6"/><g fill="#fff" transform="translate(64 64) scale(.74) translate(-64 -64)"><rect x="9" y="40" width="18" height="48" rx="9"/><rect x="35" y="18" width="18" height="92" rx="9"/><circle cx="64" cy="64" r="9"/><rect x="75" y="28" width="18" height="72" rx="9"/><rect x="101" y="46" width="18" height="36" rx="9"/></g>'
    if kind == "nlb":    # nlb-seatbookingplus/app/public/icon.svg
        return '<rect width="128" height="128" rx="28" fill="#0047BB"/><g fill="#fff"><rect x="30" y="50" width="14" height="60" rx="6"/><rect x="30" y="80" width="62" height="13" rx="6"/><rect x="80" y="84" width="12" height="26" rx="5"/></g><path d="M75 74C75 74 53 51 53 38a22 22 0 0 1 44 0c0 13-22 36-22 36z" fill="#F26B2E"/><circle cx="75" cy="38" r="8" fill="#fff"/>'
    if kind == "snapbite":   # traced from snapbite/apps/miniapp/public/icon.png (no SVG in the repo), on the shared rounded tile
        return '<rect width="128" height="128" rx="28" fill="#014cc5"/><circle cx="64" cy="61" r="31.75" fill="none" stroke="#fff" stroke-width="8.5"/><path d="M84 89 L91.2 84.5 L93.3 96.8 Q93.6 99 91.5 98.3 L79.5 93.5 Z" fill="#fff"/><path fill="#fff" d="M50 64 L50.6 45 A2 2 0 0 1 54.6 45 V59.6 A1.6 1.6 0 0 0 57.8 59.6 V45 A2 2 0 0 1 61.8 45 V59.6 A1.6 1.6 0 0 0 65 59.6 V45 A2 2 0 0 1 69 45 V59.6 A1.6 1.6 0 0 0 72.2 59.6 V45 A2 2 0 0 1 76.2 45 L77.6 64 C77.6 69 76 71 73 72.5 C70 74 68 74.5 67.8 76 L68.7 89 H59.3 L60.2 76 C60 74.5 58 74 55 72.5 C52 71 50 69 50 64 Z"/>'
    # lintel: sit-lintel/icon.svg
    return '<rect width="128" height="128" rx="26" fill="#da1a21"/><rect x="30" y="30" width="68" height="13" rx="5" fill="#0b0c0e"/><path d="M46 48 h14 v44 h26 v14 H46 Z" fill="#fff"/>'


def hand(s):
    """Back of a hand hanging down (+y): palm, four fingers (index next to the thumb), thumb on side s."""
    xs = [-4.8 * s, -1.6 * s, 1.6 * s, 4.8 * s]       # pinky .. index
    lens = [10, 13.5, 14.5, 13]
    fingers = "".join(f'M{x:.1f} 12 Q{x * 1.1:.2f} {12 + n * .6:.1f} {x * .92:.2f} {12 + n}' for x, n in zip(xs, lens))   # slight curl
    thumb = f"M{6 * s} 1 Q{10.6 * s} 5 {9.6 * s} 12"
    return f'''<path d="{fingers}" stroke="{INK}" stroke-width="4.6" stroke-linecap="round" fill="none"/>
     <path d="{thumb}" stroke="{INK}" stroke-width="5.6" stroke-linecap="round" fill="none"/>
     <path d="M-7 -1 C-8 6 -7.6 11 -6.6 14 L6.6 14 C7.6 11 8 6 7 -1 Z" fill="{SKIN}" stroke="{INK}" stroke-width=".9"/>
     <path d="{thumb}" stroke="{SKIN}" stroke-width="3.8" stroke-linecap="round" fill="none"/>
     <path d="{fingers}" stroke="{SKIN}" stroke-width="3.2" stroke-linecap="round" fill="none"/>'''


def hand_open(s):
    """Open hand for the wave: palm to the viewer, fingers spread, thumb out on side s."""
    out_ink, out_skin = [], []
    for x, n, a in zip([-4.8 * s, -1.6 * s, 1.6 * s, 4.8 * s], [11, 14.5, 15.5, 14], [-20, -7, 6, 19]):
        a = math.radians(a * s)
        d = f'M{x:.1f} 11 L{x + n * math.sin(a):.1f} {11 + n * math.cos(a):.1f}'
        out_ink.append(d)
    fingers = " ".join(out_ink)
    thumb = f"M{6 * s} 2 L{13.5 * s} 9"
    return f'''<path d="{fingers}" stroke="{INK}" stroke-width="4.8" stroke-linecap="round" fill="none"/>
     <path d="{thumb}" stroke="{INK}" stroke-width="5.6" stroke-linecap="round" fill="none"/>
     <path d="M-7 -1 C-8 6 -7.6 11 -6.6 14 L6.6 14 C7.6 11 8 6 7 -1 Z" fill="{SKIN}" stroke="{INK}" stroke-width=".9"/>
     <path d="{thumb}" stroke="{SKIN}" stroke-width="3.8" stroke-linecap="round" fill="none"/>
     <path d="{fingers}" stroke="{SKIN}" stroke-width="3.2" stroke-linecap="round" fill="none"/>
     <path d="M-3 9 Q0 11 3 8" fill="none" stroke="{SKIN_SH}" stroke-width=".8" stroke-linecap="round"/>'''


def arm(side):
    """Shoulder pivot, short sleeve, upper arm; elbow pivot, forearm; wrist pivot, hand. Drawn
    in front of the torso; the sleeve top is a circle about the
    shoulder pivot, so the shoulder stays curved at any arm angle."""
    x = -48 if side == "L" else 48
    s = 1 if side == "L" else -1     # thumb points toward the body
    return f'''<g transform="translate({x},-102)"><g class="a ua-{side}" style="animation-name:ua{side}">
  <path d="M-10.5 10 C-12.8 28 -12 48 -9.2 64 L9.2 64 C12 48 12.8 28 10.5 10 Z" fill="{SKIN}" stroke="{INK}" stroke-width=".9"/>
  <path d="M{3 * -s} 30 L{12.2 * -s} 30 C{12 * -s} 46 {10.4 * -s} 56 {9.2 * -s} 64 L{3 * -s} 64 Z" fill="{SKIN_SH}" opacity=".45"/>
  <path d="M{-7 * s} 40 Q{-9.5 * s} 50 {-7.5 * s} 60" fill="none" stroke="{SKIN_SH}" stroke-width=".8" stroke-linecap="round"/>
  <g transform="translate(0,64)"><g class="a fa-{side}" style="animation-name:fa{side}">
   <circle r="9.2" fill="{SKIN}"/>
   <path d="M-9.2 0 C-11.4 12 -9 34 -6.6 54 L6.6 54 C9 34 11.4 12 9.2 0" fill="{SKIN}" stroke="{INK}" stroke-width=".9"/>
   <path d="M{2 * -s} 6 L{10.6 * -s} 8 C{10 * -s} 26 {7.8 * -s} 42 {6.6 * -s} 54 L{2 * -s} 54 Z" fill="{SKIN_SH}" opacity=".45"/>
   <path d="M{5 * s} 6 Q{8.5 * s} 16 {4 * s} 30" fill="none" stroke="{SKIN_SH}" stroke-width=".8" stroke-linecap="round"/>
   <g transform="translate(0,53)"><g class="a" style="animation-name:hn{side}"><g transform="scale(1.15)">{hand(s) if side == "L" else f'<g class="a" style="animation-name:hc">{hand(s)}</g><g class="a" style="animation-name:ho;opacity:0">{hand_open(s)}</g>'}</g></g></g>
  </g></g>
  <path class="shirt" d="M-17 0 A17 17 0 0 1 17 0 C18 12 17 24 15 34 Q0 38 -15 34 C-17 24 -18 12 -17 0 Z" fill="{SHIRT}"/>
  <path d="M{-13 * s} -6 C{-15.5 * s} 6 {-15 * s} 12 {-15 * s} 18 C{-15 * s} 18 {-14 * s} 26 {-13 * s} 33 L{-5 * s} 36" fill="none" stroke="{SHIRT_HI}" stroke-width="3" stroke-linecap="round"/>
  <path d="M-15 30 Q0 34 15 30" fill="none" stroke="var(--line)" stroke-width="1"/>
 </g></g>'''


def torso():
    """Shirt with sloped shoulders (trapezius), collar, placket and cel shading; neck with chin shadow."""
    return f'''<path d="M-10.5 -146 C-10.5 -136 -11.5 -127 -16 -120 L16 -120 C11.5 -127 10.5 -136 10.5 -146 Z" fill="{SKIN}"/><path d="M-10.5 -146 C-10.5 -136 -11.5 -127 -16 -120 M10.5 -146 C10.5 -136 11.5 -127 16 -120" fill="none" stroke="{INK}" stroke-width=".9"/>
 <path d="M-11 -142 Q0 -133 11 -142 V-131 Q0 -125 -11 -131 Z" fill="{SKIN_SH}"/><path d="M0.6 -130 q1.4 -2 0 -3.6" fill="none" stroke="{SKIN_DK}" stroke-width=".8" stroke-linecap="round"/>
 <path class="shirt" d="M-13 -128 C-26 -124 -40 -121 -47 -116 C-51 -110 -50 -96 -48 -84 L-36 10 L36 10 L48 -84 C50 -96 51 -110 47 -116 C40 -121 26 -124 13 -128 Z" fill="{SHIRT}"/>
 <path d="M-50 -110 C-56 -104 -56 -96 -52 -90 M-41 -80 L-31 8" fill="none" stroke="{SHIRT_HI}" stroke-width="3.5" stroke-linecap="round"/>
 <path d="M28 -60 Q32 -40 29 -10 M18 -30 Q22 -10 21 8" fill="none" stroke="var(--line)" stroke-width="1.2" stroke-linecap="round"/>
 <path d="M-12 -129 L0 -105 L12 -129 Z" fill="{SKIN_SH}" stroke="{INK}" stroke-width="1"/>
 <path class="shirt" d="M-17 -133 L-2 -104 L-31 -110 L-26 -128 Z M17 -133 L2 -104 L31 -110 L26 -128 Z" fill="{SHIRT_HI}" style="stroke-width:1.2"/>
 <path d="M0 -107 V10" stroke="var(--line)" stroke-width="1.4"/>
 <g fill="{SHIRT_HI}"><circle cx="3" cy="-90" r="1.6"/><circle cx="3" cy="-64" r="1.6"/><circle cx="3" cy="-38" r="1.6"/><circle cx="3" cy="-12" r="1.6"/></g>
 <path d="M-37 -72 L-16 -72 L-17 -56 L-35 -56 Z" fill="none" stroke="var(--line)" stroke-width="1.2"/>'''


def build():
    anims = {
        "mv": lambda t: f"transform:translate({x_at(t):.1f}px,{WAIST_Y + bob(t) + breath(t):.2f}px)",
        "ln": rot(lean), "hd": rot(head_tilt),
        **{c[0]: rot(hair_physics(*c[4:])) for c in CLUMPS},
        "hnL": rot(lambda t: hand_drag(t, "L")), "hnR": rot(lambda t: hand_drag(t, "R")),
        "fc": lambda t: f"transform:translateX({7 * face_turn(t):.2f}px)",
        "er": lambda t: f"transform:translateX({-4 * face_turn(t):.2f}px)",
        "uaL": rot(lambda t: arm_upper(t, "L")), "uaR": rot(lambda t: arm_upper(t, "R")),
        "faL": rot(lambda t: arm_fore(t, "L")), "faR": rot(lambda t: arm_fore(t, "R")),
        "mo": lambda t: f"transform:scaleY({mouth_open(t):.2f})",
        "sm": lambda t: f"opacity:{0 if talking(t) else 1}",
        "bl": lambda t: f"transform:scaleY({blink(t)})",
        "ho": lambda t: f"opacity:{window(t, WAVE[0] + 0.15, WAVE[1] - 0.05, 0.1):.2f}",
        "hc": lambda t: f"opacity:{1 - window(t, WAVE[0] + 0.15, WAVE[1] - 0.05, 0.1):.2f}",
        "br": lambda t: f"transform:translateY({brows(t):.2f}px)",
        "hi": pop(HI_BUBBLE[0], (HI_BUBBLE[1] - 0.2, HI_BUBBLE[1])),
        "bub": lambda t: f"opacity:{window(t, *BUBBLE, 0.25):.2f}",
        "wb": lambda t: f"opacity:{window(t, *WELCOME_BUBBLE, 0.2):.2f}",
        "tyw": typing(WELCOME[1], WELCOME[2], len(WELCOME[0])),
        "und": draw(*UNDERLINE),
        **{f"ty{i}": typing(a, b, len(s)) for i, (s, a, b) in enumerate(LINES)},
        **{f"c{i}": pop(at) for i, at in enumerate(CARDS)},
    }
    css_kf = "\n".join(keyframes(k, f) for k, f in anims.items())

    # Speech bubble: three typed lines.
    bx, by, bw, bh = 458, 14, 252, 100
    lines_svg = []
    for i, (s, _, _) in enumerate(LINES):
        y = 34 + i * 26
        tw = len(s) * FS * MONO
        lines_svg.append(f'<text x="18" y="{y}" textLength="{tw:.1f}" lengthAdjust="spacingAndGlyphs">{s}</text><rect class="a cov" style="animation-name:ty{i}" x="17" y="{y - 19}" width="{tw + 3:.1f}" height="26"/>')
    ww = len(WELCOME[0]) * FS * MONO
    wbw = ww + 36
    l2 = LINES[1][0]
    u0 = 18 + l2.index("free") * FS * MONO
    u1 = 18 + (l2.index("tools") + 5) * FS * MONO

    card = lambda i, x, kind, label: f'''<g transform="translate({x},78)"><g class="a pop" style="animation-name:c{i}"><svg x="-23" y="-23" width="46" height="46" viewBox="0 0 128 128">{logo(kind)}</svg><text class="lbl" x="0" y="44" text-anchor="middle">{label}</text></g></g>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="A drawing of Guan Feng leans in and waves, walks to the centre and says: Hi! I'm Guan Feng. I build free tools for everyday problems. He shows Kara, NLB Seat Booking+ and SnapBite, says Welcome to my GitHub profile!, then walks out.">
<style>
:root{{--ink:#24292f;--soft:#57606a;--card:#ffffff;--edge:#d0d7de;--accent:#5a3fd6;--line:#0e0f12}}
@media (prefers-color-scheme:dark){{:root{{--ink:#e6edf3;--soft:#8b949e;--card:#161b22;--edge:#3d444d;--accent:#a08cff;--line:#6b7280}}}}
line{{stroke-linecap:round}}
text{{fill:var(--ink);font:600 {FS}px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.lbl{{font:600 12px -apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:var(--soft)}}
.bub{{fill:var(--card);stroke:var(--edge);stroke-width:2}}
.shirt{{stroke:var(--line);stroke-width:1}}
.a{{animation-duration:{T}s;animation-iteration-count:infinite;animation-timing-function:linear}}
.pop{{transform-box:fill-box;transform-origin:50% 50%;transform:scale(0)}}
.cov{{fill:var(--card);transform-box:fill-box;transform-origin:100% 0}}
.fb{{transform-box:fill-box;transform-origin:50% 50%}}
.dr{{stroke-dasharray:1 1;stroke-dashoffset:1}}
@media (prefers-reduced-motion:reduce){{
 .a{{animation:none!important}} .pop{{transform:none}} .cov{{display:none}} .dr{{stroke-dashoffset:0}}
 .mv{{transform:translate({X_MID}px,{WAIST_Y}px)}} .show{{opacity:1!important}} .hide{{display:none}}
 .ua-L{{transform:rotate(62deg)}} .fa-L{{transform:rotate(22deg)}} .ua-R{{transform:rotate(-3deg)}}
}}
{css_kf}
</style>
<defs>
 <clipPath id="fcl"><path d="M-28 -46 C-28 -70 28 -70 28 -46 C28 -33 26 -23 22 -15 L13 -5 Q7 -1 0 -1 Q-7 -1 -13 -5 L-22 -15 C-26 -23 -28 -33 -28 -46 Z"/></clipPath>
 <linearGradient id="iris" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a140a"/><stop offset=".55" stop-color="#7a3d1a"/><stop offset="1" stop-color="#c8783a"/></linearGradient>
</defs>

<g transform="translate(100,36)"><g class="a pop hide" style="animation-name:hi">
 <path class="bub" d="M10 0h40a10 10 0 0 1 10 10v14a10 10 0 0 1-10 10h-40a10 10 0 0 1-10-10v-2l-12 -5l12 -5v-2a10 10 0 0 1 10-10z"/>
 <text x="14" y="23">Hi!</text>
</g></g>

<g class="a show" style="animation-name:bub;opacity:0" transform="translate({bx},{by})">
 <path class="bub" d="M14 0h{bw - 28}a14 14 0 0 1 14 14v{bh - 28}a14 14 0 0 1-14 14h-{bw - 28}a14 14 0 0 1-14-14v-24l-26 -8l26 -8v{-(bh - 28) + 40}a14 14 0 0 1 14-14z"/>
 {"".join(lines_svg)}
 <path class="a dr" pathLength="1" d="M{u0:.0f} 66 Q {(u0 + u1) / 2:.0f} 72 {u1:.0f} 64" style="animation-name:und;fill:none;stroke:var(--accent);stroke-width:3;stroke-linecap:round"/>
</g>

<g class="a hide" style="animation-name:wb;opacity:0" transform="translate({bx},{by + 28})">
 <path class="bub" d="M14 0h{wbw - 28:.0f}a14 14 0 0 1 14 14v16a14 14 0 0 1-14 14h-{wbw - 28:.0f}a14 14 0 0 1-14-14v-2l-22 -6l22 -6v-2a14 14 0 0 1 14-14z"/>
 <text x="18" y="28" textLength="{ww:.1f}" lengthAdjust="spacingAndGlyphs">{WELCOME[0]}</text><rect class="a cov" style="animation-name:tyw" x="17" y="9" width="{ww + 3:.1f}" height="26"/>
</g>

{card(0, 60, "kara", "Kara")}
{card(1, 165, "nlb", "NLB Seat Booking+")}
{card(2, 270, "snapbite", "SnapBite")}

<g class="a mv" style="animation-name:mv"><g class="a" style="animation-name:ln">
 {torso()}{arm("L")}{arm("R")}
 <g transform="translate(0,-138)"><g class="a" style="animation-name:hd">{head()}
 </g></g>
</g></g>
</svg>'''


if __name__ == "__main__":
    out = Path(__file__).parent.parent / "assets" / (Path(__file__).stem + ".svg")   # generators in scripts/, outputs in assets/
    out.write_text(build())
    # self-check: the body (plus arm reach) is off canvas at the loop seam, so the loop is seamless
    assert x_at(0) + 60 < 0 and x_at(T) - 75 > W, "loop seam visible"
    print(out, out.stat().st_size, "bytes")
