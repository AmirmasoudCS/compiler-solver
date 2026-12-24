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


def ranges(symbols):
    """Shorten long runs: a, b, c, d -> a-d."""
    out, run = [], []
    for s in sorted(symbols) + [None]:
        if run and s and len(s) == 1 and len(run[-1]) == 1 and ord(s) == ord(run[-1]) + 1:
            run.append(s)
            continue
        out += [f"{run[0]}-{run[-1]}"] if len(run) > 3 else run
        run = [s]
    return out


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

    lanes = {1: [], -1: []}  # column spans in use below (1) and above (-1)

    def lane(side, lo, hi):
        """Return a y outside every state between two columns."""
        n = sum(not (hi < x or lo > z) for x, z in lanes[side])
        lanes[side].append((lo, hi))
        ys = [p[1] for s, p in pos.items() if lo <= level[s] <= hi]
        edge = max(ys) if side == 1 else min(ys)
        return edge + side * ((50 if side == 1 else 80) + 26 * n), n

    # short spans first, so long arrows go around them
    for (a, b), syms in sorted(labels.items(), key=lambda e: abs(level[e[0][1]] - level[e[0][0]])):
        p, q, label = pos[a], pos[b], ", ".join(ranges(syms))
        if a == b:  # self loop above the state
            px, py = p
            c.create_line(px - 10, py - R + 2, px - 30, py - R - 40, px + 30, py - R - 40,
                          px + 10, py - R + 2, smooth=True, arrow="last")
            text(px, py - R - 38, label)
            continue
        gap = level[b] - level[a]
        if gap == 1:  # next column: straight arrow
            s, e = toward(p, q, R), toward(q, p, R)
            c.create_line(*s, *e, arrow="last")
            text((s[0] + e[0]) / 2, (s[1] + e[1]) / 2, label)
        elif gap == 0:  # same column: go around through the space beside it
            side = 1 if p[1] < q[1] else -1
            x = p[0] + side * (R + 22)
            c.create_line(p[0] + side * R, p[1], x, p[1], x, q[1], q[0] + side * R, q[1],
                          arrow="last")
            text(x, (p[1] + q[1]) / 2, label)
        else:  # back or long arrow: use a lane below or above the states
            y, n = lane(1 if gap < 0 else -1, *sorted((level[a], level[b])))
            off = R + 10 + 6 * (n % 4)
            x1, x2 = p[0] + off, q[0] - off
            c.create_line(p[0] + R, p[1], x1, p[1], x1, y, x2, y, x2, q[1], q[0] - R, q[1],
                          arrow="last")
            text((x1 + x2) / 2, y, label)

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