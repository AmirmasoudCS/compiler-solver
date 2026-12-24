from tkinter import ttk, messagebox
from ..lexical.report import RegexSolver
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

    def solve(self):
        try:
            return RegexSolver(self.regex.get())
        except Exception as e:
            messagebox.showerror("Bad regex", str(e) or "Check the expression.")

    def build(self):
        solver = self.solve()
        if solver:
            clear(self.results)
            for table in solver.tables() + solver.steps():
                add_table(self.results, table)
            for graph in solver.graphs():
                add_diagram(self.results, *graph)
            self.results.select(3)  # open on the NFA diagram
        return solver

    def test(self):
        solver = self.build()
        if solver:
            word = self.word.get()
            verdict = "ACCEPTED" if solver.accepts(word) else "REJECTED"
            self.verdict.config(text=f"'{word}' is {verdict} by {self.regex.get()}")
            for table in solver.simulations(word):
                add_table(self.results, table)