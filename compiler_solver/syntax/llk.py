"""LL(k) test. A grammar is LL(k) when, in every context a nonterminal can
appear in, its productions have disjoint sets of k-token lookaheads."""
from .grammar import END, reaches

MAX_K, CAP = 5, 3000


class TooBig(Exception):
    pass


def join(xs, ys, k):
    out = set()
    for x in xs:
        if len(x) >= k:
            out.add(x[:k])
        else:
            out.update((x + y)[:k] for y in ys)
        if len(out) > CAP:
            raise TooBig
    return frozenset(out)


def first_of(seq, first, k):
    out = frozenset([()])
    for s in seq:
        out = join(out, first[s] if s in first else [(s,)], k)
    return out


def conflict(g, start, k):
    """None if LL(k), else (nonterminal, production, production, lookahead)."""
    first = {a: frozenset() for a in g}
    changed = True
    while changed:
        changed = False
        for a, ps in g.items():
            for p in ps:
                new = first[a] | first_of(p, first, k)
                changed |= new != first[a]
                first[a] = new
    contexts = [(start, frozenset([(END,)]))]
    seen = set(contexts)
    for a, follow in contexts:  # grows while we walk it
        used = {}
        for p in g[a]:
            for w in sorted(join(first_of(p, first, k), follow, k)):
                if w in used:
                    return a, used[w], p, w
                used[w] = p
            for i, s in enumerate(p):
                if s in g:
                    item = (s, join(first_of(p[i + 1:], first, k), follow, k))
                    if item not in seen:
                        if len(seen) > CAP:
                            raise TooBig
                        seen.add(item)
                        contexts.append(item)


def check(g, start):
    """Report lines for one grammar."""
    recursive = [a for a in g if reaches(g, a, a)]
    if recursive:
        return [f"Not LL(1), and not LL(k) for any k: left recursion in {', '.join(recursive)}."]
    show = lambda p: " ".join(p) or "ε"
    lines = []
    for k in range(1, MAX_K + 1):
        try:
            found = conflict(g, start, k)
        except TooBig:
            return lines + [f"Stopped at k = {k}: too many lookaheads."]
        if not found:
            return lines + ["This grammar is LL(1)." if k == 1 else
                            f"This grammar is LL({k}). Minimum k = {k}."]
        a, p, q, w = found
        lines.append(f"Not LL({k}): {a} -> {show(p)}  and  {a} -> {show(q)}  "
                     f"both start with: {' '.join(w)}")
    return lines + [f"Not LL(k) for k up to {MAX_K}. It may be ambiguous."]