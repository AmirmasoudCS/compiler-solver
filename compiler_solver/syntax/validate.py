"""Readable errors and warnings for a grammar typed by hand."""
import re


def check_lines(text):
    rules = 0
    for n, line in enumerate(text.replace("→", "->").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.count("->") != 1:
            raise ValueError(f"Line {n}: write exactly one '->', as in  A -> x y | z\n{line}")
        head, body = line.split("->")
        if len(head.split()) != 1:
            raise ValueError(f"Line {n}: the left side must be one nonterminal.\n{line}")
        if not all(alt.strip() for alt in body.split("|")):
            raise ValueError(f"Line {n}: empty alternative. Write ε or eps for empty.\n{line}")
        rules += 1
    if not rules:
        raise ValueError("The grammar is empty.")


def warnings(g):
    start = next(iter(g))
    productive, reach, todo = set(), {start}, [start]
    for _ in g:
        productive |= {a for a, ps in g.items()
                       if any(all(s in productive or s not in g for s in p) for p in ps)}
    if start not in productive:
        raise ValueError(f"'{start}' can never produce a finished string. "
                         "Add a rule that ends the recursion.")
    for a in todo:
        for p in g[a]:
            for s in p:
                if s in g and s not in reach:
                    reach.add(s)
                    todo.append(s)
    used = dict.fromkeys(s for ps in g.values() for p in ps for s in p if s not in g)
    out = [f"'{s}' has no rule, so it is treated as a terminal."
           for s in used if re.fullmatch(r"[A-Z][A-Za-z_]*'*", s)]
    out += [f"'{a}' cannot be reached from '{start}'." for a in g if a not in reach]
    out += [f"'{a}' never produces a finished string." for a in g if a not in productive]
    return out