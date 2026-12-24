"""Grammar reading, left recursion removal, left factoring, FIRST and FOLLOW."""
import re
from .validate import check_lines

EPS, END = "ε", "$"


def expand(text):
    """Add spaces to compact rules like S -> aSbS. `id` stays one token."""
    text = text.replace("→", "->")
    rules = [l.split("->", 1) for l in text.splitlines()
             if "->" in l and not l.startswith("#")]
    heads = {h.strip() for h, _ in rules}
    words = [w for _, body in rules for w in body.replace("|", " ").split()]
    compact = all(re.fullmatch(r"[A-Z]'*", h) for h in heads) and any(
        len(w.rstrip("'")) > 1 and any(c in heads for c in w) for w in words)
    if not compact:
        return text
    split = lambda alt: " ".join(re.findall(r"eps|id|[A-Z]'*|\S", alt))
    return "\n".join(f"{h.strip()} -> " + " | ".join(map(split, b.split("|")))
                     for h, b in rules)


def load(text):
    """Lines like  E -> E + T | T  (symbols separated by spaces)."""
    g = {}
    check_lines(text)
    text = expand(text)
    for line in text.replace("→", "->").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        head, body = line.split("->", 1)
        for alt in body.split("|"):
            prod = [s for s in alt.split() if s not in (EPS, "eps")]
            g.setdefault(head.strip(), []).append(prod)
    return g


def fresh(g, a):
    while a in g:
        a += "'"
    return a


def reaches(g, start, target):
    """Can `start` derive a string that begins with `target`?"""
    seen, todo = set(), [start]
    while todo:
        for p in g.get(todo.pop(), []):
            if p and p[0] == target:
                return True
            if p and p[0] in g and p[0] not in seen:
                seen.add(p[0])
                todo.append(p[0])
    return False


def remove_left_recursion(g):
    g = {a: list(ps) for a, ps in g.items()}
    order = list(g)
    for i, a in enumerate(order):
        for b in order[:i]:  # indirect recursion
            if reaches(g, b, a):
                g[a] = [q for p in g[a] for q in
                        ([d + p[1:] for d in g[b]] if p[:1] == [b] else [p])]
        rec = [p[1:] for p in g[a] if p[:1] == [a]]
        if rec:
            new = fresh(g, a)
            g[a] = [p + [new] for p in g[a] if p[:1] != [a]]
            g[new] = [p + [new] for p in rec if p] + [[]]
    return g


def left_factor(g):
    g = {a: list(ps) for a, ps in g.items()}
    todo = list(g)
    while todo:
        a = todo.pop(0)
        for first in [p[0] for p in g[a] if p]:
            group = [p for p in g[a] if p[:1] == [first]]
            if len(group) < 2:
                continue
            n = 1
            while all(len(p) > n for p in group) and len({p[n] for p in group}) == 1:
                n += 1
            new = fresh(g, a)
            g[new] = [p[n:] for p in group]
            g[a] = [p for p in g[a] if p not in group] + [group[0][:n] + [new]]
            todo += [a, new]
            break
    return g


def first_of(seq, first):
    out = set()
    for s in seq:
        f = first.get(s, {s})
        out |= f - {EPS}
        if EPS not in f:
            return out
    return out | {EPS}


def first_follow(g, start):
    first = {a: set() for a in g}
    follow = {a: set() for a in g}
    follow[start].add(END)
    changed = True
    while changed:
        changed = False
        for a, prods in g.items():
            for p in prods:
                new = first_of(p, first) - first[a]
                first[a] |= new
                changed |= bool(new)
                for i, s in enumerate(p):
                    if s in g:
                        rest = first_of(p[i + 1:], first)
                        add = rest - {EPS}
                        if EPS in rest:
                            add |= follow[a]
                        changed |= bool(add - follow[s])
                        follow[s] |= add
    return first, follow