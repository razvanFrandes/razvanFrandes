# Generates assets/header-dark.svg and assets/header-light.svg: python3 assets/make_header.py
import os

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 300
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

THEMES = {
    "dark": dict(bg="#0b0f17", grid="#151c2b", glow="#1d4ed8", name="#f8fafc", role="#93c5fd", muted="#64748b",
                 box="#0f1623", stroke="#26314a", text="#cbd5e1", line="#26314a", pulse="#60a5fa",
                 gate="#f59e0b", gate_fill="#1f1608", ok="#34d399", bad="#f87171"),
    "light": dict(bg="#ffffff", grid="#eef2f7", glow="#93c5fd", name="#0f172a", role="#1d4ed8", muted="#64748b",
                  box="#f8fafc", stroke="#cbd5e1", text="#334155", line="#cbd5e1", pulse="#2563eb",
                  gate="#d97706", gate_fill="#fffbeb", ok="#059669", bad="#dc2626"),
}

# node: (id, label, x, y, w)  y is the box centre
NODES = [
    ("task", "task", 548, 150, 62),
    ("orch", "orchestrator", 636, 150, 118),
    ("a1", "agent", 786, 92, 74),
    ("a2", "agent", 786, 150, 74),
    ("a3", "agent", 786, 208, 74),
    ("rev", "reviewer", 892, 150, 92),
    ("gate", "commit-warden", 1012, 150, 126),
    ("main", "main", 1166, 150, 0),
]
BOX_H = 32
POS = {n[0]: n for n in NODES}


def right(nid):
    _, _, x, y, w = POS[nid]
    return x + w, y


def left(nid):
    _, _, x, y, _ = POS[nid]
    return x, y


def path(a, b):
    (x1, y1), (x2, y2) = right(a), left(b)
    mx = (x1 + x2) / 2
    return f"M{x1},{y1} C{mx},{y1} {mx},{y2} {x2},{y2}"


EDGES = [("task", "orch"), ("orch", "a1"), ("orch", "a2"), ("orch", "a3"),
         ("a1", "rev"), ("a2", "rev"), ("a3", "rev"), ("rev", "gate"), ("gate", "main")]


CYCLE = 6.0


def pulse(d, color, t0, t1, r=3.4):
    """A dot that travels the path between t0 and t1 seconds of the cycle, hidden otherwise."""
    a, b = t0 / CYCLE, t1 / CYCLE
    kt = f"0;{a:.3f};{b:.3f};1"
    return (f'<circle r="{r}" fill="{color}" opacity="0">'
            f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{a:.3f};{b:.3f};1" '
            f'dur="{CYCLE}s" repeatCount="indefinite" calcMode="discrete"/>'
            f'<animateMotion dur="{CYCLE}s" repeatCount="indefinite" path="{d}" keyPoints="0;0;1;1" keyTimes="{kt}" '
            f'calcMode="linear"/></circle>')


