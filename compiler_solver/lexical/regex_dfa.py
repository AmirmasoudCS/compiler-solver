"""Regex -> NFA (Thompson) -> DFA (subset construction) -> minimal DFA."""
import re

EPS = "ε"


def expand_definitions(text):
    """'digit=[0-9]; num={digit}+' -> the last regex with names filled in."""
    *defs, regex = [part.strip() for part in text.split(";") if part.strip()] or [""]
    names = {}

    def fill(r):
        for name, value in names.items():
            r = r.replace("{" + name + "}", f"({value})")
        return r

    for d in defs:
        name, value = d.split("=", 1)
        names[name.strip()] = fill(value.strip())
    head, eq, tail = regex.partition("=")
    result = fill(tail.strip() if eq and head.strip().isidentifier() else regex)
    unknown = re.search(r"\{[A-Za-z_]\w*\}", result)
    if unknown:
        raise ValueError(f"{unknown.group()} is used but not defined before this point.")
    if not result:
        raise ValueError("Type a regular expression.")
    return result


def thompson(regex):
    """Operators: | * + ? ( ) , backslash escapes, ε is the empty string."""
    regex = expand_definitions(regex)
    edges, pos, count = [], 0, 0

    def state():
        nonlocal count
        count += 1
        return count - 1

    def peek():
        return regex[pos] if pos < len(regex) else None

    def take():
        nonlocal pos
        if pos >= len(regex):
            raise ValueError("The expression ends too early.")
        pos += 1
        return regex[pos - 1]

    def link(a, b, c=EPS):
        edges.append((a, c, b))

    def union():
        s, e = concat()
        while peek() == "|":
            take()
            s2, e2 = concat()
            a, b = state(), state()
            for x, y in ((a, s), (a, s2), (e, b), (e2, b)):
                link(x, y)
            s, e = a, b
        return s, e

    def concat():
        s = e = state()
        while peek() not in (None, "|", ")"):
            s2, e2 = repeat()
            link(e, s2)
            e = e2
        return s, e

    def repeat():
        s, e = atom()
        while peek() in ("*", "+", "?"):
            op, a, b = take(), state(), state()
            link(a, s)
            link(e, b)
            if op != "?":
                link(e, s)
            if op != "+":
                link(a, b)
            s, e = a, b
        return s, e

    def atom():
        c = take()
        if c == "(":
            pair = union()
            assert peek() == ")", "missing )"
            take()
            return pair
        assert c not in "*+?", f"nothing before {c}"
        if c == "\\":
            c = take()
        a, b = state(), state()
        if c == "[" and regex[pos - 2:pos - 1] != "\\":
            chars = []
            while peek() not in ("]", None):
                first = last = take()
                if peek() == "-" and regex[pos + 1:pos + 2] not in ("]", ""):
                    take()
                    last = take()
                chars += map(chr, range(ord(first), ord(last) + 1))
            assert peek() == "]" and chars, "bad [ ] class"
            take()
            for ch in dict.fromkeys(chars):
                link(a, b, ch)
        else:
            link(a, b, c)
        return a, b

    start, end = union()
    assert pos == len(regex), "unexpected )"
    return edges, start, end


def closure(edges, states):
    out, todo = set(states), list(states)
    while todo:
        s = todo.pop()
        for a, c, b in edges:
            if a == s and c == EPS and b not in out:
                out.add(b)
                todo.append(b)
    return frozenset(out)


def subset(edges, start, end):
    alphabet = sorted({c for _, c, _ in edges if c != EPS})
    sets, table = [closure(edges, [start])], []
    for s in sets:  # the list grows while we walk it
        row = {}
        for c in alphabet:
            t = closure(edges, [b for a, x, b in edges if a in s and x == c])
            if t:
                if t not in sets:
                    sets.append(t)
                row[c] = sets.index(t)
        table.append(row)
    accept = {i for i, s in enumerate(sets) if end in s}
    return alphabet, sets, table, accept


def minimize(alphabet, table, accept):
    group = [int(i in accept) for i in range(len(table))]
    while True:
        keys = [(group[i], tuple(group[r[c]] if c in r else -1 for c in alphabet))
                for i, r in enumerate(table)]
        ids = list(dict.fromkeys(keys))
        new = [ids.index(k) for k in keys]
        done = len(set(new)) == len(set(group))
        group = new
        if done:
            break
    mtable = [None] * len(ids)
    for i, r in enumerate(table):
        mtable[group[i]] = {c: group[t] for c, t in r.items()}
    return mtable, {group[i] for i in accept}, group