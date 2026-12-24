"""Guess a regular language from the short sentences of a grammar, then
build a regex and an unambiguous grammar from the guessed DFA."""
from .ambiguity import sentences


def pumped(g, start, times=12):
    """Longer sentences made by repeating each self-embedding A =>+ x A y."""
    word = {}  # one shortest sentence per nonterminal
    for _ in g:
        for a, ps in g.items():
            for p in ps:
                if all(s in word or s not in g for s in p):
                    w = [t for s in p for t in word.get(s, [s])]
                    if a not in word or len(w) < len(word[a]):
                        word[a] = w
    flat = lambda seq: [t for s in seq for t in word.get(s, [s])]

    def contexts(a):
        """(B, x, y) such that a =>+ x B y."""
        todo, seen = [(a, [], [])], set()
        for b, x, y in todo:
            for p in g[b]:
                if not all(s in word or s not in g for s in p):
                    continue
                for i, s in enumerate(p):
                    if s in g:
                        new = (s, x + flat(p[:i]), flat(p[i + 1:]) + y)
                        yield new
                        if s not in seen:
                            seen.add(s)
                            todo.append(new)

    outer = {start: ([], [])}
    for b, x, y in contexts(start):
        outer.setdefault(b, (x, y))
    for a, (u, v) in outer.items():
        if a in word:
            for b, x, y in contexts(a):
                if b == a:
                    yield tuple(u + x * times + word[a] + y * times + v)


def guess_dfa(g, start, max_states=8):
    """(alphabet, table, accepting states, tested length) or None."""
    for n in (12, 10, 8):
        words = sentences(g, start, n)
        if words is None:
            continue
        lang = set(words)
        alphabet = sorted({s for w in lang for s in w})
        k = n // 2
        ends = [()]
        for w in ends:  # every suffix up to k tokens
            if len(w) < k:
                ends += [w + (c,) for c in alphabet]
            if len(ends) > 4000:
                return None
        signature = lambda p: tuple(p + e in lang for e in ends)
        prefixes, seen, table = [()], {signature(()): 0}, []
        for p in prefixes:  # grows while we walk it
            row = {}
            for c in alphabet:
                q = p + (c,)
                sig = signature(q)
                if not any(sig):
                    continue  # dead state
                if sig not in seen:
                    if len(seen) >= max_states or len(q) + k > n:
                        return None
                    seen[sig] = len(prefixes)
                    prefixes.append(q)
                row[c] = seen[sig]
            table.append(row)
        accept = {i for i, p in enumerate(prefixes) if p in lang}

        def accepts(w):
            s = 0
            for c in w:
                s = table[s].get(c)
                if s is None:
                    return False
            return s in accept

        # the DFA must produce exactly the sentences of the grammar
        level, produced = [((), 0)], set()
        for _ in range(n + 1):
            produced |= {w for w, s in level if s in accept}
            level = [(w + (c,), t) for w, s in level for c, t in table[s].items()]
            if len(level) > 50000:
                return None
        if produced == lang and all(map(accepts, pumped(g, start))):
            return alphabet, table, accept, n
        return None


def to_grammar(table, accept):
    names = ["S"] + [f"A{i}" for i in range(1, len(table))]
    return {names[i]: [[c, names[t]] for c, t in row.items()] + ([[]] if i in accept else [])
            for i, row in enumerate(table)}


def to_regex(table, accept):
    """State elimination. None means no path, '' means ε."""
    def alt(a, b):
        if a is None or b is None:
            return b if a is None else a
        if a == b:
            return a
        if "" in (a, b):
            other = a or b
            return other if other.endswith("*") else f"({other})?"
        return f"{a}|{b}"

    def wrap(r):
        depth = 0
        for ch in r:
            depth += (ch == "(") - (ch == ")")
            if ch == "|" and depth == 0:
                return f"({r})"
        return r

    edges = {("in", 0): ""}
    for i, row in enumerate(table):
        for c, t in row.items():
            c = "\\" + c if c in "|*+?()\\" else c
            edges[i, t] = alt(edges.get((i, t)), c)
        if i in accept:
            edges[i, "out"] = ""
    for s in reversed(range(len(table))):
        loop = edges.pop((s, s), "")
        if loop:
            loop = (loop if len(loop) == 1 else f"({loop})") + "*"
        into = [(a, r) for (a, b), r in edges.items() if b == s]
        outof = [(b, r) for (a, b), r in edges.items() if a == s]
        edges = {key: r for key, r in edges.items() if s not in key}
        for a, x in into:
            for b, y in outof:
                edges[a, b] = alt(edges.get((a, b)), wrap(x) + loop + wrap(y))
    return edges.get(("in", "out")) or "ε"