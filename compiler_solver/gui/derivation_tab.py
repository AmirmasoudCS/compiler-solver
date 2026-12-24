import tkinter as tk
from tkinter import ttk, messagebox
from ..tables import Table
from ..syntax.grammar import load, expand
from ..syntax.derivation import parse_trees, derivation
from ..solution import solve
from .background import run
from .show import show
from .widgets import add_table, clear, entry_row
from .tree import add_tree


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

    def grammar(self):
        try:
            g = load(self.text.get("1.0", "end"))
            return g, next(iter(g))
        except Exception as e:
            messagebox.showerror("Bad grammar", f"Write rules as  A -> x y | z\n\n{e}")

    def show(self, g, start, tokens):
        trees = parse_trees(g, start, tokens)
        for n, tree in enumerate(trees, 1):
            for name, right in (("Leftmost", False), ("Rightmost", True)):
                add_table(self.results, Table(f"{name} {n}", ["Sentential form", "Apply"],
                                              derivation(tree, right)))
            add_tree(self.results, f"Tree {n}", tree)
        return len(trees)

    def derive(self):
        if not (found := self.grammar()):
            return
        clear(self.results)
        g, start = found
        tokens = self.input.get().split()
        raw = self.text.get("1.0", "end")
        if expand(raw) != raw.replace("→", "->") and len(tokens) == 1:  # compact notation
            terms = {x for ps in g.values() for p in ps for x in p if x not in g}
            if tokens[0] not in terms:
                tokens = list(tokens[0])
        count = self.show(g, start, tokens)
        if not count:
            messagebox.showinfo("No derivation", "The grammar does not generate this sentence.")
        else:
            self.results.select(0)

    def problem(self, kind="derivation"):
        word = self.input.get() if kind == "derivation" else self.prec.get()
        return {"kind": kind, "title": kind.title(), "text": self.text.get("1.0", "end"),
                "input": word}

    def check(self):
        run(self, solve, (self.problem("ambiguity"),), lambda items: show(self.results, items))