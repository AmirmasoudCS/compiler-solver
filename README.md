<div align="center">

# Compiler Solver

**A desktop tool that solves compiler design problems and shows every step.**

Lexical analysis · Top-down parsing · Derivations and ambiguity

![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![GUI](https://img.shields.io/badge/GUI-Tkinter-informational)

<img src="assets/screenshots/overview.png" alt="Main window" width="800">

</div>

## Features

| Area | What you get |
|---|---|
| Lexical analysis | Regex → NFA → DFA → minimized DFA, with tables, diagrams and step-by-step runs |
| LL(1) parsing | Left recursion removal, left factoring, FIRST/FOLLOW, parse table, `sync` error recovery |
| Recursive descent | Generated procedures, `match()` and a function call trace |
| Derivations | Leftmost and rightmost derivations with parse trees |
| Ambiguity | Bounded search for ambiguous sentences and suggested rewrites |
| Export | Diagrams and trees as PNG, tables as CSV or Markdown |

## Getting started

Open a terminal in the project folder:

```bash
pip install -r requirements.txt   # Pillow, used for PNG export
python run_gui.py
```

Tkinter ships with most Python installs. On Ubuntu: `sudo apt install python3-tk`.

## Screenshots

### Lexical analysis

| NFA diagram | Minimized DFA |
|---|---|
| ![NFA diagram](assets/screenshots/nfa-diagram.png) | ![Minimized DFA](assets/screenshots/min-dfa-diagram.png) |

![DFA simulation](assets/screenshots/dfa-run.png)

### Syntax analysis

| FIRST and FOLLOW | Parse table |
|---|---|
| ![FIRST and FOLLOW](assets/screenshots/first-follow.png) | ![Parse table](assets/screenshots/parse-table.png) |

![Parsing trace with error recovery](assets/screenshots/parse-trace.png)

![Recursive descent procedures](assets/screenshots/recursive-descent.png)

### Derivations and ambiguity

| Parse tree | Ambiguity check |
|---|---|
| ![Parse tree](assets/screenshots/parse-tree.png) | ![Ambiguity check](assets/screenshots/ambiguity.png) |

## Input format

**Grammar:** one rule per line, symbols separated by spaces, `ε` or `eps` for the empty string. The first rule is the start symbol.

```
E -> E + T | T
T -> T * F | F
F -> ( E ) | id
```

**Regex:** `|  *  +  ?  ( )`, with `\` to escape. Character classes such as `[a-z]` are not supported.

## Project structure

```
compiler-solver/
├── run_gui.py
├── requirements.txt
├── compiler_solver/
│   ├── tables.py     shared table type
│   ├── lexical/      automata construction and simulation
│   ├── syntax/       grammar transforms, parsers, ambiguity
│   └── gui/          tabs, diagrams, export
├── tests/
├── examples/
└── assets/screenshots/
```

## Development

```bash
python -m unittest discover -s tests
```

To add a solver, put the algorithm in `lexical/` or `syntax/`, return `Table` objects from it, then add a tab class to `TABS` in `gui/app.py`.

## Limitations

- Ambiguity cannot be decided in general. Sentences are tested up to 9 tokens, so a clean result is not a proof.
- Automatic rewrites cover operator precedence, dangling `else` and `S -> S S`.
- Error recovery follows panic mode: skip the token on an empty cell, pop on `sync` or a terminal mismatch.
- Bottom-up parsing is not included (yet).