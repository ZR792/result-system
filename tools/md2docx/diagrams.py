"""Draws the testing-profile diagrams as SVG (the Markdown uses Mermaid; Word needs images).

Run:  python diagrams.py   (writes diagrams/*.svg; render.py turns them into PNG)
"""
import math
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "diagrams")
FONT = "Arial, Helvetica, sans-serif"
INK = "#1e293b"
MUTED = "#64748b"
ACCENT = "#4f46e5"


def svg(width, height, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="{FONT}">
<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>
<rect width="100%" height="100%" fill="#ffffff"/>
{body}
</svg>"""


def text(x, y, s, size=13, anchor="middle", color=INK, weight="normal", style="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" '
            f'font-weight="{weight}" font-style="{style}" dominant-baseline="middle">{s}</text>')


def node(x, y, label, r=22, dashed=False, fill="#eef2ff", exit_node=False):
    dash = ' stroke-dasharray="5 4"' if dashed else ""
    out = f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{ACCENT}" stroke-width="2"{dash}/>'
    if exit_node:
        out += f'<circle cx="{x}" cy="{y}" r="{r - 5}" fill="none" stroke="{ACCENT}" stroke-width="1.5"/>'
    return out + text(x, y + 1, label, 13, weight="bold")


def edge(a, b, r=22, label=None, lx=0, ly=0, color=INK):
    (x1, y1), (x2, y2) = a, b
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    sx, sy, ex, ey = x1 + ux * r, y1 + uy * r, x2 - ux * r, y2 - uy * r
    out = (f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{color}" '
           f'stroke-width="1.6" marker-end="url(#arrow)"/>')
    if label:
        out += text((sx + ex) / 2 + lx, (sy + ey) / 2 + ly, label, 12, color=MUTED, style="italic")
    return out


def path(d, label=None, lx=0, ly=0, arrow=True):
    m = ' marker-end="url(#arrow)"' if arrow else ""
    out = f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.6"{m}/>'
    if label:
        out += text(lx, ly, label, 12, color=MUTED, style="italic")
    return out


def note(x, y, s, anchor="middle"):
    return text(x, y, s, 11.5, anchor=anchor, color=MUTED)


# ---------------------------------------------------------------- BR-07 state diagram
def state_diagram():
    def state(x, label, fill, stroke):
        return (f'<rect x="{x}" y="125" width="150" height="56" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
                + text(x + 75, 153, label, 15, weight="bold"))

    b = []
    b.append(f'<circle cx="34" cy="153" r="9" fill="{INK}"/>')
    b.append(path("M 43 153 L 168 153") + text(105, 140, "Admin creates", 12, color=MUTED, style="italic")
             + text(105, 168, "offering", 12, color=MUTED, style="italic"))
    b.append(state(170, "Draft", "#f1f5f9", "#64748b"))
    b.append(state(440, "Submitted", "#fef3c7", "#d97706"))
    b.append(state(710, "Published", "#d1fae5", "#059669"))
    # Draft -> Submitted (top) and Submitted -> Draft (bottom)
    b.append(path("M 320 140 L 438 140") + text(380, 104, "Teacher submits", 12, color=MUTED, style="italic")
             + text(380, 120, "(all 4 marks entered)", 11, color=MUTED, style="italic"))
    b.append(path("M 440 168 L 322 168") + text(380, 186, "Admin sends back", 12, color=MUTED, style="italic"))
    # Submitted -> Published
    b.append(path("M 590 153 L 708 153") + text(650, 140, "Admin publishes", 12, color=MUTED, style="italic"))
    # self loops
    b.append(path("M 220 125 C 200 60, 290 60, 270 123", "Teacher saves draft", 245, 52))
    b.append(path("M 760 125 C 740 60, 830 60, 810 123", "Any edit is rejected", 785, 52))
    return svg(890, 215, "\n".join(b))


# ---------------------------------------------------------------- CFG: get_grade
def cfg_get_grade():
    P = {"N1": (260, 60), "N2": (440, 60), "N3": (260, 160), "N4": (440, 160),
         "N5": (260, 260), "N8": (440, 260), "N6": (260, 370), "N7": (260, 480), "X": (560, 480)}
    b = []
    b.append(edge(P["N1"], P["N2"], label="F", ly=-12))
    b.append(edge(P["N1"], P["N3"], label="T", lx=-12))
    b.append(edge(P["N3"], P["N4"], label="T", ly=-12))
    b.append(edge(P["N3"], P["N5"], label="F", lx=-12))
    b.append(edge(P["N5"], P["N8"], label="no more bands", ly=-12))
    b.append(edge(P["N5"], P["N6"], label="next band", lx=-36))
    b.append(edge(P["N6"], P["N7"], label="T", lx=-12))
    # back edge N6 -> N5 on the right
    b.append(path("M 280 358 C 340 340, 340 290, 280 272", "F", 344, 315))
    # exits: N2, N4, N8 join a bus on the right; N7 goes straight across
    for n in ("N2", "N4", "N8"):
        x, y = P[n]
        b.append(path(f"M {x + 22} {y} L 560 {y}", arrow=False))
    b.append(path("M 560 60 L 560 456"))
    b.append(edge(P["N7"], P["X"]))
    for name, (x, y) in P.items():
        if name == "X":
            b.append(node(x, y, "exit", r=24, fill="#ffffff", exit_node=True).replace(">exit<", ' font-size="10">exit<'))
        else:
            b.append(node(x, y, name, dashed=(name == "N8"), fill="#f8fafc" if name == "N8" else "#eef2ff"))
    notes = {"N1": "is a number, not a bool?", "N3": "total < 0 or > 100?", "N5": "for each band", "N6": "total >= minimum?",
             "N7": "return grade, points"}
    for n, s in notes.items():
        x, y = P[n]
        b.append(note(x - 32, y, s, anchor="end"))
    b.append(note(440, 92, "raise ValueError"))
    b.append(note(440, 192, "raise ValueError"))
    b.append(note(440, 292, "return F, 0.00"))
    b.append(note(440, 308, "(unreachable)"))
    b.append(text(300, 535, "E = 12, N = 9, V(G) = 12 − 9 + 2 = 5", 13, color=ACCENT, weight="bold"))
    return svg(620, 560, "\n".join(b))


# ---------------------------------------------------------------- CFG: calculate_gpa
def cfg_calculate_gpa():
    P = {"N1": (70, 110), "N2": (200, 110), "N3": (330, 110), "N5": (460, 110),
         "N4": (330, 240), "N6": (200, 240), "N7": (110, 360), "N8": (290, 360), "X": (330, 470)}
    b = []
    b.append(edge(P["N1"], P["N2"]))
    b.append(edge(P["N2"], P["N3"], label="next course", ly=-13))
    b.append(edge(P["N3"], P["N5"], label="F", ly=-12))
    b.append(edge(P["N3"], P["N4"], label="T", lx=12))
    b.append(edge(P["N2"], P["N6"], label="no more courses", lx=-56))
    b.append(edge(P["N6"], P["N7"], label="T", lx=-12, ly=-6))
    b.append(edge(P["N6"], P["N8"], label="F", lx=12, ly=-6))
    # back edge N5 -> N2 over the top
    b.append(path("M 460 88 C 460 30, 200 30, 200 86", "loop", 330, 34))
    # exits
    b.append(path("M 110 384 L 110 470 L 304 470"))
    b.append(edge(P["N8"], P["X"]))
    b.append(edge(P["N4"], P["X"]))
    for name, (x, y) in P.items():
        if name == "X":
            b.append(node(x, y, "exit", r=24, fill="#ffffff", exit_node=True).replace(">exit<", ' font-size="10">exit<'))
        else:
            b.append(node(x, y, name))
    b.append(note(70, 148, "init"))
    b.append(note(208, 150, "for each course", anchor="start"))
    b.append(note(338, 150, "hours <= 0?", anchor="start"))
    b.append(note(460, 148, "add points × hours"))
    b.append(note(358, 240, "raise ValueError", anchor="start"))
    b.append(note(172, 240, "total_hours == 0?", anchor="end"))
    b.append(note(110, 398, "return 0.00", anchor="end").replace('x="110"', 'x="100"'))
    b.append(note(272, 396, "return GPA", anchor="end"))
    b.append(text(270, 520, "E = 11, N = 9, V(G) = 11 − 9 + 2 = 4", 13, color=ACCENT, weight="bold"))
    return svg(560, 545, "\n".join(b))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, fn in [("br07-states", state_diagram), ("cfg-get-grade", cfg_get_grade),
                     ("cfg-calculate-gpa", cfg_calculate_gpa)]:
        with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
            f.write(fn())
        print("wrote", name + ".svg")
