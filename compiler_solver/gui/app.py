import tkinter as tk
from tkinter import ttk
from .syntax_tab import SyntaxTab
from .lexical_tab import LexicalTab

TABS = [SyntaxTab, LexicalTab]  # add new solvers here


def main():
    root = tk.Tk()
    root.title("Compiler Solver")
    root.geometry("950x650")
    book = ttk.Notebook(root)
    book.pack(fill="both", expand=True)
    for tab in TABS:
        book.add(tab(book), text=tab.title)
    root.mainloop()