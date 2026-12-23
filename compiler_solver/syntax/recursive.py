"""Predictive recursive descent: pseudocode and a call trace."""
from .grammar import END


def procedures(g, table):
    start = next(iter(g))
    lines = ["main():", "    lookahead = nexttoken()", f"    {start}()",
             f"    if lookahead != '{END}':", "        error()", "",
             "match(t):", "    if lookahead == t:", "        lookahead = nexttoken()",
             "    else:", "        error()", ""]
    for a, prods in g.items():
        lines.append(f"{a}():")
        word = "if"
        for p in prods:
            look = [t for (n, t), ps in table.items() if n == a and p in ps]
            pad = "    "
            if len(prods) > 1:
                lines.append(f"    {word} lookahead in {{ {', '.join(sorted(look))} }}:")
                word, pad = "else if", "        "
            lines += [pad + (f"{s}()" if s in g else f"match('{s}')") for s in p]
            if not p:
                lines.append(pad + "return        // ε")
        if len(prods) > 1:
            lines += ["    else:", "        error()"]
        lines.append("")
    return lines


def trace(g, start, table, tokens):
    """Rows of (call, remaining input, action). Stops at the first error."""
    inp, rows = tokens + [END], []

    def log(depth, name, action):
        rows.append(["    " * depth + name, " ".join(inp), action])

    def call(a, depth):
        if depth > 200:
            log(0, a, "stopped: endless recursion (grammar is not LL(1))")
            return False
        if (a, inp[0]) not in table:
            log(depth, f"{a}()", f"error: unexpected {inp[0]}")
            return False
        p = table[a, inp[0]][0]
        log(depth, f"{a}()", f"use {a} -> {' '.join(p) or 'ε'}")
        for s in p:
            if s in g:
                if not call(s, depth + 1):
                    return False
            elif inp[0] == s:
                log(depth + 1, f"match('{s}')", "matched")
                inp.pop(0)
            else:
                log(depth + 1, f"match('{s}')", f"error: expected {s}, found {inp[0]}")
                return False
        return True

    if call(start, 0):
        log(0, "end", "accept" if inp == [END] else "error: extra input")
    return rows