def build(t):
    c = THEMES[t]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'role="img" aria-label="Razvan Frandes, Senior AI Engineer">']
    out.append(f"""<defs>
<pattern id="g" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="{c['grid']}" stroke-width="1"/></pattern>
<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{c['glow']}" stop-opacity="0.35"/><stop offset="1" stop-color="{c['glow']}" stop-opacity="0"/></radialGradient>
<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{c['bg']}" stop-opacity="1"/><stop offset="0.35" stop-color="{c['bg']}" stop-opacity="0.6"/><stop offset="1" stop-color="{c['bg']}" stop-opacity="0"/></linearGradient>
</defs>""")
    out.append(f'<rect width="{W}" height="{H}" rx="14" fill="{c["bg"]}"/>')
    out.append(f'<rect width="{W}" height="{H}" rx="14" fill="url(#g)"/>')
    out.append(f'<circle cx="900" cy="150" r="260" fill="url(#glow)"><animate attributeName="r" values="240;275;240" dur="8s" repeatCount="indefinite"/></circle>')
    out.append(f'<rect width="560" height="{H}" fill="url(#fade)"/>')
    # identity
    out.append(f'<text x="60" y="128" font-family="{SANS}" font-size="46" font-weight="700" fill="{c["name"]}" letter-spacing="-0.5">Razvan Frandes</text>')
    out.append(f'<text x="62" y="166" font-family="{MONO}" font-size="17" fill="{c["role"]}">Senior AI Engineer · Cluj, remote EU</text>')
    out.append(f'<text x="62" y="206" font-family="{SANS}" font-size="15" fill="{c["muted"]}">I build the AI inside products, and the factory</text>')
    out.append(f'<text x="62" y="228" font-family="{SANS}" font-size="15" fill="{c["muted"]}">that lets coding agents ship them safely.</text>')
    # edges
    for a, b in EDGES:
        out.append(f'<path d="{path(a, b)}" fill="none" stroke="{c["line"]}" stroke-width="1.5"/>')
    # pulses: work flows through, one change is stopped at the gate
    # one cycle: a task fans out, comes back through review, passes the gate; then a bad change is stopped
    flow = [("task", "orch", 0.0, 0.7, "pulse"), ("orch", "a1", 0.7, 1.4, "pulse"), ("orch", "a2", 0.7, 1.4, "pulse"),
            ("orch", "a3", 0.7, 1.4, "pulse"), ("a1", "rev", 1.6, 2.3, "pulse"), ("a2", "rev", 1.7, 2.4, "pulse"),
            ("a3", "rev", 1.8, 2.5, "pulse"), ("rev", "gate", 2.6, 3.3, "pulse"), ("gate", "main", 3.4, 4.1, "ok"),
            ("rev", "gate", 4.4, 5.1, "bad")]
    for a, b, t0, t1, col in flow:
        out.append(pulse(path(a, b), c[col], t0, t1))
    # nodes
    for nid, label, x, y, w in NODES:
        if nid == "main":
            out.append(f'<circle cx="{x + 4}" cy="{y}" r="5" fill="{c["ok"]}"/>')
            out.append(f'<text x="{x - 10}" y="{y + 26}" font-family="{MONO}" font-size="12" fill="{c["muted"]}">main</text>')
            continue
        gate = nid == "gate"
        fill, stroke = (c["gate_fill"], c["gate"]) if gate else (c["box"], c["stroke"])
        out.append(f'<rect x="{x}" y="{y - BOX_H / 2}" width="{w}" height="{BOX_H}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
        out.append(f'<text x="{x + w / 2}" y="{y + 4.5}" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="{c["gate"] if gate else c["text"]}">{label}</text>')
    # the gate flashes when it stops a change
    gx, gy, gw = POS["gate"][2], POS["gate"][3], POS["gate"][4]
    out.append(f'<rect x="{gx}" y="{gy - BOX_H / 2}" width="{gw}" height="{BOX_H}" rx="8" fill="none" stroke="{c["bad"]}" stroke-width="2" opacity="0">'
               f'<animate attributeName="opacity" values="0;0;0.95;0.95;0" keyTimes="0;0.85;0.86;0.97;1" dur="{CYCLE}s" repeatCount="indefinite"/></rect>')
    out.append(f'<text x="{gx + gw / 2}" y="{gy + 38}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{c["bad"]}" opacity="0">'
               f'deleted test · blocked<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.85;0.86;0.97;1" dur="{CYCLE}s" repeatCount="indefinite"/></text>')
    out.append(f'<text x="{gx + gw / 2}" y="{gy + 38}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{c["ok"]}" opacity="0">'
               f'checks pass<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.56;0.57;0.7;0.71;1" dur="{CYCLE}s" repeatCount="indefinite"/></text>')
    out.append(f'<text x="{gx + gw / 2}" y="{gy - 28}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{c["muted"]}">a person decides exceptions</text>')
    out.append("</svg>")
    return "\n".join(out)


for theme in THEMES:
    with open(os.path.join(HERE, f"header-{theme}.svg"), "w") as f:
        f.write(build(theme))
print("ok")
