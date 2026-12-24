"""The ambiguity report: detect, try each method, recheck."""
from .grammar import remove_left_recursion, left_factor, reaches
from .ambiguity import (search, find_cycle, find_ambiguous, dedupe, resolve,
                        sentences)
from .regular import guess_dfa, to_grammar, to_regex


def lines(g):
    return [f"    {a} -> " + " | ".join(" ".join(p) or "ε" for p in ps) for a, ps in g.items()]


def analyse(g, start, precedence=""):
    """Return (report lines, example sentence or None)."""
    clean = dedupe(g)
    cycle = find_cycle(clean, start)
    word = find_ambiguous(g, start)
    out = []
    if word is None:
        out.append(f"1. No ambiguity found up to {search(g, start)[1]} tokens (not a proof).")
    else:
        out.append(f"1. AMBIGUOUS. Example: {' '.join(word) or 'ε'}")
    out.append(f"2. Cycle: {cycle} =>+ {cycle}" if cycle else "2. No cycles.")

    def verdict(new):
        return "still ambiguous" if find_ambiguous(new, start) is not None else "no ambiguity found"

    current = clean
    recursive = [a for a in clean if reaches(clean, a, a)]
    if not recursive:
        out.append("3. No left recursion.")
    elif cycle:
        out.append("3. Left recursion found, not removed because of the cycle.")
    else:
        current = remove_left_recursion(clean)
        out += [f"3. Left recursion in {', '.join(recursive)}. Removed ({verdict(current)}):"]
        out += lines(current)
    factored = left_factor(current)
    if factored == current:
        out.append("4. Nothing to left factor.")
    else:
        out.append(f"4. Left factored ({verdict(factored)}):")
        out += lines(factored)
    if word is None:
        return out, None

    new, notes = resolve(g, precedence)
    fixed = new != g and find_ambiguous(new, start) is None
    before = sentences(g, start)
    if new == g:
        out.append("5. No known pattern (operators, dangling else, S -> S S).")
    else:
        same = before is not None and before == sentences(new, start)
        out.append("5. Pattern rewrite: " + " ".join(notes))
        out += lines(new)
        out.append(f"    Recheck: {verdict(new)}" +
                   (", same short sentences" if same else ", sentences NOT confirmed equal"))
        fixed = fixed and same

    found = guess_dfa(g, start)
    if found:
        _, table, accept, n = found
        out.append(f"6. Looks regular (checked up to {n} tokens). Regex: {to_regex(table, accept)}")
        out.append("    Unambiguous grammar built from its DFA:")
        out += lines(to_grammar(table, accept))
    else:
        out.append("6. No small regular expression fits, so no regex-based grammar.")
        if not fixed:
            out.append("    This one needs rewriting by hand.")
    return out, word