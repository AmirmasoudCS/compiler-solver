"""Parse trees and leftmost / rightmost derivations.
A tree is (symbol, children); children is None for a terminal."""
from functools import lru_cache


def min_lengths(g):
    low = {a: float("inf") for a in g}
    for _ in g:
        for a, ps in g.items():
            low[a] = min(sum(low.get(s, 1) for s in p) for p in ps)
    return low


def parse_trees(g, start, tokens, limit=2):
    """Up to `limit` different trees for the token list."""
    tokens, low = tuple(tokens), min_lengths(g)

    @lru_cache(maxsize=None)
    def node(sym, i, j, active):
        if sym not in g:
            return [(sym, None)] if j == i + 1 and tokens[i] == sym else []
        if sym in active:  # same symbol, same span: a cycle
            return []
        out = []
        for p in g[sym]:
            for kids in seq(tuple(p), i, j, i, j, active | {sym}):
                out.append((sym, kids))
                if len(out) == limit:
                    return out
        return out

    def seq(p, i, j, lo, hi, active):
        if not p:
            return [()] if i == j else []
        rest = sum(low.get(s, 1) for s in p[1:])
        out = []
        for m in range(i + low.get(p[0], 1) if low.get(p[0], 1) <= j - i else j + 1,
                       int(j - rest) + 1 if rest <= j - i else i):
            same = (i, m) == (lo, hi)
            for head in node(p[0], i, m, active if same else frozenset()):
                for tail in seq(p[1:], m, j, lo, hi, active):
                    out.append((head,) + tail)
                    if len(out) >= limit:
                        return out
        return out

    return node(start, 0, len(tokens), frozenset())


def derivation(tree, rightmost=False):
    """List of (sentential form, production used next)."""
    form, steps = [tree], []
    while True:
        open_at = [i for i, (_, kids) in enumerate(form) if kids is not None]
        text = " ".join(s for s, _ in form) or "ε"
        if not open_at:
            return steps + [(text, "")]
        i = open_at[-1 if rightmost else 0]
        sym, kids = form[i]
        steps.append((text, f"{sym} -> {' '.join(s for s, _ in kids) or 'ε'}"))
        form[i:i + 1] = kids