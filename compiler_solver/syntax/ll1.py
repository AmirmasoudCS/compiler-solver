"""LL(1) table with sync entries and the stack / input / action trace."""
from .grammar import EPS, END, first_of


def show_prod(a, p):
    return f"{a} -> {' '.join(p) or EPS}"


def build_table(g, first, follow):
    table = {}
    for a, prods in g.items():
        for p in prods:
            f = first_of(p, first)
            look = (f - {EPS}) | (follow[a] if EPS in f else set())
            for t in look:
                table.setdefault((a, t), []).append(p)
    return table


def parse(g, start, table, follow, tokens):
    """Panic mode recovery, as in the Dragon Book."""
    stack, inp, rows, errors = [END, start], tokens + [END], [], 0
    for _ in range(1000):
        top, a = stack[-1], inp[0]
        row = [" ".join(reversed(stack)), " ".join(inp)]  # top on the left, $ on the right
        if top == END and a == END:
            rows.append(row + ["accept" if not errors else f"done, {errors} error(s)"])
            break
        if top == a:
            stack.pop()
            inp.pop(0)
            act = f"match {a}"
        elif (top, a) in table:
            p = table[top, a][0]
            stack.pop()
            stack += reversed(p)
            act = "output " + show_prod(top, p)
        else:
            errors += 1
            if top == END:
                inp.pop(0)
                act = f"error: extra input, skip {a}"
            elif top not in g:
                stack.pop()
                act = f"error: missing {top}, pop it"
            elif a == END or (a in follow[top] and len(stack) > 2):
                stack.pop()
                act = f"error: M[{top}, {a}] = sync, pop {top}"
            else:
                inp.pop(0)
                act = f"error: skip {a}"
        rows.append(row + [act])
    else:
        rows.append(["...", "...", "stopped after 1000 steps (check conflicts)"])
    return rows