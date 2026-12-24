"""One place that solves a whole problem, and writes it out as Markdown.
A problem is a dict: kind, title, text (grammar or regex), input (optional).
A solution is a list of Tables, ("graph", ...) and ("tree", title, tree)."""
from .tables import Table
from .lexical.report import RegexSolver
from .syntax.report import LL1Solver
from .syntax.grammar import load, expand
from .syntax.derivation import parse_trees, derivation
from .syntax.analysis import analyse
from .syntax.validate import warnings

KINDS = {"regex": "Regex to DFA", "ll1": "LL(1) parsing",
         "derivation": "Derivations", "ambiguity": "Ambiguity"}


def tree_items(g, start, tokens):
    items = []
    for n, tree in enumerate(parse_trees(g, start, tokens), 1):
        for name, right in (("Leftmost", False), ("Rightmost", True)):
            items.append(Table(f"{name} {n}", ["Sentential form", "Apply"],
                               derivation(tree, right)))
        items.append(("tree", f"Tree {n}", tree))
    return items


def solve(problem):
    kind, text, word = problem["kind"], problem["text"], problem.get("input", "")
    if kind == "regex":
        s = RegexSolver(text.strip())
        return (s.tables() + s.steps() + [("graph", *g) for g in s.graphs()]
                + s.simulations(word))
    if kind == "ll1":
        s = LL1Solver(text)
        return s.tables() + ([s.descent_trace(word), s.trace(word)] if word else [])
    g = load(text)
    start = next(iter(g))
    found = warnings(g)
    notes = [Table("Warnings", ["Warning"], [[w] for w in found])] if found else []
    if kind == "derivation":
        tokens = word.split()
        compact = expand(text) != text.replace("→", "->")
        if compact and len(tokens) == 1 and tokens[0] != "id":
            tokens = list(tokens[0])
        items = tree_items(g, start, tokens)
        return notes + (items or [Table("Result", ["Result"], [["The grammar does not generate this."]])])
    report, example = analyse(g, start, word)  # input = precedence
    items = [Table("Verdict", ["Analysis"], [[line] for line in report])]
    return notes + items + (tree_items(g, start, example) if example is not None else [])


def md_table(t):
    row = lambda r: "| " + " | ".join(str(v).replace("|", "\\|") for v in r) + " |"
    return "\n".join([row(t.header), row(["---"] * len(t.header))] + [row(r) for r in t.rows])


def mermaid(edges, start, accept):
    lines = ["```mermaid", "stateDiagram-v2", "    direction LR", f"    [*] --> s{start}"]
    lines += [f"    s{a} --> s{b} : {c}" for a, c, b in edges]
    lines += [f"    s{a} --> [*]" for a in sorted(accept)]
    return "\n".join(lines + ["```"])


def text_tree(node, depth=0):
    sym, kids = node
    lines = ["    " * depth + sym]
    if kids == ():
        lines.append("    " * (depth + 1) + "ε")
    for k in kids or ():
        lines += text_tree(k, depth + 1)
    return lines


def to_markdown(problem, items):
    out = [f"# {problem['title']}", f"**Type:** {KINDS[problem['kind']]}",
           "```\n" + problem["text"].strip() + "\n```"]
    if problem.get("input"):
        out.append(f"**Input:** `{problem['input']}`")
    for item in items:
        if isinstance(item, Table):
            out += [f"## {item.title}", md_table(item)]
        elif item[0] == "graph":
            out += [f"## {item[1]}", mermaid(*item[2:])]
        else:
            out += [f"## {item[1]}", "```\n" + "\n".join(text_tree(item[2])) + "\n```"]
    return "\n\n".join(out) + "\n"