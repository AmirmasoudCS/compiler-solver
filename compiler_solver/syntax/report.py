"""Turns a grammar (and inputs) into tables."""
from ..tables import Table
from .grammar import END, load, remove_left_recursion, left_factor, first_follow
from . import recursive
from .ll1 import build_table, parse, show_prod


class LL1Solver:
    def __init__(self, text):
        original = load(text)
        if not original:
            raise ValueError("The grammar is empty.")
        self.start = next(iter(original))
        no_rec = remove_left_recursion(original)
        self.grammar = g = left_factor(no_rec)
        self.first, self.follow = first_follow(g, self.start)
        self.table = build_table(g, self.first, self.follow)
        self.is_ll1 = all(len(p) == 1 for p in self.table.values())
        self.steps = [("Original", original), ("No left recursion", no_rec),
                      ("Left factored", g)]

    def tables(self):
        g = self.grammar
        rules = [[name, a, " | ".join(" ".join(p) or "ε" for p in ps)]
                 for name, step in self.steps for a, ps in step.items()]
        sets = lambda s: "{ " + ", ".join(sorted(s)) + " }"
        ff = [[a, sets(self.first[a]), sets(self.follow[a])] for a in g]
        terms = list(dict.fromkeys(
            s for ps in g.values() for p in ps for s in p if s not in g)) + [END]

        def cell(a, t):
            if (a, t) in self.table:
                return " / ".join(show_prod(a, p) for p in self.table[a, t])
            return "sync" if t in self.follow[a] else ""

        note = "" if self.is_ll1 else " (NOT LL(1): conflicts)"
        return [Table("Grammar", ["Step", "Head", "Productions"], rules),
                Table("FIRST / FOLLOW", ["Symbol", "FIRST", "FOLLOW"], ff),
                Table("Parse table" + note, ["M"] + terms,
                      [[a] + [cell(a, t) for t in terms] for a in g]),
                Table("Recursive descent" + note, ["Procedures"],
                      [[line] for line in recursive.procedures(g, self.table)])]

    def descent_trace(self, text):
        rows = recursive.trace(self.grammar, self.start, self.table, text.split())
        return Table(f"Calls: {text}", ["Call", "Input", "Action"], rows)

    def trace(self, text):
        rows = parse(self.grammar, self.start, self.table, self.follow, text.split())
        return Table(f"Trace: {text}", ["Stack", "Input", "Parser action"], rows)