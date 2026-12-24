"""Puts solution items into a notebook, and exports them."""
from tkinter import filedialog
from ..tables import Table
from ..solution import solve, to_markdown
from .background import run
from .widgets import add_table, clear
from .diagram import add_diagram
from .tree import add_tree


def show(notebook, items):
    clear(notebook)
    for item in items:
        if isinstance(item, Table):
            add_table(notebook, item)
        else:
            (add_diagram if item[0] == "graph" else add_tree)(notebook, *item[1:])
    notebook.select(0)


def export(widget, problem):
    path = filedialog.asksaveasfilename(initialfile="solution.md", defaultextension=".md",
                                        filetypes=[("Markdown", "*.md")])
    if not path:
        return

    def write(items):
        with open(path, "w", encoding="utf-8") as f:
            f.write(to_markdown(problem, items))

    run(widget, solve, (problem,), write)