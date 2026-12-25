import tkinter as tk
from tkinter import ttk, font


def autosize(frame, tree, table):
    """Grow the text and columns to use the space the window gives the table."""
    base = font.nametofont("TkDefaultFont")
    family, points = base.actual("family"), abs(base.actual("size"))
    cells = [[str(v) for v in column]
             for column in zip(table.header, *table.rows)]
    natural = [max(map(base.measure, column)) + 24 for column in cells]
    line = base.metrics("linespace")
    last = [None]

    def fit(event):
        width, height = event.width - 24, event.height - 24
        if width < 100 or height < 50 or (width, height) == last[0]:
            return
        last[0] = (width, height)
        # fill the width, but keep at least 15 rows visible in long tables
        by_width = width / sum(natural)
        by_height = height / ((min(len(table.rows), 15) + 1) * line * 1.5)
        scale = max(1.0, min(by_width, by_height, 2.2))
        size = max(points, int(points * scale))
        name = f"Fit{size}.Treeview"
        style = ttk.Style()
        style.configure(name, font=(family, size), rowheight=int(line * size / points * 1.5))
        style.configure(name + ".Heading", font=(family, size, "bold"))
        tree.configure(style=name)
        widths = [int(w * size / points * 1.08) for w in natural]
        spare = max(0, width - sum(widths)) // len(widths)
        for i, w in enumerate(widths):
            tree.column(str(i), width=w + spare, stretch=False)

    frame.bind("<Configure>", fit)


def add_table(notebook, table):
    """Add a Table as a scrollable tab and select it."""
    frame = ttk.Frame(notebook)
    frame.table = table  # for saving
    cols = [str(i) for i in range(len(table.header))]
    tree = ttk.Treeview(frame, columns=cols, show="headings")
    for i, c in enumerate(cols):
        tree.heading(c, text=table.header[i])
    for row in table.rows:
        tree.insert("", "end", values=[str(v) for v in row])
    y = ttk.Scrollbar(frame, command=tree.yview)
    x = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=y.set, xscrollcommand=x.set)
    tree.grid(row=0, column=0, sticky="nsew")
    y.grid(row=0, column=1, sticky="ns")
    x.grid(row=1, column=0, sticky="ew")
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)
    autosize(frame, tree, table)
    notebook.add(frame, text=table.title[:30])
    notebook.select(frame)
    return frame


def clear(notebook):
    for name in notebook.tabs():
        notebook.nametowidget(name).destroy()


def entry_row(parent, label, button, action):
    row = ttk.Frame(parent)
    row.pack(fill="x", pady=4)
    ttk.Label(row, text=label).pack(side="left")
    entry = ttk.Entry(row)
    entry.pack(side="left", fill="x", expand=True, padx=6)
    entry.bind("<Return>", lambda e: action())
    ttk.Button(row, text=button, command=action).pack(side="left")
    return entry