"""Built-in problems by topic, plus your own saved in my_problems.json."""
import json
from pathlib import Path

USER_FILE = Path(__file__).resolve().parent.parent / "my_problems.json"
MINE = "My problems"
EXPR = "E -> E + T | T\nT -> T * F | F\nF -> ( E ) | id"
ELSE = "S -> i E t S | i E t S e S | a\nE -> b"

_ROWS = [  # topic, title, kind, text, input
    ("Regex and automata", "(a|b)*abb", "regex", "(a|b)*abb", "abb"),
    ("Regex and automata", "(a|b)*a(a|b)(a|b)", "regex", "(a|b)*a(a|b)(a|b)", "abab"),
    ("Regex and automata", "a(b|c)*", "regex", "a(b|c)*", "abcb"),
    ("Regex and automata", "Identifiers", "regex", "l=[ab]; d=[01]; {l}({l}|{d})*", "a01"),
    ("Regex and automata", "Unsigned numbers", "regex",
     "d=[01]; {d}+(\\.{d}+)?(E(\\+|-)?{d}+)?", "10.1E+1"),
    ("LL(1) table and parsing", "Expression grammar", "ll1", EXPR, "id + id * id"),
    ("LL(1) table and parsing", "Balanced parentheses", "ll1", "S -> ( S ) S | ε", "( ( ) ) ( )"),
    ("Error recovery", "Stray ) and missing operand", "ll1", EXPR, ") id * + id"),
    ("Left recursion and factoring", "Indirect left recursion", "ll1",
     "S -> A a | b\nA -> A c | S d | ε", "b d a"),
    ("Left recursion and factoring", "Dangling else, factored", "ll1", ELSE, "i b t a e a"),
    ("Left recursion and factoring", "LL(2) but not LL(1)", "ll1", "S -> a b | a c", "a c"),
    ("Derivations and parse trees", "id + id * id", "derivation", EXPR, "id + id * id"),
    ("Derivations and parse trees", "S -> S S + | S S * | a", "derivation",
     "S -> S S + | S S * | a", "a a + a *"),
    ("Derivations and parse trees", "0^n 1^n", "derivation", "S -> 0 S 1 | 0 1", "0 0 0 1 1 1"),
    ("Ambiguity", "Arithmetic operators", "ambiguity", "E -> E + E | E * E | ( E ) | id", ""),
    ("Ambiguity", "Dangling else", "ambiguity", ELSE, ""),
    ("Ambiguity", "aSbS | bSaS", "ambiguity", "S -> a S b S | b S a S | ε", ""),
    ("Ambiguity", "Regular but ambiguous", "ambiguity", "S -> a S | S b | c", ""),
]
BUILT_IN = [dict(zip(("topic", "title", "kind", "text", "input"), r)) for r in _ROWS]


def user_problems():
    try:
        return json.loads(USER_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []


def save_user_problems(problems):
    USER_FILE.write_text(json.dumps(problems, indent=2, ensure_ascii=False), encoding="utf-8")