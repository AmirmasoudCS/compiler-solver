"""Draws a parse tree on a scrollable canvas."""
import tkinter as tk
from tkinter import ttk


def add_tree(notebook, title, tree):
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
    right = 30

    def draw(node, depth):
        nonlocal right
        sym, kids = node
        py = 30 + depth * 60
        if kids is None or not kids:
            px = right + len(sym) * 4
            right = px + len(sym) * 4 + 35
            if kids is not None:  # empty production
                c.create_line(px, py + 10, px, py + 50)
                c.create_text(px, py + 60, text="ε")
        else:
            xs = [draw(k, depth + 1) for k in kids]
            px = (xs[0] + xs[-1]) / 2
            for cx in xs:
                c.create_line(px, py + 10, cx, py + 50)
        c.create_text(px, py, text=sym, font=("TkDefaultFont", 11, "bold"))
        return px

    draw(tree, 0)
    x0, y0, x1, y1 = c.bbox("all")
    c.configure(scrollregion=(0, 0, x1 + 30, y1 + 30))
    notebook.add(frame, text=title)