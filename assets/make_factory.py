# Generates assets/factory.svg, the animated header of the profile README.
#   python3 assets/make_factory.py                 -> assets/factory.svg
#   python3 assets/make_factory.py 12.5 out.svg    -> the scene frozen at second 12.5 (for checking a frame)
#
# One loop tells one story: context -> coordinator -> threads and their agents -> review -> evals -> gate -> memory.
# The tree is the one HAL 9001 shows: a coordinator launches threads, and each thread starts its own agents.
# Only opacity, translate and stroke-dashoffset are animated, in CSS, so it plays inside <img> on GitHub.
# With "prefers-reduced-motion" nothing moves and the scene shows its finished state.
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 920, 488
T = 33.4          # seconds, one loop
RESET = 32.3      # everything built so far fades out here

SANS = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'Geist Mono', ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

PANEL, CARD = "#0f1011", "#161718"
LINE, LINE2 = "#23252a", "#34363b"
INK, TEXT, MUTED, FAINT = "#f7f8f8", "#d0d6e0", "#8a8f98", "#62666d"
LIME, GREEN, RED = "#e4f222", "#27a644", "#eb5757"

# the steps: (label, start, end, title, sentence)
STEPS = [
    ("context", 0.3, 5.0, "Context",
     "A brief that stands alone. Memory adds one note, only on a strong match."),
    ("coordinator", 5.0, 8.4, "Coordinator",
     "The coordinator plans, writes a brief for each thread and launches them. It builds nothing itself."),
    ("agents", 8.4, 13.0, "Agents",
     "Threads run in parallel, each in its own git worktree, and each starts its own agents."),
    ("review", 13.0, 16.4, "Review",
     "A fresh agent gets the task and the diff, never the conversation, and re-checks the change."),
    ("evals", 16.4, 20.4, "Evals",
     "Fixed questions about problems planted in the data. Live run: 7 of 7 found."),
    ("gate", 20.4, 27.2, "Gate",
     "Deleted tests, loosened checks and secrets are blocked. Only a person can say yes."),
    ("memory", 27.2, 31.6, "Memory",
     "Threads report, the coordinator sums up, and the lesson is saved with its evidence."),
]

# geometry
A = dict(x=32, y=150, w=180, h=132)     # brief
M = dict(x=32, y=300, w=180, h=76)      # memory
O = dict(x=226, y=170, w=100, h=92)     # coordinator
THREADS = [dict(x=360, y=117 + i * 70, w=108, h=58) for i in range(3)]
PILL_X, PILL_W, PILL_H = 490, 80, 16    # the agents each thread starts
E = dict(x=598, y=174, w=108, h=84)     # eval
G = dict(x=724, y=150, w=126, h=132)    # gate
MAINX, HEADY = 872, 216
RAIL_Y = 338
CY = 216

css = []
_n = [0]


def pct(t):
    return f"{max(0.0, min(100.0, t / T * 100)):.3f}%"


def anim(frames):
    """frames: [(seconds, 'prop:value;...', easing or None)]. Returns a class name."""
    frames = sorted(frames, key=lambda f: f[0])
    clean, last = [], -1.0
    for f in frames:
        t = f[0]
        if t <= last:
            t = last + 0.02
        clean.append((t, f[1], f[2] if len(f) > 2 else None))
        last = t
    name = f"k{_n[0]}"
    _n[0] += 1
    body = "".join(
        f"{pct(t)}{{{decl}{';animation-timing-function:' + e if e else ''}}}" for t, decl, e in clean)
    css.append(f"@keyframes {name}{{{body}}}.{name}{{animation:{name} {T}s linear infinite}}")
    return name


EASE = "cubic-bezier(.3,0,.2,1)"
OUT = "cubic-bezier(.2,.8,.2,1)"


def appear(t, fade=0.35, until=RESET, peak=1):
    """Hidden, shows at t and stays until the loop resets. Finished state: visible."""
    return anim([(0, "opacity:0"), (t, "opacity:0"), (t + fade, f"opacity:{peak}"),
                 (until, f"opacity:{peak}"), (until + 0.5, "opacity:0"), (T, "opacity:0")])


