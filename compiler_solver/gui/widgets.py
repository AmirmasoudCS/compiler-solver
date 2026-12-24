import tkinter as tk
from tkinter import ttk, font


def add_table(notebook, table):
    """Add a Table as a scrollable tab and select it."""
    frame = ttk.Frame(notebook)
    frame.table = table  # for saving
    cols = [str(i) for i in range(len(table.header))]
    tree = ttk.Treeview(frame, columns=cols, show="headings")
    measure = font.nametofont("TkDefaultFont").measure
    for i, c in enumerate(cols):
        texts = [str(table.header[i])] + [str(r[i]) for r in table.rows]
        tree.heading(c, text=table.header[i])
        tree.column(c, width=max(map(measure, texts)) + 24, stretch=False)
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