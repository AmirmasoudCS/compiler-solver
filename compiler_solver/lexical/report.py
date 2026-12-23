"""Turns a regex into NFA, DFA and minimal DFA tables."""
from ..tables import Table
from .regex_dfa import thompson, subset, minimize, closure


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

    def simulations(self, word):
        """Step tables for the NFA, the DFA and the minimal DFA."""
        show = lambda s: "{" + ", ".join(map(str, sorted(s))) + "}"
        cur = closure(self.edges, [self.start])
        rows = [["start", "", show(cur)]]
        for c in word:
            moved = {b for a, x, b in self.edges if a in cur and x == c}
            cur = closure(self.edges, moved)
            rows.append([c, show(moved), show(cur)])
        rows.append(["end", "", "accept" if self.end in cur else "reject"])
        out = [Table(f"NFA run: {word}", ["Read", "move", "ε-closure"], rows)]
        for name, dfa, start, accept in (
                ("DFA", self.dfa, 0, self.accept),
                ("Min DFA", self.min, self.group[0], self.min_accept)):
            s, rows = start, []
            for i, c in enumerate(word):
                nxt = dfa[s].get(c) if s is not None else None
                rows.append(["-" if s is None else s, word[i:], "-" if nxt is None else nxt])
                s = nxt
            rows.append(["-" if s is None else s, "", "accept" if s in accept else "reject"])
            out.append(Table(f"{name} run: {word}", ["State", "Remaining", "Next"], rows))
        return out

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