def rise(t, fade=0.45):
    """Like appear, and it settles 5px upward."""
    return anim([(0, "opacity:0;transform:translateY(5px)"), (t, "opacity:0;transform:translateY(5px)", OUT),
                 (t + fade, "opacity:1;transform:translateY(0px)"), (RESET, "opacity:1;transform:translateY(0px)"),
                 (RESET + 0.5, "opacity:0;transform:translateY(0px)"), (T, "opacity:0;transform:translateY(5px)")])


def window(t0, t1, fi=0.25, fo=0.3, peak=1):
    """Visible only between t0 and t1. Finished state: hidden."""
    fr = [(0, "opacity:0")]
    if t0 > 0.05:
        fr.append((t0, "opacity:0"))
    fr += [(t0 + fi, f"opacity:{peak}"), (t1, f"opacity:{peak}"), (t1 + fo, "opacity:0"), (T, "opacity:0")]
    return anim(fr)


def waiting(until):
    """Visible from the start of the loop until `until`, and again once the loop has reset."""
    return anim([(0, "opacity:1"), (until, "opacity:1"), (until + 0.15, "opacity:0"),
                 (RESET + 0.3, "opacity:0"), (RESET + 0.7, "opacity:1"), (T, "opacity:1")])


class Path:
    def __init__(self, x, y):
        self.d = [f"M{x:g},{y:g}"]
        self.pts = [(x, y)]

    def L(self, x, y):
        self.d.append(f"L{x:g},{y:g}")
        self.pts.append((x, y))
        return self

    def C(self, x1, y1, x2, y2, x, y):
        x0, y0 = self.pts[-1]
        self.d.append(f"C{x1:g},{y1:g} {x2:g},{y2:g} {x:g},{y:g}")
        for i in range(1, 41):
            u = i / 40
            a, b, c, e = (1 - u) ** 3, 3 * (1 - u) ** 2 * u, 3 * (1 - u) * u ** 2, u ** 3
            self.pts.append((a * x0 + b * x1 + c * x2 + e * x, a * y0 + b * y1 + c * y2 + e * y))
        return self

    def Q(self, cx, cy, x, y):
        x0, y0 = self.pts[-1]
        self.d.append(f"Q{cx:g},{cy:g} {x:g},{y:g}")
        for i in range(1, 21):
            u = i / 20
            a, b, c = (1 - u) ** 2, 2 * (1 - u) * u, u ** 2
            self.pts.append((a * x0 + b * cx + c * x, a * y0 + b * cy + c * y))
        return self

    @property
    def length(self):
        return sum(math.dist(p, q) for p, q in zip(self.pts, self.pts[1:]))

    def __str__(self):
        return " ".join(self.d)


def scurve(x1, y1, x2, y2):
    mx = (x1 + x2) / 2
    return Path(x1, y1).C(mx, y1, mx, y2, x2, y2)


def wire(p):
    return f'<path d="{p}" fill="none" stroke="{LINE2}" stroke-width="1"/>'


def comet(p, t0, t1, color=LIME, seg=14, reverse=False):
    """A short bright dash that runs along the path between t0 and t1."""
    L = p.length
    seg = min(seg, max(6, L * 0.5))
    a, b = (f"{seg:.1f}", f"{-L:.1f}") if not reverse else (f"{-L:.1f}", f"{seg:.1f}")
    k = anim([(0, f"opacity:0;stroke-dashoffset:{a}"), (t0 - 0.03, f"opacity:0;stroke-dashoffset:{a}"),
              (t0, f"opacity:1;stroke-dashoffset:{a}", EASE), (t1, f"opacity:1;stroke-dashoffset:{b}"),
              (t1 + 0.12, f"opacity:0;stroke-dashoffset:{b}"), (T, f"opacity:0;stroke-dashoffset:{b}")])
    return (f'<path class="{k}" d="{p}" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" '
            f'stroke-dasharray="{seg:.1f} {L + seg + 20:.1f}" opacity="0"/>')


