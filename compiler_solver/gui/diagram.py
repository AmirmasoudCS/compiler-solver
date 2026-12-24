"""Draws a state diagram on a Tkinter canvas, laid out left to right."""
import math
import tkinter as tk
from tkinter import ttk

R, DX, DY = 20, 100, 90


def layout(edges, start):
    """Column = shortest distance from the start state."""
    level, queue = {start: 0}, [start]
    for s in queue:
        for a, _, b in edges:
            if a == s and b not in level:
                level[b] = level[s] + 1
                queue.append(b)
    columns = {}
    for s in queue:
        columns.setdefault(level[s], []).append(s)
    pos = {s: (x * DX, (i - (len(col) - 1) / 2) * DY)
           for x, col in columns.items() for i, s in enumerate(col)}
    return pos, level


def toward(p, q, dist):
    d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
    return p[0] + (q[0] - p[0]) * dist / d, p[1] + (q[1] - p[1]) * dist / d


def add_diagram(notebook, title, edges, start, accept):
    frame = ttk.Frame(notebook)
    c = tk.Canvas(frame, bg="white")
    frame.canvas = c  # for saving
    y = ttk.Scrollbar(frame, command=c.yview)
    x = ttk.Scrollbar(frame, orient="horizontal", command=c.xview)
    c.configure(yscrollcommand=y.set, xscrollcommand=x.set)
    c.grid(row=0, column=0, sticky="nsew")
    y.grid(row=0, column=1, sticky="ns")
    x.grid(row=1, column=0, sticky="ew")
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)

    pos, level = layout(edges, start)
    labels = {}  # one arrow per pair of states
    for a, sym, b in edges:
        labels.setdefault((a, b), []).append(sym)

    def text(px, py, s):
        item = c.create_text(px, py, text=s, fill="blue")
        c.tag_lower(c.create_rectangle(c.bbox(item), fill="white", outline=""), item)

    for (a, b), syms in labels.items():
        p, q, label = pos[a], pos[b], ", ".join(syms)
        if a == b:  # self loop above the state
            px, py = p
            c.create_line(px - 10, py - R + 2, px - 30, py - R - 40, px + 30, py - R - 40,
                          px + 10, py - R + 2, smooth=True, arrow="last")
            text(px, py - R - 38, label)
            continue
        dx, dy = q[0] - p[0], q[1] - p[1]
        d = math.hypot(dx, dy)
        straight = level[b] - level[a] == 1 and (b, a) not in labels
        bend = 0 if straight else 30 + d * 0.25
        # always bend to the same side of travel, so two-way arrows separate
        mid = ((p[0] + q[0]) / 2 + dy / d * bend, (p[1] + q[1]) / 2 - dx / d * bend)
        s, e = toward(p, mid, R), toward(q, mid, R)
        c.create_line(*s, *mid, *e, smooth=True, arrow="last")
        text(.25 * s[0] + .5 * mid[0] + .25 * e[0],
             .25 * s[1] + .5 * mid[1] + .25 * e[1], label)

    for s, (px, py) in pos.items():
        c.create_oval(px - R, py - R, px + R, py + R, fill="#eef", width=2)
        if s in accept:
            c.create_oval(px - R + 4, py - R + 4, px + R - 4, py + R - 4)
        c.create_text(px, py, text=str(s))
    sx, sy = pos[start]
    c.create_line(sx - R - 35, sy, sx - R, sy, arrow="last", width=2)

    x0, y0, x1, y1 = c.bbox("all")
    c.configure(scrollregion=(x0 - 30, y0 - 30, x1 + 30, y1 + 30))
    c.bind("<ButtonPress-1>", lambda ev: c.scan_mark(ev.x, ev.y))
    c.bind("<B1-Motion>", lambda ev: c.scan_dragto(ev.x, ev.y, gain=1))
    notebook.add(frame, text=title)