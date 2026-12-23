"""Turns a regex into NFA, DFA and minimal DFA tables."""
from ..tables import Table
from .regex_dfa import thompson, subset, minimize


class RegexSolver:
    def __init__(self, regex):
        self.edges, self.start, self.end = thompson(regex)
        self.alphabet, self.sets, self.dfa, self.accept = subset(
            self.edges, self.start, self.end)
        self.min, self.min_accept, self.group = minimize(
            self.alphabet, self.dfa, self.accept)

    def _dfa_table(self, title, rows, start, accept, contains):
        body = [[("->" if i == start else "") + ("*" if i in accept else "") + f" {i}",
                 contains[i]] + [r.get(c, "-") for c in self.alphabet]
                for i, r in enumerate(rows)]
        return Table(title, ["State", "Contains"] + self.alphabet, body)

    def tables(self):
        members = [str([i for i, x in enumerate(self.group) if x == g])
                   for g in range(len(self.min))]
        return [
            Table(f"NFA (start {self.start}, accept {self.end})",
                  ["From", "Symbol", "To"], [list(e) for e in sorted(self.edges)]),
            self._dfa_table("DFA", self.dfa, 0, self.accept,
                            [str(sorted(s)) for s in self.sets]),
            self._dfa_table("Minimized DFA", self.min, self.group[0],
                            self.min_accept, members)]

    def graphs(self):
        """(title, edges, start, accepting states) for each automaton."""
        edges = lambda rows: [(i, c, t) for i, r in enumerate(rows) for c, t in r.items()]
        return [("NFA diagram", self.edges, self.start, {self.end}),
                ("DFA diagram", edges(self.dfa), 0, self.accept),
                ("Min DFA diagram", edges(self.min), self.group[0], self.min_accept)]

    def accepts(self, word):
        s = self.group[0]
        for c in word:
            s = self.min[s].get(c) if s is not None else None
        return s in self.min_accept