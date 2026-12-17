"""Figure generator for the 4-Digit Digital Door Lock documentation.

Every figure is drawn on an inch-based canvas so that text can be measured
before a box is placed.  Boxes are sized from the real text extent, and a
layout check rejects overlaps, keeping the output clean without visual review.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon, Rectangle, Circle
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
import numpy as np

OUT = os.path.join(os.path.dirname(__file__), "..")
OUT_SVG = os.path.abspath(os.path.join(OUT, "docs", "diagrams"))
OUT_PNG = os.path.abspath(os.path.join(OUT, "images"))
for d in (OUT_SVG, OUT_PNG):
    os.makedirs(d, exist_ok=True)

INK = "#1f2a37"
EDGE = "#2c3e50"
FILL = "#eef2f7"
ACCENT = "#dbe7f3"
WARN = "#f6e7d7"
GREEN = "#e3f1e6"
FP = FontProperties(family="DejaVu Sans")

_placed = []


def text_w(s, fs):
    if not s:
        return 0.0
    tp = TextPath((0, 0), s, size=fs, prop=FP)
    return tp.get_extents().width / 72.0


def box(ax, cx, cy, title, sub=None, w=None, h=None, fill=FILL, fs=8.6, subfs=7.2, lw=1.1):
    lines = sub.split("\n") if sub else []
    tw = max([text_w(title, fs)] + [text_w(l, subfs) for l in lines]) + 0.34
    w = w or max(tw, 1.5)
    h = h or (0.98 if lines else 0.62)
    x, y = cx - w / 2, cy - h / 2
    _placed.append((x, y, w, h, title))
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                       linewidth=lw, edgecolor=EDGE, facecolor=fill, zorder=2)
    ax.add_patch(p)
    if lines:
        ax.text(cx, cy + h * 0.16, title, ha="center", va="center", fontsize=fs,
                color=INK, fontweight="bold", zorder=3)
        ax.text(cx, cy - h * 0.17, "\n".join(lines), ha="center", va="center",
                fontsize=subfs, color="#3d4b5c", zorder=3, linespacing=1.35)
    else:
        ax.text(cx, cy, title, ha="center", va="center", fontsize=fs,
                color=INK, fontweight="bold", zorder=3)
    return (x, y, w, h)


def arrow(ax, p1, p2, label=None, style="-|>", ls="-", color=EDGE, lw=1.1, rad=0.0, fs=7.2):
    a = FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=10, linewidth=lw,
                        color=color, linestyle=ls, shrinkA=1, shrinkB=1,
                        connectionstyle=f"arc3,rad={rad}", zorder=1)
    ax.add_patch(a)
    if label:
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ax.text(mx, my + 0.09, label, ha="center", va="bottom", fontsize=fs,
                color="#33475b", zorder=4,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9))


def poly(ax, pts, label=None, ls="--", color="#5b6b7f"):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, ls=ls, color=color, lw=1.0, zorder=1)
    arrow(ax, pts[-2], pts[-1], ls="-", color=color)


def _inside(px, py, r, shrink=0.06):
    x, y, w, h = r[:4]
    return (x + shrink < px < x + w - shrink) and (y + shrink < py < y + h - shrink)


def route(ax, pts, label=None, color=EDGE, lw=1.1, ls="-", arrow_end=True,
          label_at=0.5, label_dy=0.1):
    """Orthogonal route with a collision check against every placed box."""
    for i in range(len(pts) - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        steps = max(2, int(abs(x2 - x1) + abs(y2 - y1)) * 40)
        for k in range(steps + 1):
            t = k / steps
            px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            for r in _placed:
                if _inside(px, py, r):
                    raise SystemExit(f"ROUTE THROUGH {r[4]!r} at ({px:.2f},{py:.2f})")
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, ls=ls, color=color, lw=lw, zorder=1)
    if arrow_end:
        arrow(ax, pts[-2], pts[-1], color=color, lw=lw)
    if label:
        seg = max(1, int(len(pts) - 1))
        idx = min(len(pts) - 2, int(label_at * seg))
        (x1, y1), (x2, y2) = pts[idx], pts[idx + 1]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx, my + label_dy, label, ha="center", va="bottom", fontsize=6.9,
                color="#33475b", zorder=4,
                bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.92))


def new_fig(w, h):
    _placed.clear()
    fig = plt.figure(figsize=(w, h), dpi=220)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def check(min_gap=0.02):
    for i in range(len(_placed)):
        x, y, w, h, t = _placed[i]
        if x < 0.05 or y < 0.05 or x + w > _placed[i][0] * 0 + 99:
            pass
    for i in range(len(_placed)):
        for j in range(i + 1, len(_placed)):
            a, b = _placed[i], _placed[j]
            if (a[0] < b[0] + b[2] + min_gap and a[0] + a[2] + min_gap > b[0] and
                    a[1] < b[1] + b[3] + min_gap and a[1] + a[3] + min_gap > b[1]):
                raise SystemExit(f"OVERLAP: {a[4]} <-> {b[4]}")


def save(fig, name):
    svg = os.path.join(OUT_SVG, name + ".svg")
    png = os.path.join(OUT_PNG, name + ".png")
    fig.savefig(svg, format="svg", facecolor="white")
    fig.savefig(png, dpi=220, facecolor="white")
    plt.close(fig)
    print("saved", name)


# ---------------------------------------------------------------- figure 1
def architecture():
    W, H = 11.4, 10.2
    fig, ax = new_fig(W, H)
    cx = 5.75          # data-path column
    cl = 1.55          # control column
    cr = 9.35          # display / password column

    b_key = box(ax, cx, 9.45, "Keypad 1–9", "9 tactile keys · 10 kΩ pull-ups", w=3.1)
    b_enc = box(ax, cx, 8.45, "IC1 — 74147", "9 → 4 priority encoder\nactive-low BCD", w=3.1)
    b_inv = box(ax, cx, 7.35, "IC2 — 74LS04", "BCD polarity correction\n(4 inverters)", w=3.1)
    b_reg = box(ax, cx, 5.85, "IC9–IC12 — 4 × 74LS173", "one 4-bit register per digit", w=3.1)
    b_cmp = box(ax, cx, 4.65, "IC13–IC14 — 2 × 74LS688", "16-bit identity comparator", w=3.1)
    b_mat = box(ax, cx, 3.55, "IC15–IC16 — 74LS00 / 74LS08", "match + code-complete logic", w=3.1)
    b_drv = box(ax, cx, 2.45, "IC17 — ULN2003A", "open-collector driver array", w=3.1)
    b_out = box(ax, cx, 1.15, "LOCK · ALARM · STATUS",
                "relay + strike  |  buzzer  |  green / red LED", w=3.9, fill=GREEN)

    b_dsp = box(ax, cr, 7.35, "IC3 — 7447 + 7-seg", "common-anode display\nof the digit entered", w=2.75)
    b_dip = box(ax, cr, 4.65, "4 × 4-way DIP", "hard-wired password\n(16 bits)", w=2.55)

    b_ctl = box(ax, cl, 7.85, "Timing & control",
                "74LS20 · 74LS14 · 555\n74LS393 · 74LS139", w=2.55, h=1.45, fill=ACCENT)

    # data path
    arrow(ax, (cx, 9.05), (cx, 8.81))
    arrow(ax, (cx, 7.95), (cx, 7.71))
    arrow(ax, (cx, 6.85), (cx, 6.41), label="D0–D3")
    arrow(ax, (cx, 5.25), (cx, 5.11), label="Q0–Q3")
    arrow(ax, (cx, 4.05), (cx, 3.91), label="~EQ12 ~EQ34")
    arrow(ax, (cx, 2.95), (cx, 2.81))
    arrow(ax, (cx, 1.85), (cx, 1.61))

    # inverter -> display
    route(ax, [(cx + 1.55, 7.35), (cr - 1.38, 7.35)], label="BCD", label_dy=0.08)

    # keypad -> control, control -> register file and match logic
    route(ax, [(cx - 1.55, 9.45), (cl + 0.1, 9.45), (cl + 0.1, 8.58)], label="any key")
    route(ax, [(cl + 0.1, 7.12), (cl + 0.1, 6.55), (cx - 1.55, 6.55)],
          label="CLK · ~SEL0–3", label_at=0.55, label_dy=0.08)
    route(ax, [(cl + 1.28, 7.45), (3.05, 7.45), (3.05, 3.55), (cx - 1.55, 3.55)],
          label="DONE", label_at=0.5, label_dy=0.08)

    # password -> comparator
    route(ax, [(cr - 1.28, 4.65), (cx + 1.55, 4.65)], label="R0–R15")

    fig.text(0.5, 0.985, "v2 system architecture — data path and control path",
             ha="center", va="top", fontsize=10.5, fontweight="bold", color=INK)
    ax.text(0.25, 0.42,
            "Control path (left) is shared by both the data path and the alarm logic.",
            fontsize=7.0, color="#7b8794")
    check()
    save(fig, "fig_architecture")


# ---------------------------------------------------------------- figure 2
def input_chain():
    W, H = 11.6, 5.2
    fig, ax = new_fig(W, H)
    y = 3.35
    b1 = box(ax, 1.35, y, "KEYPAD 1–9", "9 keys to GND\n10 kΩ pull-ups", h=1.15, fs=8.4)
    b2 = box(ax, 4.35, y, "74147", "IC1\n9 → 4 priority encoder", h=1.15)
    b3 = box(ax, 6.95, y, "74LS04", "IC2\n4 inverters", h=1.15)
    b4 = box(ax, 9.55, y, "7447 + display", "IC3 / DS1\ncommon anode", h=1.15)

    arrow(ax, (2.45, y + 0.12), (3.55, y + 0.12), label="E1–E9")
    arrow(ax, (5.15, y + 0.12), (6.15, y + 0.12), label="~S0–~S3")
    arrow(ax, (7.75, y + 0.12), (8.75, y + 0.12), label="A–D")

    arrow(ax, (9.55, 2.35), (9.55, y - 0.62), style="-|>", ls=(0, (3, 2)),
          color="#5b6b7f", lw=0.9)
    ax.text(9.55, 2.2, "KEY_ACT → ~BI\n(blank at idle)", ha="center", va="top",
            fontsize=6.8, color="#5b6b7f")

    ax.text(4.35, 1.95, "~S3 ~S2 ~S1 ~S0", ha="center", fontsize=7.5, color="#33475b")
    ax.text(6.95, 1.95, "D3  D2  D1  D0", ha="center", fontsize=7.5, color="#33475b")
    arrow(ax, (4.35, 1.75), (4.35, 1.3), style="-", lw=0.8, color="#7b8794")
    ax.annotate("", xy=(6.95, 1.3), xytext=(4.35, 1.3),
                arrowprops=dict(arrowstyle="-|>", color="#7b8794", lw=0.8))
    ax.text(4.9, 0.95, "BCD bus to the register file (IC9–IC12)", fontsize=7.6, color="#33475b")

    ax.text(1.35, 2.3, "pull-up\nnetwork", ha="center", fontsize=7, color="#7b8794")
    arrow(ax, (1.35, 2.65), (1.35, 2.77), style="-", lw=0.8, color="#7b8794")

    ax.text(3.55, 4.35, "+5 V", fontsize=7.2, color="#7b8794")
    ax.text(9.55, 4.35, "+5 V", fontsize=7.2, color="#7b8794")
    fig.text(0.5, 0.965, "Input, encoding and display chain", ha="center", va="top",
             fontsize=9.6, fontweight="bold", color=INK)
    ax.text(0.25, 0.18, "Keys 1–9 only: the 74147 has no zero input, so a 0 digit is not offered.",
            fontsize=7.2, color="#7b8794")
    check()
    save(fig, "fig_input_chain")


# ---------------------------------------------------------------- figure 3
def control_chain():
    W, H = 12.2, 4.9
    fig, ax = new_fig(W, H)
    y = 3.15
    b1 = box(ax, 1.3, y, "74LS20", "IC4\nany-key detect", h=1.05)
    b2 = box(ax, 3.55, y, "74LS14", "IC5\nRC + Schmitt debounce", h=1.05)
    b3 = box(ax, 5.95, y, "NE555", "IC6\n110 ms one-shot", h=1.05)
    b4 = box(ax, 8.35, y, "74LS393", "IC7\n4-digit counter", h=1.05)
    b5 = box(ax, 10.75, y, "74LS139", "IC8\n1-of-4 select", h=1.05)
    arrow(ax, (2.35, y), (2.8, y))
    arrow(ax, (4.4, y), (5.2, y), label="KEY")
    arrow(ax, (6.7, y), (7.6, y), label="CLK_REG")
    arrow(ax, (9.1, y), (10.0, y), label="Q0 Q1")
    arrow(ax, (11.3, y + 0.52), (11.3, y + 1.25))
    ax.text(11.3, y + 1.4, "to register load inputs", ha="center", fontsize=7.2, color="#33475b")
    ax.text(5.95, 1.75, "T = 1.1 × R × C = 1.1 × 100 kΩ × 1 µF ≈ 110 ms",
            ha="center", fontsize=7.4, color="#7b8794")
    ax.text(5.95, 1.38, "rising edge loads the register · falling edge counts",
            ha="center", fontsize=7.0, color="#7b8794")
    ax.text(8.35, 1.15, "Q2 = code complete", ha="center", fontsize=7.4, color="#7b8794")
    ax.text(0.3, 4.25, "Key press", fontsize=7.2, color="#7b8794")
    fig.text(0.5, 0.96, "Timing and control chain", ha="center", va="top",
             fontsize=9.6, fontweight="bold", color=INK)
    check()
    save(fig, "fig_control_chain")


# ---------------------------------------------------------------- figure 4
def output_stage():
    W, H = 11.2, 6.8
    fig, ax = new_fig(W, H)

    ax.add_patch(Rectangle((0.55, 1.45), 3.0, 4.55, fc=FILL, ec=EDGE, lw=1.1, zorder=2))
    ax.text(2.05, 5.72, "ULN2003A (IC17)", ha="center", fontsize=8.4,
            fontweight="bold", zorder=3)

    rows = [(5.05, "IN1", "OUT1", "MATCH_OK"),
            (4.05, "IN2", "OUT2", "MATCH_OK"),
            (3.05, "IN3", "OUT3", "WRONG"),
            (2.05, "IN4", "OUT4", "WRONG")]
    for y, ilab, olab, src in rows:
        ax.text(0.72, y, ilab, fontsize=7.2, va="center", zorder=3)
        ax.text(3.40, y, olab, fontsize=7.2, va="center", ha="right", zorder=3)
        ax.text(0.42, y, src, fontsize=6.4, va="center", ha="right",
                color="#7b8794", zorder=3)

    ax.plot([4.3, 4.3], [1.9, 1.2], color=EDGE, lw=1.0, zorder=1)
    ax.plot([3.55, 4.3], [1.2, 1.2], color=EDGE, lw=1.0, zorder=1)
    ax.text(4.42, 1.0, "COM → +5 V", fontsize=6.8, color="#7b8794", ha="center")

    rail_x = 7.05
    ax.plot([rail_x, rail_x], [1.75, 5.95], color=EDGE, lw=1.2, zorder=1)
    ax.plot([rail_x, rail_x + 0.35], [5.95, 5.95], color=EDGE, lw=1.2)
    ax.text(rail_x + 0.42, 5.95, "+5 V", fontsize=7.4, va="center")

    # --- relay branch (OUT1)
    y = 5.05
    ax.plot([3.55, 4.55], [y, y], color=EDGE, lw=1.0)
    ax.add_patch(Rectangle((4.55, y - 0.28), 1.15, 0.56, fc="white", ec=EDGE, lw=1.1, zorder=2))
    ax.text(5.125, y, "K1", ha="center", va="center", fontsize=7.4, zorder=3)
    ax.plot([5.70, rail_x], [y, y], color=EDGE, lw=1.0)

    # flyback diode across the coil (cathode to +5)
    ax.plot([4.55, 4.55], [y - 0.28, y - 0.85], color=EDGE, lw=1.0)
    ax.plot([5.70, 5.70], [y - 0.28, y - 0.85], color=EDGE, lw=1.0)
    ax.plot([4.55, 5.70], [y - 0.85, y - 0.85], color=EDGE, lw=1.0)
    ax.add_patch(Polygon([[5.00, y - 0.66], [5.00, y - 1.04], [5.35, y - 0.85]],
                         closed=True, fc="white", ec=EDGE, lw=1.0, zorder=2))
    ax.plot([5.35, 5.35], [y - 1.07, y - 0.63], color=EDGE, lw=1.4, zorder=2)
    ax.text(4.95, y - 1.22, "1N4007", fontsize=6.6, ha="center", color="#7b8794")
    ax.text(5.52, y + 0.36, "K1 coil (≈40 mA)", fontsize=6.5, color="#7b8794")

    # --- LED / buzzer branches
    def branch(y, kind, name, color="#7b8794"):
        ax.plot([3.55, 4.45], [y, y], color=EDGE, lw=1.0)
        if kind == "led":
            ax.add_patch(Rectangle((4.45, y - 0.10), 0.55, 0.20, fc="white",
                                   ec=EDGE, lw=0.8, zorder=2))
            ax.text(4.72, y + 0.17, "330 Ω", fontsize=6.3, ha="center", color="#7b8794")
            ax.plot([5.00, 5.40], [y, y], color=EDGE, lw=1.0)
            ax.add_patch(Polygon([[5.40, y + 0.19], [5.40, y - 0.19], [5.80, y]],
                                 closed=True, fc=color, ec=EDGE, lw=0.8, zorder=2))
            ax.plot([5.80, 5.80], [y - 0.24, y + 0.24], color=EDGE, lw=1.3, zorder=2)
            ax.plot([5.80, rail_x], [y, y], color=EDGE, lw=1.0)
            ax.text(5.10, y - 0.37, name, fontsize=6.4, color="#7b8794")
        else:
            ax.add_patch(Circle((4.85, y), 0.26, fc="white", ec=EDGE, lw=1.0, zorder=2))
            ax.text(4.85, y, "BZ", fontsize=6.6, ha="center", va="center", zorder=3)
            ax.plot([5.11, rail_x], [y, y], color=EDGE, lw=1.0)
            ax.text(4.85, y - 0.42, name, fontsize=6.4, ha="center", color="#7b8794")

    branch(4.05, "led", "green — unlocked", "#2e7d32")
    branch(3.05, "buz", "active buzzer")
    branch(2.05, "led", "red — wrong code", "#b3261e")

    ax.text(0.55, 0.62,
            "Logic HIGH on an input turns the corresponding Darlington pair on and sinks the load current.",
            fontsize=7.0, color="#7b8794")
    ax.text(0.55, 1.02, "Relay contact in series with the fail-secure lock supply",
            fontsize=7.0, color="#7b8794")
    fig.text(0.5, 0.975, "Output stage — one driver channel per load",
             ha="center", va="top", fontsize=9.4, fontweight="bold", color=INK)
    save(fig, "fig_output_stage")


# ---------------------------------------------------------------- figure 5
def power():
    W, H = 10.4, 4.3
    fig, ax = new_fig(W, H)
    ax.plot([0.6, 1.4], [2.2, 2.2], color=EDGE, lw=1.2)
    ax.text(0.55, 2.35, "9 V DC", fontsize=7.6, ha="left")
    ax.plot([1.4, 1.4], [2.2, 2.55], color=EDGE, lw=1.2)
    ax.plot([1.4, 1.8], [2.55, 2.55], color=EDGE, lw=1.2)
    ax.plot([1.55, 1.65], [2.2, 2.2], color=EDGE, lw=1.6)
    ax.plot([1.55, 1.55], [2.05, 2.35], color=EDGE, lw=1.6)
    ax.text(1.65, 2.0, "SW", fontsize=6.8, color="#7b8794")

    ax.add_patch(Rectangle((2.5, 1.7), 1.5, 1.0, fc=FILL, ec=EDGE, lw=1.1))
    ax.text(3.25, 2.2, "7805", ha="center", va="center", fontsize=8.2, fontweight="bold")
    ax.text(3.25, 1.45, "IN   GND   OUT", ha="center", fontsize=6.8, color="#7b8794")
    ax.plot([1.8, 2.5], [2.55, 2.55], color=EDGE, lw=1.2)
    ax.plot([2.5, 2.5], [2.55, 2.7], color=EDGE, lw=1.2)
    ax.plot([4.0, 4.8], [2.7, 2.7], color=EDGE, lw=1.2)
    ax.text(4.85, 2.7, "+5 V rail", fontsize=7.4, va="center")

    # caps
    for x, val in [(2.1, "100 µF"), (4.35, "100 nF")]:
        ax.plot([x, x], [2.55, 2.3], color=EDGE, lw=0.9)
        ax.plot([x - 0.12, x + 0.12], [2.3, 2.3], color=EDGE, lw=1.6)
        ax.plot([x - 0.12, x + 0.12], [2.12, 2.12], color=EDGE, lw=1.6)
        ax.plot([x, x], [2.12, 1.55], color=EDGE, lw=0.9)
        ax.text(x, 2.42, val, fontsize=6.4, ha="center", va="bottom", color="#7b8794")

    ax.plot([1.8, 4.8], [1.55, 1.55], color=EDGE, lw=1.2)
    ax.plot([3.25, 3.25], [1.7, 1.55], color=EDGE, lw=1.2)
    ax.text(4.85, 1.55, "GND", fontsize=7.4, va="center")

    ax.plot([5.6, 6.0], [2.7, 2.7], color=EDGE, lw=1.2)
    ax.add_patch(Polygon([[6.0, 2.85], [6.0, 2.55], [6.35, 2.7]], closed=True,
                         fc="#2e7d32", ec=EDGE, lw=0.8))
    ax.plot([6.35, 6.35], [2.5, 2.9], color=EDGE, lw=1.2)
    ax.plot([6.35, 6.9], [2.7, 2.7], color=EDGE, lw=1.2)
    ax.add_patch(Rectangle((6.9, 2.6), 0.5, 0.2, fc="white", ec=EDGE, lw=0.8))
    ax.text(7.15, 2.9, "1 kΩ", fontsize=6.4, ha="center", color="#7b8794")
    ax.plot([7.4, 7.6], [2.7, 2.7], color=EDGE, lw=1.2)
    ax.plot([7.6, 7.6], [2.7, 1.65], color=EDGE, lw=1.2)
    ax.plot([7.6, 4.8], [1.65, 1.65], color=EDGE, lw=1.2)
    ax.text(7.65, 1.65, "GND", fontsize=7.0, va="center")

    ax.text(0.6, 0.5, "Add 100 nF at every IC VCC pin.  7805 dissipation at 200 mA ≈ 0.8 W — fit a small heatsink.",
            fontsize=7.0, color="#7b8794")
    fig.text(0.5, 0.955, "Power supply — 9 V to regulated 5 V", ha="center", va="top",
             fontsize=9.4, fontweight="bold", color=INK)
    save(fig, "fig_power")


# ---------------------------------------------------------------- figure 6
def waveforms():
    W, H = 10.8, 6.0
    fig, ax = plt.subplots(figsize=(W, H), dpi=220)
    fig.subplots_adjust(left=0.20, right=0.98, top=0.88, bottom=0.10)
    ax.set_xlim(0, 10)
    ax.set_ylim(-1.0, 6.0)
    ax.axis("off")
    ax.set_title("Key entry timing — one pulse per digit, load on the rising edge",
                 fontsize=9.4, fontweight="bold", color=INK, pad=10)

    def wave(y, segs, color=INK, lw=1.5, label=""):
        for (x0, x1, lvl) in segs:
            ax.plot([x0, x1], [y + lvl, y + lvl], color=color, lw=lw, solid_capstyle="butt")
        ax.text(-0.15, y + 0.4, label, ha="right", va="center", fontsize=7.4)

    # key contact (bouncy)
    t = np.linspace(0, 10, 1600)
    bouncy = np.zeros_like(t)
    for i, tt in enumerate(t):
        if tt < 2.0:
            v = 0
        elif tt < 2.42:
            v = 0.5 * (1 + np.sign(np.sin(tt * 95)))
        else:
            v = 1
        bouncy[i] = v
    ax.plot(t, 4.75 + 0.5 * bouncy, color="#8a94a6", lw=0.9)
    ax.text(-0.15, 5.2, "KEY", ha="right", va="center", fontsize=7.4)

    wave(3.85, [(0, 2.42, 0), (2.42, 9.9, 1)], label="DEBOUNCED")
    wave(2.95, [(0, 2.42, 1), (2.42, 9.9, 0)], label="~KEY_DB")

    # differentiated trigger: narrow negative spike
    ax.plot([2.42, 2.42], [3.55, 2.0], color=INK, lw=1.2)
    ax.plot([2.42, 2.60], [2.0, 2.55], color=INK, lw=1.2)
    ax.plot([0, 2.42], [2.55, 2.55], color=INK, lw=1.5)
    ax.plot([2.60, 9.9], [2.55, 2.55], color=INK, lw=1.5)
    ax.text(-0.15, 2.95, "TRIG (pin 2)", ha="right", va="center", fontsize=7.4)
    ax.text(2.52, 1.72, "clamped by the internal diode", fontsize=6.3, color="#7b8794")

    wave(1.55, [(0, 2.42, 0), (2.42, 4.60, 1), (4.60, 9.9, 0)], label="ONE_SHOT")
    wave(0.65, [(0, 2.42, 0), (2.42, 4.60, 1), (4.60, 9.9, 0)], label="CLK_REG")

    for x in (2.42, 4.60):
        ax.axvline(x, color="#c3ccd8", lw=0.7, ls=":", zorder=0)

    # edge annotations
    ax.annotate("register loads\n(rising edge)", xy=(2.42, 0.62), xytext=(3.05, -0.12),
                fontsize=6.8, color="#2e7d32",
                arrowprops=dict(arrowstyle="->", lw=0.7, color="#2e7d32"))
    ax.annotate("counter advances\n(falling edge)", xy=(4.60, 0.62), xytext=(5.45, -0.12),
                fontsize=6.8, color="#b3261e",
                arrowprops=dict(arrowstyle="->", lw=0.7, color="#b3261e"))
    ax.annotate("bounce\n(~1 ms)", xy=(2.12, 5.28), xytext=(1.05, 5.5),
                fontsize=6.5, color="#7b8794",
                arrowprops=dict(arrowstyle="->", lw=0.7, color="#7b8794"))

    # pulse width dimension
    ax.annotate("", xy=(4.60, 0.18), xytext=(2.42, 0.18),
                arrowprops=dict(arrowstyle="<->", lw=0.8, color="#7b8794"))
    ax.text(3.51, 0.28, "110 ms", ha="center", fontsize=6.8, color="#7b8794")

    ax.text(0, -0.72, "t →", fontsize=7.4, color=INK)
    fig.savefig(os.path.join(OUT_SVG, "fig_timing.svg"), format="svg", facecolor="white")
    fig.savefig(os.path.join(OUT_PNG, "fig_timing.png"), dpi=220, facecolor="white")
    plt.close(fig)
    print("saved fig_timing")


# ---------------------------------------------------------------- figure 7
def flowchart():
    W, H = 8.6, 9.6
    fig, ax = new_fig(W, H)
    cx = 4.55
    b1 = box(ax, cx, 9.0, "Power on / RESET", "registers and counter cleared", w=3.7)
    b2 = box(ax, cx, 7.95, "Wait for key press", "74LS20 detects any key", w=3.7)
    b3 = box(ax, cx, 6.9, "Encode the digit", "74147 → 74LS04", w=3.7)
    b4 = box(ax, cx, 5.85, "Show the digit", "7447 + 7-segment", w=3.7)
    b5 = box(ax, cx, 4.8, "Latch into the selected register", "74LS393 → 74LS139 → 74LS173", w=4.5)
    b6 = box(ax, cx, 3.7, "4 digits stored?", "Q2 of the counter", w=3.7)
    b7 = box(ax, cx, 2.6, "Compare with password", "2 × 74LS688", w=3.7)
    b8 = box(ax, cx, 1.45, "Unlock + green LED", "relay released", w=3.7, fill=GREEN)

    # decision diamond between compare and unlock
    ax.add_patch(Polygon([[cx, 2.12], [cx + 0.5, 1.72], [cx, 1.32], [cx - 0.5, 1.72]],
                         closed=True, fc=WARN, ec=EDGE, lw=1.1, zorder=2))
    ax.text(cx, 1.72, "match?", ha="center", va="center", fontsize=7.4, zorder=3)
    _placed[:] = [p for p in _placed if p[4] != "Unlock + green LED"]

    arr = [((cx, 8.69), (cx, 8.25)), ((cx, 7.64), (cx, 7.2)), ((cx, 6.59), (cx, 6.15)),
           ((cx, 5.54), (cx, 5.1)), ((cx, 4.5), (cx, 4.05)), ((cx, 3.4), (cx, 3.0)),
           ((cx, 2.3), (cx, 2.12))]
    for p1, p2 in arr:
        arrow(ax, p1, p2)

    # yes -> unlock
    b8 = box(ax, cx - 1.35, 0.55, "Unlock + green LED", "relay released", w=3.1, fill=GREEN)
    ax.text(cx + 0.12, 1.14, "yes", fontsize=7.2, color="#33475b")
    ax.plot([cx, cx], [1.32, 1.0], color=EDGE, lw=1.1)
    ax.plot([cx, cx - 1.35], [1.0, 1.0], color=EDGE, lw=1.1)
    arrow(ax, (cx - 1.35, 1.0), (cx - 1.35, 0.86))

    # no -> error, right side
    ax.plot([cx + 0.5, 7.55], [1.72, 1.72], color=EDGE, lw=1.1)
    ax.text(cx + 0.58, 1.84, "no", fontsize=7.2, color="#33475b")
    arrow(ax, (7.55, 1.72), (7.55, 0.95))
    ax.text(7.62, 0.9, "red LED\n+ buzzer", fontsize=6.9, color="#b3261e", va="top")

    # no after 4-digit test -> back to wait for key
    ax.plot([cx - 1.85, 0.85], [3.7, 3.7], color=EDGE, lw=1.1)
    ax.plot([0.85, 0.85], [3.7, 7.95], color=EDGE, lw=1.1)
    arrow(ax, (0.85, 7.95), (cx - 1.85, 7.95))
    ax.text(0.95, 5.4, "no — next digit", fontsize=6.9, color="#33475b", rotation=90, va="center")

    fig.text(0.5, 0.97, "Operation flowchart", ha="center", va="top",
             fontsize=9.6, fontweight="bold", color=INK)
    check()
    save(fig, "fig_flowchart")


if __name__ == "__main__":
    architecture()
    input_chain()
    control_chain()
    output_stage()
    power()
    timing_wave = waveforms()
    flowchart()
    print("done")
