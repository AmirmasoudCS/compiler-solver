"""Why each symbol is in FIRST and FOLLOW, in the order it was added."""
from .grammar import EPS, END, first_of


def explain(g, start):
    first = {a: set() for a in g}
    follow = {a: set() for a in g}
    rows = []

    def add(sets, kind, a, items, reason):
        new = sorted(items - sets[a])
        if new:
            sets[a] |= items
            rows.append([f"{kind}({a})", ", ".join(new), reason])
            return True
        return False

    rule = lambda a, p: f"{a} -> {' '.join(p) or EPS}"
    changed = True
    while changed:
        changed = False
        for a, ps in g.items():
            for p in ps:
                why = "empty production" if not p else f"FIRST of the right side of {rule(a, p)}"
                changed |= add(first, "FIRST", a, first_of(p, first), why)
    add(follow, "FOLLOW", start, {END}, "start symbol")
    changed = True
    while changed:
        changed = False
        for a, ps in g.items():
            for p in ps:
                for i, b in enumerate(p):
                    if b not in g:
                        continue
                    beta = p[i + 1:]
                    rest = first_of(beta, first)
                    if beta:
                        changed |= add(follow, "FOLLOW", b, rest - {EPS},
                                       f"FIRST({' '.join(beta)}) in {rule(a, p)}")
                    if EPS in rest:
                        why = f"{' '.join(beta)} can be empty" if beta else f"{b} is last"
                        changed |= add(follow, "FOLLOW", b, set(follow[a]),
                                       f"FOLLOW({a}), since {why} in {rule(a, p)}")
    return rows