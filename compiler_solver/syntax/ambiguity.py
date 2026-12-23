"""Ambiguity search and the textbook rewrites. No algorithm can decide
ambiguity in general, so we only test sentences up to a length limit."""
from .derivation import parse_trees

MAX_LEN, CAP = 9, 4000


def sentences(g, start, max_len=MAX_LEN):
    found = {a: set() for a in g}
    changed = True
    while changed:
        changed = False
        for a, ps in g.items():
            for p in ps:
                partial = {()}
                for s in p:
                    options = found[s] if s in g else {(s,)}
                    partial = {x + y for x in partial for y in options
                               if len(x) + len(y) <= max_len}
                    partial = set(sorted(partial, key=lambda t: (len(t), t))[:CAP])
                new = partial - found[a]
                if new and len(found[a]) < CAP:
                    found[a] |= new
                    changed = True
    return sorted(found[start], key=lambda t: (len(t), t))


def find_ambiguous(g, start):
    """Shortest sentence with two parse trees, or None."""
    for a, ps in g.items():  # duplicates and A -> A give extra trees
        if [a] in ps or len({tuple(p) for p in ps}) < len(ps):
            clean = dedupe(g)
            words = sentences(clean, start)
            return list(words[0]) if words else []
    for words in sentences(g, start):
        if len(parse_trees(g, start, words)) > 1:
            return list(words)
    return None


def dedupe(g):
    return {a: [list(p) for p in dict.fromkeys(map(tuple, ps)) if list(p) != [a]]
            for a, ps in g.items()}


def fresh(g, base):
    i = 1
    while f"{base}{i}" in g:
        i += 1
    return f"{base}{i}"


DEFAULT_LEVELS = [["or", "||"], ["and", "&&"], ["==", "!="], ["<", ">", "<=", ">="],
                  ["+", "-"], ["*", "/", "%"], ["^", "**"]]


def operators(g, a, precedence):
    """E -> E op E | ...  becomes one nonterminal per precedence level."""
    binary = [p[1] for p in g[a] if len(p) == 3 and p[0] == a == p[2] and p[1] not in g]
    if not binary:
        return None
    unary = [p[0] for p in g[a] if len(p) == 2 and p[1] == a and p[0] not in g]
    atoms = [p for p in g[a] if not (len(p) == 3 and p[0] == a == p[2] and p[1] in binary)
             and not (len(p) == 2 and p[1] == a and p[0] in unary)]
    if not atoms or any(p and a in (p[0], p[-1]) for p in atoms):
        return None
    levels, right = [], {"^", "**", "="}
    if precedence.strip():  # "+ - ; * / ; ^:right"
        for part in precedence.split(";"):
            part = part.strip()
            ops = part.replace(":right", "").split()
            if part.endswith(":right"):
                right |= set(ops)
            levels.append([o for o in ops if o in binary])
    else:
        levels = [[o for o in lv if o in binary] for lv in DEFAULT_LEVELS]
    known = {o for lv in levels for o in lv}
    levels = [[o] for o in binary if o not in known] + [lv for lv in levels if lv]
    new, cur, out = dict(g), a, {}
    for ops in levels:
        nxt = fresh(new, a)
        new[nxt] = []
        out[cur] = [([nxt, o, cur] if o in right else [cur, o, nxt]) for o in ops] + [[nxt]]
        cur = nxt
    out[cur] = [[u, cur] for u in unary] + atoms
    note = "Operator precedence and associativity. Assumed, lowest first: " + " ; ".join(
        " ".join(o + (" (right)" if o in right else " (left)") for o in lv) for lv in levels)
    if unary:
        note += "; unary " + " ".join(unary) + " binds tightest"
    return out, note


def dangling_else(g, a):
    for short in g[a]:
        for long in g[a]:
            if (short[-1:] == [a] and len(long) == len(short) + 2
                    and long[:len(short)] == short and long[-1] == a):
                els, head = long[-2], short[:-1]
                m = fresh(g, a + "_matched")
                o = fresh(g, a + "_open")
                others = [p for p in g[a] if p not in (short, long)]
                if any(a in p for p in others) or a in head:
                    return None
                return ({a: [[m], [o]], m: [head + [m, els, m]] + others,
                         o: [short, head + [m, els, o]]},
                        f"Dangling else: match each '{els}' with the closest unmatched one.")


def repetition(g, a):
    if [a, a] not in g[a]:
        return None
    item = fresh(g, a)
    others = [p for p in g[a] if p != [a, a]]
    if any(a in (p[:1] + p[-1:]) for p in others) or [] in others:
        return None
    return ({a: [[item, a], [item]], item: others},
            f"{a} -> {a} {a} can group either way: make it right recursive.")


def resolve(g, precedence=""):
    """Return (new grammar, list of explanations)."""
    new, notes = dedupe(g), []
    if new != g:
        notes.append("Removed duplicate and A -> A productions.")
    for a in list(new):
        result = (operators(new, a, precedence) or dangling_else(new, a)
                  or repetition(new, a))
        if result:
            new.update(result[0])
            notes.append(result[1])
    return new, notes