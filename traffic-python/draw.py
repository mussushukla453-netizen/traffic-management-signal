"""Draws the four-way junction with matplotlib (queues, crossing vehicles, signals)."""
from math import ceil

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

SIZE = {"bike": (14, 8), "car": (22, 13), "bus": (38, 15)}              # length, width
COLOUR = {"bike": "#f59e0b", "car": "#3b82f6", "bus": "#ef4444"}
BACK = [(0, -1), (1, 0), (0, 1), (-1, 0)]                               # queue direction per lane
STOP = [(300, 235), (325, 300), (260, 325), (235, 260)]                 # stop point per lane
LIGHT = [(340, 226), (340, 340), (220, 334), (226, 220)]                # signal position per lane


def _vehicle(ax, lane, d, vtype):
    length, width = SIZE[vtype]
    bx, by = BACK[lane]
    cx = STOP[lane][0] + bx * (d + length / 2)
    cy = STOP[lane][1] + by * (d + length / 2)
    w, h = (length, width) if bx else (width, length)
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fc=COLOUR[vtype], ec="none", zorder=3))


def draw_junction(sim):
    fig, ax = plt.subplots(figsize=(5, 5), dpi=110)
    ax.set_xlim(0, 560)
    ax.set_ylim(560, 0)          # y grows downwards, like a canvas
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 560, 560, fc="#cfe3c8", ec="none"))
    ax.add_patch(Rectangle((240, 0), 80, 560, fc="#4b5563", ec="none"))
    ax.add_patch(Rectangle((0, 240), 560, 80, fc="#4b5563", ec="none"))
    dash = dict(color="white", lw=1.2, dashes=(6, 5), zorder=2)
    for xs, ys in [((280, 280), (0, 240)), ((280, 280), (320, 560)), ((0, 240), (280, 280)), ((320, 560), (280, 280))]:
        ax.plot(xs, ys, **dash)
    for xs, ys in [((280, 320), (238, 238)), ((322, 322), (280, 320)), ((240, 280), (322, 322)), ((238, 238), (240, 280))]:
        ax.plot(xs, ys, color="white", lw=3, zorder=2)
    for text, x, y in [("N", 300, 20), ("E", 542, 305), ("S", 260, 556), ("W", 18, 265)]:
        ax.text(x, y, text, color="white", ha="center", va="center", fontsize=9, fontweight="bold")

    for lane in range(4):                                   # waiting vehicles
        d, hidden = 2, 0
        for vtype, _ in sim.queues[lane]:
            if d > 230:
                hidden += 1
                continue
            _vehicle(ax, lane, d, vtype)
            d += SIZE[vtype][0] + 4
        if hidden:
            lx, ly = LIGHT[lane]
            ax.text(lx, ly + (-22 if lane < 2 else 32), f"+{hidden}", ha="center", fontsize=8, fontweight="bold")
    for lane, vtype, t0 in sim.crossing:                    # vehicles crossing now
        _vehicle(ax, lane, -(sim.t - t0) / 2.5 * 320, vtype)

    for lane in range(4):                                   # signals
        on = lane == sim.cur
        colour = ("#22c55e" if sim.phase == "G" else "#facc15") if on else "#ef4444"
        x, y = LIGHT[lane]
        ax.add_patch(Circle((x, y), 14, fc=colour, ec="#111", lw=1.5, zorder=4))
        if on:
            ax.text(x, y, str(ceil(sim.left)), ha="center", va="center", fontsize=8, fontweight="bold", zorder=5)
    fig.tight_layout(pad=0.2)
    return fig
