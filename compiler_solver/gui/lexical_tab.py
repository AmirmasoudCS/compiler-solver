from tkinter import ttk
from ..lexical.report import RegexSolver
from .background import run
from .diagram import add_diagram
from .widgets import add_table, clear, entry_row


class LexicalTab(ttk.Frame):
    title = "Lexical: Regex to DFA"

    def __init__(self, parent):
        super().__init__(parent, padding=8)
        self.regex = entry_row(self, "Regex", "Build", self.build)
        self.regex.insert(0, "(a|b)*abb")
        self.word = entry_row(self, "Test string", "Test", self.test)
        self.verdict = ttk.Label(self)
        self.verdict.pack(anchor="w")
        self.results = ttk.Notebook(self)
        self.results.pack(fill="both", expand=True)

    def problem(self):
        return {"kind": "regex", "title": "Regex to DFA", "text": self.regex.get(),
                "input": self.word.get()}

    def build(self, then=None):
        def done(solver):
            clear(self.results)
            for table in solver.tables() + solver.steps():
                add_table(self.results, table)
            first = len(self.results.tabs())
            for graph in solver.graphs():
                add_diagram(self.results, *graph)
            self.results.select(first)  # the NFA diagram
            if then:
                then(solver)

        run(self, RegexSolver, (self.regex.get(),), done)

    def test(self):
        word, regex = self.word.get(), self.regex.get()

        def done(solver):
            verdict = "ACCEPTED" if solver.accepts(word) else "REJECTED"
            self.verdict.config(text=f"'{word}' is {verdict} by {regex}")
            for table in solver.simulations(word):
                add_table(self.results, table)

        self.build(done)