"""Turns a grammar (and inputs) into tables."""
from ..tables import Table
from .grammar import END, load, remove_left_recursion, left_factor, first_follow
from . import llk, recursive
from .explain import explain
from .validate import warnings
from .ll1 import build_table, parse, show_prod


class LL1Solver:
    def __init__(self, text, numbered=False):
        original = load(text)
        if not original:
            raise ValueError("The grammar is empty.")
        self.start = next(iter(original))
        self.warnings = warnings(original)
        no_rec = remove_left_recursion(original)
        g = left_factor(no_rec)
        heads = list(original)  # keep E' right after E, as textbooks number them
        order = sorted(g, key=lambda a: (heads.index(a if a in heads else a.rstrip("'")), len(a)))
        self.grammar = g = {a: g[a] for a in order}
        rules = [(a, tuple(p)) for a in g for p in g[a]]
        self.numbers = {r: n for n, r in enumerate(rules, 1)}
        self.numbered = numbered
        self.first, self.follow = first_follow(g, self.start)
        self.table = build_table(g, self.first, self.follow)
        self.is_ll1 = all(len(p) == 1 for p in self.table.values())
        self.steps = [("Original", original), ("No left recursion", no_rec),
                      ("Left factored", g)]

    def tables(self):
        g = self.grammar
        rules = []
        for name, step in self.steps:
            if name == "Left factored":
                step = g
            flat = [(a, p) for a, ps in step.items() for p in ps]
            rules += [[name, n, show_prod(a, p)] for n, (a, p) in enumerate(flat, 1)]
        sets = lambda s: "{ " + ", ".join(sorted(s)) + " }"
        ff = [[a, sets(self.first[a]), sets(self.follow[a])] for a in g]
        terms = list(dict.fromkeys(
            s for ps in g.values() for p in ps for s in p if s not in g)) + [END]

        def cell(a, t):
            if (a, t) in self.table:
                return " / ".join(
                    str(self.numbers[a, tuple(p)]) if self.numbered else show_prod(a, p)
                    for p in self.table[a, t])
            return "sync" if t in self.follow[a] else ""

        note = "" if self.is_ll1 else " (NOT LL(1): conflicts)"
        notes = [Table("Warnings", ["Warning"], [[w] for w in self.warnings])]
        return (notes if self.warnings else []) + [Table("Grammar", ["Step", "No.", "Production"], rules),
                Table("FIRST / FOLLOW", ["Symbol", "FIRST", "FOLLOW"], ff),
                Table("Parse table" + note, ["M"] + terms,
                      [[a] + [cell(a, t) for t in terms] for a in g]),
                Table("Recursive descent" + note, ["Procedures"],
                      [[line] for line in recursive.procedures(g, self.table)]),
                Table("FIRST/FOLLOW steps", ["Set", "Adds", "Because"],
                      explain(g, self.start)),
                Table("LL(k) check", ["Grammar", "Result"], [
                    [name, line]
                    for name, step in (("As typed", self.steps[0][1]), ("Transformed", g))
                    for line in llk.check(step, self.start)])]

    def descent_trace(self, text):
        rows = recursive.trace(self.grammar, self.start, self.table, text.split())
        return Table(f"Calls: {text}", ["Call", "Input", "Action"], rows)

    def trace(self, text):
        rows = parse(self.grammar, self.start, self.table, self.follow, text.split())
        if self.numbered:
            names = {"output " + show_prod(a, p): f"output {n}"
                     for (a, p), n in self.numbers.items()}
            rows = [row[:2] + [names.get(row[2], row[2])] for row in rows]
        return Table(f"Trace: {text}", ["Stack", "Input", "Parser action"], rows)