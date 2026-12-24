import tkinter as tk
from tkinter import ttk
from .export import save_tab
from .show import export
from .library_tab import LibraryTab
from .screenshot_tab import ScreenshotTab
from .syntax_tab import SyntaxTab
from .lexical_tab import LexicalTab
from .derivation_tab import DerivationTab

TABS = [LexicalTab, SyntaxTab, DerivationTab, LibraryTab, ScreenshotTab]  # add new solvers here


def main():
    root = tk.Tk()
    root.title("Compiler Solver")
    root.geometry("950x650")
    book = ttk.Notebook(root)
    save = lambda event=None: save_tab(book.nametowidget(book.select()).results)
    ttk.Button(root, text="Save current tab (Ctrl+S)", command=save).pack(
        side="bottom", anchor="e", padx=8, pady=4)
    root.bind("<Control-s>", save)

    def full():
        problem = book.nametowidget(book.select()).problem()
        if problem:
            export(root, problem)

    ttk.Button(root, text="Export full solution", command=full).pack(side="bottom", anchor="e", padx=8)
    book.pack(fill="both", expand=True)
    for tab in TABS:
        book.add(tab(book), text=tab.title)
    root.mainloop()