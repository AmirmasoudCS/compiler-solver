<div align="center">

# Compiler Solver

**A desktop tool that solves compiler design problems and shows every step.**

Lexical analysis · Top-down parsing · Derivations and ambiguity

![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![GUI](https://img.shields.io/badge/GUI-Tkinter-informational)

<img src="assets/screenshots/overview.png" alt="Main window" width="820">

<p><a href="#features">Features</a> · <a href="#getting-started">Getting started</a> · <a href="#screenshots">Screenshots</a> · <a href="#project-structure">Project structure</a></p>

</div>

## Features

| Area | What you get |
|---|---|
| Lexical analysis | Regex → NFA → DFA → minimized DFA, with tables, diagrams, worked construction steps and step-by-step runs |
| LL(1) parsing | Left recursion removal, left factoring, FIRST/FOLLOW, parse table, `sync` error recovery, LL(k) test |
| Recursive descent | Generated procedures, `match()` and a function call trace |
| Derivations | Leftmost and rightmost derivations with parse trees |
| Ambiguity | Cycle, left recursion and left factoring checks, pattern rewrites and regex-based grammars |
| Export | Diagrams and trees as PNG, tables as CSV or Markdown, full solutions as Markdown |
| Problem library | Built-in problems by topic with full solutions, plus your own |

## Getting started

Open a terminal in the project folder:

```bash
pip install -r requirements.txt   # Pillow, used for PNG export
python run_gui.py
```

Tkinter ships with most Python installs. On Ubuntu: `sudo apt install python3-tk`.

## Reading questions from screenshots

Install [Tesseract](https://github.com/tesseract-ocr/tesseract) (Windows installer: [UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki); Ubuntu: `sudo apt install tesseract-ocr`), then `pip install -r requirements.txt`. In the **From screenshot** tab, paste or open an image, correct the text and solve.

## Screenshots

### Lexical analysis

<div align="center">
  <h4>NFA by Thompson’s construction</h4>
  <img src="assets/screenshots/NFA_diagram.png" alt="NFA diagram" width="820">
  <p><sub>The NFA for <code>(a|b)*abb</code>, with ε-transitions labelled on each edge.</sub></p>
</div>

<br>

<div align="center">
  <h4>Minimized DFA</h4>
  <img src="assets/screenshots/Min_DFA_diagram.png" alt="Minimized DFA diagram" width="600">
  <p><sub>The same expression reduced to four states. The double circle marks the accepting state.</sub></p>
</div>

<br>

<div align="center">
  <h4>Step-by-step simulation</h4>
  <img src="assets/screenshots/dfa-run-abb.png" alt="DFA simulation" width="240">
  <p><sub>The DFA, before minimization, reading <code>abb</code> one symbol at a time.</sub></p>
</div>

<br>

---

### Syntax analysis

<div align="center">
  <h4>FIRST and FOLLOW</h4>
  <img src="assets/screenshots/first-follow.png" alt="FIRST and FOLLOW sets" width="280">
  <p><sub>Computed after left recursion has been removed.</sub></p>
</div>

<br>

<div align="center">
  <h4>LL(1) parse table</h4>
  <img src="assets/screenshots/parse-table.png" alt="LL(1) parse table" width="520">
  <p><sub>Productions and <code>sync</code> entries for the expression grammar.</sub></p>
</div>

<br>

<div align="center">
  <h4>Parsing with error recovery</h4>
  <img src="assets/screenshots/parse-trace.png" alt="Parsing trace" width="360">
  <p><sub>For <code>id * + id</code>, the parser reports the missing operand, recovers and finishes.</sub></p>
</div>

<br>

<div align="center">
  <h4>Recursive descent</h4>
  <img src="assets/screenshots/recursive-descent.png" alt="Recursive descent procedures" width="260">
  <p><sub>One generated procedure per nonterminal.</sub></p>
</div>

<br>

---

### Derivations and ambiguity

<div align="center">
  <h4>Parse tree</h4>
  <img src="assets/screenshots/Tree_1.png" alt="Parse tree" width="420">
  <p><sub>One of the parse trees for <code>id * id * id</code>.</sub></p>
</div>

<br>

<div align="center">
  <h4>Ambiguity check</h4>
  <img src="assets/screenshots/ambiguity.png" alt="Ambiguity report" width="520">
  <p><sub>An example sentence, a suggested rewrite and a recheck of the new grammar.</sub></p>
</div>

<br>

## Input format

**Grammar:** one rule per line, symbols separated by spaces, `ε` or `eps` for the empty string. The first rule is the start symbol.

```
E -> E + T | T
T -> T * F | F
F -> ( E ) | id
```

**Regex:** `|  *  +  ?  ( )`, with `\` to escape. Classes such as `[a-z0-9]` work. Name parts with `;` and `{name}`: `digit=[0-9]; num={digit}+`.

## Project structure

```
compiler-solver/
│
├── run_gui.py                  # application entry point
├── requirements.txt            # dependencies
├── README.md
│
├── compiler_solver/
│   ├── tables.py               # table type shared by all solvers
│   ├── solution.py             # full solutions and Markdown export
│   ├── library.py              # built-in and saved problems
│   ├── ocr.py                  # reads questions from images
│   │
│   ├── lexical/                # ── Lexical analysis ──
│   │   ├── regex_dfa.py        # Thompson, subset construction, minimization
│   │   └── report.py           # result tables and simulations
│   │
│   ├── syntax/                 # ── Syntax analysis ──
│   │   ├── grammar.py          # grammar transforms, FIRST and FOLLOW
│   │   ├── ll1.py              # parse table and error recovery
│   │   ├── recursive.py        # recursive descent
│   │   ├── llk.py              # LL(k) test
│   │   ├── validate.py         # input errors and warnings
│   │   ├── explain.py          # FIRST and FOLLOW reasoning
│   │   ├── derivation.py       # parse trees and derivations
│   │   ├── ambiguity.py        # ambiguity search and rewrites
│   │   ├── analysis.py         # step-by-step ambiguity report
│   │   ├── regular.py          # regex guess and DFA-based grammar
│   │   └── report.py           # result tables
│   │
│   ├── gui/                    # ── User interface ──
│   │   ├── app.py              # main window
│   │   ├── lexical_tab.py
│   │   ├── syntax_tab.py
│   │   ├── derivation_tab.py
│   │   ├── widgets.py          # shared controls
│   │   ├── diagram.py          # automaton drawings
│   │   ├── tree.py             # parse tree drawings
│   │   ├── export.py           # PNG, CSV and Markdown export
│   │   ├── library_tab.py
│   │   ├── screenshot_tab.py
│   │   ├── show.py             # displays and exports solutions
│   │   └── background.py       # cancellable solving
│   │
│   └── tests/
│       └── test_basics.py
│
├── docs/                       # OCR report and charts
├── ocr_eval/                   # test generator, evaluator and data
├── assets/
│   └── screenshots/
└── LICENSE
```
> Generated using [Tree Printer](https://github.com/AmirmasoudCS/Tree-Printer.git)

## OCR evaluation

The screenshot reader is tested on 100 synthetic grammar and regex images with known answers.
See the **[OCR accuracy report](docs/ocr_report.md)** for results, charts and common mistakes.

```bash
pip install -r requirements-dev.txt
python ocr_eval/generate.py    # recreate the test images
python ocr_eval/evaluate.py    # score them and rewrite the report
```

## Development

```bash
python -m unittest discover -s compiler_solver/tests
```

To add a solver, put the algorithm in `lexical/` or `syntax/`, return `Table` objects from it, then add a tab class to `TABS` in `gui/app.py`.

## Limitations

- Ambiguity cannot be decided in general. Sentences are tested up to 12 tokens, within a time limit, so a clean result is not a proof.
- Automatic rewrites cover operator precedence, dangling `else` and `S -> S S`.
- Error recovery follows panic mode: skip the token on an empty cell, pop on `sync` or a terminal mismatch.
- Bottom-up parsing is not included.

## License

See [LICENSE](LICENSE).