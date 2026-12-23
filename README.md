# compiler-solver

Solves compiler design exam problems and shows the steps. Python 3.8+, no packages
(the GUI uses Tkinter; on Ubuntu install it with `sudo apt install python3-tk`).

```
compiler-solver/
├── run_gui.py               start the app
├── compiler_solver/
│   ├── tables.py            shared table type
│   ├── lexical/             regex_dfa.py (algorithms), report.py (tables)
│   ├── syntax/              grammar.py, ll1.py, derivation.py, ambiguity.py, recursive.py, report.py (tables)
│   └── gui/                 app.py, widgets.py, syntax_tab.py, lexical_tab.py, derivation_tab.py, diagram.py, tree.py
├── tests/test_basics.py
└── examples/expr.txt
```

Run: `python run_gui.py`
Test: `python -m unittest discover -s tests`

## Adding a solver
1. Put the algorithm in `lexical/` or `syntax/`.
2. Return `Table` objects from a report class.
3. Make a tab class in `gui/` and add it to `TABS` in `app.py`.

## Input rules
- Grammar: symbols separated by spaces; first rule is the start symbol.
- Regex: `| * + ? ( )` and `\` to escape. No `[a-z]` classes.

## Error recovery
Empty cell: skip the token. `sync` cell: pop the nonterminal (skip the token if it is the only one left).
Terminal mismatch: pop it. Input is `$`: pop the nonterminal.