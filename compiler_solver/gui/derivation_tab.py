import tkinter as tk
from tkinter import ttk, messagebox
from ..tables import Table
from ..syntax.grammar import load
from ..syntax.derivation import parse_trees, derivation
from ..syntax.ambiguity import find_ambiguous, resolve, sentences, MAX_LEN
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
        count = self.show(*found, self.input.get().split())
        if not count:
            messagebox.showinfo("No derivation", "The grammar does not generate this sentence.")
        else:
            self.results.select(0)

    def check(self):
        if not (found := self.grammar()):
            return
        g, start = found
        clear(self.results)
        word = find_ambiguous(g, start)
        if word is None:
            rows = [[f"No ambiguity found up to {MAX_LEN} tokens (not a proof)."]]
        else:
            rows = [[f"AMBIGUOUS. Example: {' '.join(word) or 'ε'}"]]
            new, notes = resolve(g, self.prec.get())
            if new == g:
                rows.append(["No automatic fix for this pattern. Rewrite it by hand."])
            else:
                rows += [[n] for n in notes] + [["New grammar:"]]
                rows += [[f"{a} -> " + " | ".join(" ".join(p) or "ε" for p in ps)]
                         for a, ps in new.items()]
                again = find_ambiguous(new, start)
                same = set(sentences(g, start)) == set(sentences(new, start))
                rows.append(["Recheck: " + ("still ambiguous" if again is not None
                             else "no ambiguity found")
                             + (", same short sentences" if same else ", LANGUAGE DIFFERS")])
        add_table(self.results, Table("Verdict", ["Result"], rows))
        if word is not None:
            self.show(g, start, word)
            self.results.select(0)