def text(x, y, s, fill=TEXT, size=11, font=MONO, anchor="start", weight=400, cls="", extra=""):
    c = f' class="{cls}"' if cls else ""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    w = f' font-weight="{weight}"' if weight != 400 else ""
    return (f'<text x="{x:g}" y="{y:g}" font-family="{font}" font-size="{size:g}" fill="{fill}"{a}{w}{c}{extra}>'
            f'{s}</text>')


def card(b, rx=10):
    return (f'<rect x="{b["x"]}" y="{b["y"]}" width="{b["w"]}" height="{b["h"]}" rx="{rx}" fill="{CARD}" '
            f'stroke="{LINE}"/>')


def glow(b, t0, t1, color=MUTED, rx=10, width=1):
    """The card's outline brightens while its step is the one happening."""
    k = window(t0, t1, 0.3, 0.5)
    return (f'<rect class="{k}" x="{b["x"]}" y="{b["y"]}" width="{b["w"]}" height="{b["h"]}" rx="{rx}" fill="none" '
            f'stroke="{color}" stroke-width="{width}" opacity="0"/>')


def check(x, y, cls="", color=GREEN):
    c = f' class="{cls}"' if cls else ""
    return (f'<path{c} d="M{x},{y + 4} l3,3 l5.5,-6.5" fill="none" stroke="{color}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def cross(x, y, cls):
    return (f'<path class="{cls}" d="M{x + 1},{y} l6.5,6.5 M{x + 7.5},{y} l-6.5,6.5" fill="none" stroke="{RED}" '
            f'stroke-width="1.6" stroke-linecap="round" opacity="0"/>')


def mark(mx, y, done_at, wait_until=None):
    """A row's state on its right edge: a quiet dot while it waits, then a check."""
    until = done_at if wait_until is None else wait_until
    return (f'<circle class="{waiting(until)}" cx="{mx + 4.5}" cy="{y - 3.5}" r="1.8" fill="{FAINT}" opacity="0"/>'
            + check(mx, y - 7.5, appear(done_at, 0.2)))


def dot(cx, cy, working, done_at, r=3):
    """A status dot: grey while idle, lime while it works, green when it has finished."""
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{LINE2}"/>'
            f'<circle class="{window(working, done_at, 0.2, 0.2)}" cx="{cx}" cy="{cy}" r="{r}" fill="{LIME}" '
            f'opacity="0"/>'
            f'<circle class="{appear(done_at, 0.2)}" cx="{cx}" cy="{cy}" r="{r}" fill="{GREEN}"/>')


