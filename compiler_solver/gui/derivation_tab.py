import tkinter as tk
from tkinter import ttk
from ..solution import solve
from .background import run
from .show import show
from .widgets import entry_row


class DerivationTab(ttk.Frame):
    title = "Derivations and ambiguity"

    def __init__(self, parent):
        super().__init__(parent, padding=8)
        ttk.Label(self, text="Grammar").pack(anchor="w")
        self.text = tk.Text(self, height=5, undo=True)
        self.text.insert("1.0", "E -> E + E | E * E | ( E ) | id")
        self.text.pack(fill="x")
        self.input = entry_row(self, "Sentence", "Derive", self.derive)
        self.input.insert(0, "id + id * id")
        self.prec = entry_row(self, "Precedence, lowest first (optional, e.g.  + - ; * / ; ^:right)",
                              "Check ambiguity", self.check)
        self.results = ttk.Notebook(self)
        self.results.pack(fill="both", expand=True)

    def derive(self):
        run(self, solve, (self.problem(),), lambda items: show(self.results, items))

    def problem(self, kind="derivation"):
        word = self.input.get() if kind == "derivation" else self.prec.get()
        return {"kind": kind, "title": kind.title(), "text": self.text.get("1.0", "end"),
                "input": word}

    def check(self):
        run(self, solve, (self.problem("ambiguity"),), lambda items: show(self.results, items))