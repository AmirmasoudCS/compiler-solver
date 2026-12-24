"""Draws a state diagram on a Tkinter canvas, laid out left to right."""
import math
import tkinter as tk
from tkinter import ttk

R, DX, DY = 20, 110, 100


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


def curve_points(p, q, bend, steps=24):
    """Quadratic curve from circle p to circle q. Returns (start, control, end, samples)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = math.hypot(dx, dy) or 1
    mid = ((p[0] + q[0]) / 2 + dy / d * bend, (p[1] + q[1]) / 2 - dx / d * bend)
    s, e = toward(p, mid, R), toward(q, mid, R)
    samples = [tuple((1 - t) ** 2 * s[i] + 2 * t * (1 - t) * mid[i] + t * t * e[i]
                     for i in (0, 1)) for t in (k / steps for k in range(steps + 1))]
    return s, mid, e, samples


def cell(p):
    return int(p[0] // 7), int(p[1] // 7)


def route(a, b, pos, used, tips, marks):
    """Try many bends; keep the one that hits the fewest states, arrows and labels."""
    def cost(bend):
        s, mid, e, pts = curve_points(pos[a], pos[b], bend)
        hits = sum(math.dist(x, c) < R + 7 for n, c in pos.items() if n not in (a, b) for x in pts)
        near = sum(cell(x) in used for x in pts)
        crowd = sum(math.dist(pts[len(pts) // 2], m) < 22 for m in marks)
        ends = sum(math.dist(x, y) < 11 for x in (s, e) for y in tips)
        return hits * 1000 + near * 6 + crowd * 150 + ends * 60 + abs(bend) * 0.3

    bends = [0] + [sign * k for k in range(20, 421, 20) for sign in (1, -1)]
    return min(bends, key=cost)


def draw(c, edges, pos, start, accept, bends):
    """`bends` remembers each arrow's curve; only missing ones are searched.""" 
    c.delete("all")
    labels = {}  # one arrow per pair of states
    for a, sym, b in edges:
        labels.setdefault((a, b), []).append(sym)

    def text(px, py, value):
        item = c.create_text(px, py, text=value, fill="blue")
        c.tag_lower(c.create_rectangle(c.bbox(item), fill="white", outline=""), item)

    used, tips, marks, texts = set(), [], [], []
    # self loops first, then short arrows, so long ones go around them
    order = sorted(labels, key=lambda e: (e[0] != e[1], math.dist(pos[e[0]], pos[e[1]])))
    for a, b in order:
        label = ", ".join(ranges(labels[a, b]))
        if a == b:
            px, py = pos[a]
            c.create_line(px - 10, py - R + 2, px - 30, py - R - 40, px + 30, py - R - 40,
                          px + 10, py - R + 2, smooth=True, arrow="last")
            texts.append((px, py - R - 34, label))
            marks.append((px, py - R - 34))
            continue
        if (a, b) not in bends:
            bends[a, b] = route(a, b, pos, used, tips, marks)
        s, mid, e, pts = curve_points(pos[a], pos[b], bends[a, b])
        c.create_line(*s, *mid, *e, smooth=True, arrow="last")
        used.update(map(cell, pts))
        tips += [s, e]
        marks.append(pts[len(pts) // 2])
        texts.append((*pts[len(pts) // 2], label))

    for n, (px, py) in pos.items():
        c.create_oval(px - R, py - R, px + R, py + R, fill="#eef", width=2)
        if n in accept:
            c.create_oval(px - R + 4, py - R + 4, px + R - 4, py + R - 4)
        c.create_text(px, py, text=str(n))
    sx, sy = pos[start]
    c.create_line(sx - R - 35, sy, sx - R, sy, arrow="last", width=2)
    for item in texts:  # labels on top of every arrow
        text(*item)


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

    pos, _ = layout(edges, start)
    bends = {}
    held, pending = [None], [False]  # dragged state, redraw already queued

    def redraw():
        pending[0] = False
        draw(c, edges, pos, start, accept, bends)

    def refresh():
        bends.clear()  # search for good curves again
        redraw()
        x0, y0, x1, y1 = c.bbox("all")
        c.configure(scrollregion=(x0 - 30, y0 - 30, x1 + 30, y1 + 30))

    def press(ev):
        at = (c.canvasx(ev.x), c.canvasy(ev.y))
        held[0] = next((n for n, p in pos.items() if math.dist(p, at) <= R), None)
        c.scan_mark(ev.x, ev.y)

    def drag(ev):
        if held[0] is None:
            c.scan_dragto(ev.x, ev.y, gain=1)
            return
        pos[held[0]] = (c.canvasx(ev.x), c.canvasy(ev.y))
        if not pending[0]:  # several mouse events, one redraw
            pending[0] = True
            c.after_idle(redraw)

    c.bind("<ButtonPress-1>", press)
    c.bind("<B1-Motion>", drag)
    c.bind("<ButtonRelease-1>", lambda ev: held[0] is None or refresh())
    refresh()
    notebook.add(frame, text=title)