def build(freeze=None):
    css.clear()
    _n[0] = 0
    o = []
    S = {s[0]: (s[1], s[2]) for s in STEPS}

    o.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{PANEL}" stroke="{LINE}"/>')

    # identity
    o.append(text(32, 58, "Razvan Frandes", INK, 28, SANS, weight=600, extra=' letter-spacing="-0.6"'))
    o.append(text(32, 82, "Senior AI Engineer · full-stack TypeScript · Cluj, remote EU", MUTED, 12))

    # stepper, top right: the step that is happening is bright and underlined
    x = W - 32
    for label, t0, t1, _, _ in reversed(STEPS):
        w = len(label) * 6.6
        x0 = x - w
        o.append(text(x0, 58, label, FAINT))
        o.append(text(x0, 58, label, INK, cls=window(t0 + 0.05, t1 - 0.25), extra=' opacity="0"'))
        o.append(f'<rect class="{window(t0 + 0.05, t1 - 0.25)}" x="{x0:.1f}" y="65" width="{w:.1f}" height="1.5" '
                 f'rx="0.75" fill="{LIME}" opacity="0"/>')
        x = x0 - 16

    # ---- wires -------------------------------------------------------------------
    w_mem = Path(122, M["y"]).L(122, A["y"] + A["h"])
    w_brief = Path(A["x"] + A["w"], CY).L(O["x"], CY)
    t_cy = [t["y"] + t["h"] / 2 for t in THREADS]
    w_fan = [scurve(O["x"] + O["w"], CY, THREADS[i]["x"], t_cy[i]) for i in range(3)]

    def pill_y(i, j):
        return THREADS[i]["y"] + j * 21

    w_pill = [[scurve(THREADS[i]["x"] + THREADS[i]["w"], t_cy[i], PILL_X, pill_y(i, j) + PILL_H / 2)
               for j in range(3)] for i in range(3)]
    eval_cy = E["y"] + E["h"] / 2
    w_merge = [scurve(PILL_X + PILL_W, pill_y(i, 2) + PILL_H / 2, E["x"], eval_cy) for i in range(3)]
    w_eval_gate = Path(E["x"] + E["w"], eval_cy).L(G["x"], eval_cy)
    w_gate_main = Path(G["x"] + G["w"], HEADY).L(MAINX, HEADY)
    gx = G["x"] + G["w"] / 2
    lx = THREADS[2]["x"] + THREADS[2]["w"] / 2
    gate_bottom, thread_bottom = G["y"] + G["h"], THREADS[2]["y"] + THREADS[2]["h"]
    w_back = (Path(gx, gate_bottom).L(gx, RAIL_Y - 12).Q(gx, RAIL_Y, gx - 12, RAIL_Y).L(lx + 12, RAIL_Y)
              .Q(lx, RAIL_Y, lx, RAIL_Y - 12).L(lx, thread_bottom))
    w_lesson = (Path(gx, gate_bottom).L(gx, RAIL_Y - 12).Q(gx, RAIL_Y, gx - 12, RAIL_Y)
                .L(M["x"] + M["w"], RAIL_Y))
    for p in [w_mem, w_brief, *w_fan, *[p for row in w_pill for p in row], *w_merge, w_eval_gate, w_gate_main,
              w_back, w_lesson]:
        o.append(wire(p))

    # ---- 1. context: the brief, and memory --------------------------------------------
    c0, c1 = S["context"]
    o.append(card(A))
    o.append(glow(A, c0, c1))
    o.append(text(A["x"] + 12, A["y"] + 22, "brief", MUTED, 10.5))
    rows = [("task", "pace alert"), ("done", "tests + eval"), ("keep out", "billing/")]
    for i, (k, v) in enumerate(rows):
        y = A["y"] + 48 + i * 19
        r = rise(0.6 + i * 0.4)
        o.append(f'<g class="{r}">{text(A["x"] + 12, y, k, MUTED)}{text(A["x"] + 72, y, v, TEXT)}</g>')
    ny = A["y"] + 116
    r = rise(3.9)
    o.append(f'<g class="{r}"><path d="M{A["x"] + 12},{ny - 19} H{A["x"] + A["w"] - 12}" stroke="{LINE}"/>'
             f'{text(A["x"] + 12, ny, "note", LIME)}{text(A["x"] + 72, ny, "mock the clock", TEXT)}</g>')

    m0, m1 = S["memory"]
    o.append(card(M))
    o.append(glow(M, 1.9, 4.2))
    o.append(glow(M, 28.8, m1))
    o.append(text(M["x"] + 12, M["y"] + 21, "memory", MUTED, 10.5))
    o.append(text(M["x"] + M["w"] - 12, M["y"] + 21, "hunchbook", MUTED, 10, anchor="end"))
    for i in range(15):
        tx = M["x"] + 12 + i * 10
        if i < 14:
            o.append(f'<rect x="{tx}" y="{M["y"] + 32}" width="6" height="12" rx="1.5" fill="{LINE2}"/>')
        if i == 8:
            o.append(f'<rect class="{appear(2.7, 0.2)}" x="{tx}" y="{M["y"] + 32}" width="6" height="12" rx="1.5" '
                     f'fill="{LIME}"/>')
        if i == 14:
            o.append(f'<rect class="{appear(28.9, 0.3)}" x="{tx}" y="{M["y"] + 32}" width="6" height="12" rx="1.5" '
                     f'fill="{LIME}"/>')
    k = anim([(0, "opacity:0;transform:translateX(0px)"), (1.98, "opacity:0;transform:translateX(0px)"),
              (2.0, "opacity:.32;transform:translateX(0px)", "linear"),
              (3.2, "opacity:.32;transform:translateX(140px)"), (3.4, "opacity:0;transform:translateX(140px)"),
              (T, "opacity:0;transform:translateX(0px)")])
    o.append(f'<rect class="{k}" x="{M["x"] + 10}" y="{M["y"] + 29}" width="10" height="18" rx="2" fill="{LIME}" '
             f'opacity="0"/>')
    o.append(text(M["x"] + 12, M["y"] + 64, "1 match, 13 quiet", MUTED, 10.5, cls=window(3.2, 28.8),
                  extra=' opacity="0"'))
    o.append(text(M["x"] + 12, M["y"] + 64, "+ lesson with evidence", TEXT, 10.5, cls=appear(29.2)))

    # ---- 2. the coordinator: it plans, launches and reports, and builds nothing ----------
    k0, k1 = S["coordinator"]
    o.append(card(O))
    o.append(glow(O, 5.3, k1))
    o.append(glow(O, 27.9, 29.4))
    o.append(text(O["x"] + 12, O["y"] + 21, "coordinator", TEXT))
    for i, (lab, at) in enumerate([("plan", 5.7), ("launch", 7.4), ("report", 28.0)]):
        y = O["y"] + 44 + i * 18
        o.append(text(O["x"] + 12, y, lab, MUTED, 10.5))
        o.append(mark(O["x"] + O["w"] - 21, y, at))

    # ---- 3. threads, each with the agents it starts -----------------------------------------
    o.append(text(THREADS[0]["x"] + 2, 108, "threads", FAINT, 10))
    o.append(text(PILL_X + 2, 108, "agents", FAINT, 10))
    names = ["api", "ui", "tests"]
    bars = [[(56, FAINT), (84, GREEN), (44, GREEN)], [(70, FAINT), (48, GREEN), (84, GREEN)],
            [(52, FAINT), (78, GREEN), (64, GREEN)]]
    agents = ["explore", "build", "review"]
    arrive = [6.5, 6.9, 7.3]
    for i, t in enumerate(THREADS):
        d = i * 0.3
        reviewed = 14.7 + d
        o.append(card(t))
        o.append(glow(t, arrive[i], 16.2))
        o.append(text(t["x"] + 12, t["y"] + 21, names[i], TEXT))
        o.append(dot(t["x"] + t["w"] - 15, t["y"] + 17, arrive[i], reviewed))
        for j, (bw, col) in enumerate(bars[i]):
            by = t["y"] + 31 + j * 8
            op = ' fill-opacity="0.75"' if col == GREEN else ""
            at = 10.0 + d + j * 0.7
            if i == 2 and j == 2:
                # in the tests thread an assertion is removed; the gate sends it back and the line is restored
                o.append(f'<rect class="{window(at, 23.3, 0.3, 0.2)}" x="{t["x"] + 12}" y="{by}" width="{bw}" '
                         f'height="3" rx="1.5" fill="{RED}" opacity="0"/>')
                o.append(f'<rect class="{appear(23.4)}" x="{t["x"] + 12}" y="{by}" width="{bw}" height="3" '
                         f'rx="1.5" fill="{col}"{op}/>')
            else:
                o.append(f'<rect class="{appear(at, 0.3)}" x="{t["x"] + 12}" y="{by}" width="{bw}" height="3" '
                         f'rx="1.5" fill="{col}"{op}/>')
        # the agents: explore, then build, then a fresh one to review
        spans = [(8.8 + d, 9.9 + d), (9.7 + d, 12.0 + d), (13.4 + d, 14.6 + d)]
        for j, lab in enumerate(agents):
            py = pill_y(i, j)
            o.append(f'<rect x="{PILL_X}" y="{py}" width="{PILL_W}" height="{PILL_H}" rx="8" fill="{CARD}" '
                     f'stroke="{LINE}"/>')
            o.append(text(PILL_X + 10, py + 11.5, lab, MUTED, 10))
            o.append(dot(PILL_X + PILL_W - 10, py + 8, spans[j][0], spans[j][1], r=2.5))
            k = window(spans[j][0], spans[j][1], 0.2, 0.4)
            o.append(f'<rect class="{k}" x="{PILL_X}" y="{py}" width="{PILL_W}" height="{PILL_H}" rx="8" '
                     f'fill="none" stroke="{MUTED}" opacity="0"/>')
    # the tests thread gets its change back from the gate, and its build agent fixes it
    bt = THREADS[2]
    by = pill_y(2, 1)
    o.append(glow(bt, 22.3, 23.5, RED))
    bx, bcy = PILL_X + PILL_W - 10, by + 8
    o.append(f'<circle class="{window(22.7, 23.2, 0.15, 0.1)}" cx="{bx}" cy="{bcy}" r="2.5" fill="{RED}" opacity="0"/>')
    o.append(f'<circle class="{window(23.2, 23.6, 0.1, 0.15)}" cx="{bx}" cy="{bcy}" r="2.5" fill="{LIME}" '
             f'opacity="0"/>')
    o.append(f'<rect class="{window(22.7, 23.5, 0.15, 0.3)}" x="{PILL_X}" y="{by}" width="{PILL_W}" '
             f'height="{PILL_H}" rx="8" fill="none" stroke="{RED}" opacity="0"/>')

    # ---- 5. evals -------------------------------------------------------------------------
    e0, e1 = S["evals"]
    o.append(card(E))
    o.append(glow(E, e0, e1))
    o.append(text(E["x"] + 12, E["y"] + 21, "eval", TEXT))
    o.append(text(E["x"] + 12, E["y"] + 35, "7 questions", MUTED, 10))
    for i in range(7):
        sx, sy = E["x"] + 12 + i * 12.4, E["y"] + 45
        o.append(f'<rect x="{sx + 0.5:g}" y="{sy + 0.5}" width="8" height="8" rx="2" fill="none" stroke="{LINE2}"/>')
        o.append(f'<rect class="{appear(16.8 + i * 0.35, 0.2)}" x="{sx:g}" y="{sy}" width="9" height="9" rx="2" '
                 f'fill="{GREEN}"/>')
    o.append(text(E["x"] + 12, E["y"] + 74, "7 of 7 found", TEXT, cls=appear(19.3)))

    # ---- 6. gate --------------------------------------------------------------------------
    g0, g1 = S["gate"]
    o.append(card(G))
    o.append(glow(G, g0, g1))
    o.append(glow(G, 20.8, 24.4, RED))
    o.append(glow(G, 25.8, g1, GREEN))
    o.append(text(G["x"] + 12, G["y"] + 22, "commit-warden", TEXT))
    labels = ["tests kept", "config kept", "no secrets", "checks pass"]
    ticks = [24.7, 25.0, 25.3, 25.6]
    for i, lab in enumerate(labels):
        y = G["y"] + 47 + i * 18
        mx = G["x"] + G["w"] - 21
        o.append(text(G["x"] + 12, y, lab, MUTED, 10.5))
        o.append(mark(mx, y, ticks[i], 20.8 if i == 0 else None))
        if i == 0:
            o.append(cross(mx, y - 7, window(20.8, 24.6, 0.2, 0.1)))
    o.append(text(G["x"] + 12, G["y"] + 122, "blocked · 1 of 3", RED, 10.5, cls=window(20.9, 24.4),
                  extra=' opacity="0"'))
    o.append(text(G["x"] + 12, G["y"] + 122, "pass", GREEN, 10.5, cls=appear(25.8)))

    # main: the branch, and the commit that lands on it
    o.append(f'<path d="M{MAINX},{HEADY} V{HEADY + 66}" stroke="{LINE2}"/>')
    for y in (HEADY, HEADY + 32, HEADY + 56):
        o.append(f'<circle cx="{MAINX}" cy="{y}" r="3.5" fill="{PANEL}" stroke="{FAINT}"/>')
    o.append(text(MAINX, HEADY + 86, "main", MUTED, 10.5, anchor="middle"))
    ring = anim([(0, "opacity:0;stroke-width:0"), (26.48, "opacity:0;stroke-width:0"),
                 (26.5, "opacity:.55;stroke-width:1", OUT), (27.6, "opacity:0;stroke-width:16"),
                 (T, "opacity:0;stroke-width:0")])
    o.append(f'<circle class="{ring}" cx="{MAINX}" cy="{HEADY}" r="4" fill="none" stroke="{GREEN}" opacity="0"/>')
    o.append(f'<circle class="{appear(26.5, 0.25)}" cx="{MAINX}" cy="{HEADY}" r="4.5" fill="{GREEN}"/>')

    # ---- what moves along the wires ---------------------------------------------------------
    o.append(comet(w_mem, 3.5, 3.9, seg=8))
    o.append(comet(w_brief, 5.0, 5.3, seg=7))
    for i in range(3):
        d = i * 0.3
        o.append(comet(w_fan[i], arrive[i] - 0.5, arrive[i]))                      # launch
        o.append(comet(w_pill[i][0], 8.5 + d, 8.8 + d, seg=8))                     # explore
        o.append(comet(w_pill[i][1], 9.4 + d, 9.7 + d, seg=8))                     # build
        o.append(comet(w_pill[i][2], 13.1 + d, 13.4 + d, seg=8))                   # review
        o.append(comet(w_merge[i], 15.0 + d, 15.6 + d))                            # the reviewed change moves on
        o.append(comet(w_fan[i], 27.3 + i * 0.12, 27.9 + i * 0.12, reverse=True))  # report
    o.append(comet(w_eval_gate, 19.9, 20.4, seg=8))
    o.append(comet(w_back, 21.3, 22.3, RED, seg=18))
    o.append(comet(w_pill[2][1], 22.4, 22.7, RED, seg=8))
    o.append(comet(w_back, 23.6, 24.5, LIME, seg=18, reverse=True))
    o.append(comet(w_gate_main, 26.1, 26.5, GREEN, seg=10))
    o.append(comet(w_lesson, 27.4, 28.8, LIME, seg=22))

    # ---- caption --------------------------------------------------------------------------
    o.append(f'<path d="M32,400 H{W - 32}" stroke="{LINE}"/>')
    span = W - 64
    k = anim([(0, f"opacity:1;stroke-dashoffset:{span}"), (RESET, "opacity:1;stroke-dashoffset:0"),
              (RESET + 0.5, "opacity:0;stroke-dashoffset:0"), (T, f"opacity:0;stroke-dashoffset:{span}")])
    o.append(f'<path class="{k}" d="M32,400 H{W - 32}" stroke="{FAINT}" stroke-dasharray="{span} {span}" '
             f'opacity="0"/>')
    for i, (_, t0, t1, title, sentence) in enumerate(STEPS):
        k = window(t0 + 0.05, t1 - 0.25, 0.3, 0.25)  # one caption is gone before the next one comes in
        o.append(f'<g class="{k}" opacity="0">{text(32, 433, f"{i + 1:02d}", LIME, 12)}'
                 f'{text(58, 433, title, INK, 15, SANS, weight=600)}'
                 f'{text(32, 457, sentence, MUTED, 13.5, SANS)}</g>')
    # shown only when nothing is animated
    k = anim([(0, "opacity:0"), (T, "opacity:0")])
    o.append(f'<g class="{k}">{text(32, 433, "How I ship with coding agents", INK, 15, SANS, weight=600)}'
             f'{text(32, 457, "A coordinator launches threads, each thread starts its own agents, a fresh reviewer and fixed evals judge, a gate decides.", MUTED, 13.5, SANS)}</g>')

    style = "".join(css) + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    if freeze is not None:
        style += f"*{{animation-play-state:paused!important;animation-delay:-{freeze}s!important}}"
    alt = ("Razvan Frandes, Senior AI Engineer. An animated diagram of how he ships with coding agents: a brief and "
           "a note from memory go to a coordinator, which launches three threads; each thread starts its own agents "
           "to explore, build and review with fresh context; an eval finds 7 of 7 planted problems; commit-warden "
           "blocks a removed assertion and then lets the fixed change into main; the threads report and the lesson "
           "is saved to memory.")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{alt}"><style>{style}</style>' + "".join(o) + "</svg>")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        with open(sys.argv[2], "w") as f:
            f.write(build(float(sys.argv[1])))
    else:
        out = os.path.join(HERE, "factory.svg")
        with open(out, "w") as f:
            f.write(build())
        print("wrote", out, os.path.getsize(out), "bytes")
