import tkinter as tk
from tkinter import ttk, messagebox
from ..syntax.report import LL1Solver
from .widgets import add_table, clear, entry_row

SAMPLE = "E -> E + T | T\nT -> T * F | F\nF -> ( E ) | id"


class SyntaxTab(ttk.Frame):
    title = "Syntax: LL(1)"

    def __init__(self, parent):
        super().__init__(parent, padding=8)
        self.solver, self.traces, self.inputs = None, [], []
        self.numbered = tk.BooleanVar()
        ttk.Label(self, text="Grammar (spaces between symbols, ε or eps for empty)").pack(anchor="w")
        self.text = tk.Text(self, height=6, undo=True)
        self.text.insert("1.0", SAMPLE)
        self.text.pack(fill="x")
        self.text.bind("<<Modified>>", self.changed)
        self.text.edit_modified(False)
        ttk.Button(self, text="Build tables", command=self.build).pack(anchor="e", pady=4)
        ttk.Checkbutton(self, text="Show rule numbers instead of productions",
                        variable=self.numbered, command=self.renumber).pack(anchor="w")
        self.input = entry_row(self, "Input tokens", "Parse", self.parse)
        ttk.Button(self, text="Clear traces", command=self.clear_traces).pack(anchor="e")
        self.results = ttk.Notebook(self)
        self.results.pack(fill="both", expand=True)

    def problem(self):
        return {"kind": "ll1", "title": "LL(1) parsing", "text": self.text.get("1.0", "end"),
                "input": self.input.get()}

    def changed(self, event):
        if self.text.edit_modified():
            self.solver = None  # rebuild on next parse
            self.text.edit_modified(False)

    def build(self):
        try:
            solver = LL1Solver(self.text.get("1.0", "end"), self.numbered.get())
        except Exception as e:
            messagebox.showerror("Bad grammar", f"Write rules as  A -> x y | z\n\n{e}")
            return
        clear(self.results)
        self.solver, self.traces, self.inputs = solver, [], []
        for table in solver.tables():
            add_table(self.results, table)

    def parse(self):
        self.text.update()
        if not self.solver:
            self.build()
        if self.solver:
            self.add_traces(self.input.get())

    def add_traces(self, text):
        self.inputs.append(text)
        for table in (self.solver.descent_trace(text), self.solver.trace(text)):
            self.traces.append(add_table(self.results, table))

    def renumber(self):
        """Redraw with the new setting and keep the traces."""
        if not self.solver:
            return
        inputs = self.inputs
        self.build()
        for text in inputs:
            self.add_traces(text)
        self.results.select(2)  # the parse table

    def clear_traces(self):
        for frame in self.traces:
            frame.destroy()
        self.traces, self.inputs = [], []