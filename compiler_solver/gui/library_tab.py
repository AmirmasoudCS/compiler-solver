import tkinter as tk
from tkinter import ttk, messagebox
from ..library import BUILT_IN, MINE, user_problems, save_user_problems
from ..solution import KINDS, solve
from .background import run
from .show import show


class LibraryTab(ttk.Frame):
    title = "Problem library"

    def __init__(self, parent):
        super().__init__(parent, padding=8)
        self.current, self.shown = None, {}
        panes = ttk.PanedWindow(self, orient="horizontal")
        panes.pack(fill="both", expand=True)
        left, right = ttk.Frame(panes), ttk.Frame(panes)
        panes.add(left, weight=1)
        panes.add(right, weight=3)
        self.list = ttk.Treeview(left, show="tree", selectmode="browse")
        self.list.pack(fill="both", expand=True)
        self.list.bind("<<TreeviewSelect>>", self.open)
        ttk.Button(left, text="Add my own…", command=self.add).pack(fill="x")
        ttk.Button(left, text="Delete mine", command=self.delete).pack(fill="x")
        self.info = ttk.Label(right, text="Pick a problem on the left.", justify="left")
        self.info.pack(anchor="w", padx=6, pady=4)
        self.results = ttk.Notebook(right)
        self.results.pack(fill="both", expand=True)
        self.fill()

    def fill(self):
        self.list.delete(*self.list.get_children())
        self.shown = {}
        for p in BUILT_IN + [dict(q, topic=MINE) for q in user_problems()]:
            if not self.list.exists(p["topic"]):
                self.list.insert("", "end", p["topic"], text=p["topic"], open=True)
            self.shown[self.list.insert(p["topic"], "end", text=p["title"])] = p

    def open(self, event=None):
        picked = self.list.selection()
        if not picked or picked[0] not in self.shown:
            return
        p = self.shown[picked[0]]

        def done(items):
            self.current = p
            extra = f"\nInput: {p['input']}" if p.get("input") else ""
            self.info.config(text=f"{p['title']}  ({KINDS[p['kind']]})\n{p['text']}{extra}")
            show(self.results, items)

        run(self, solve, (p,), done)

    def problem(self):
        return self.current

    def add(self):
        box = tk.Toplevel(self)
        box.title("New problem")
        ttk.Label(box, text="Title").pack(anchor="w", padx=8)
        title = ttk.Entry(box, width=50)
        title.pack(fill="x", padx=8)
        kind = ttk.Combobox(box, values=list(KINDS.values()), state="readonly")
        kind.current(1)
        kind.pack(fill="x", padx=8, pady=4)
        ttk.Label(box, text="Grammar or regex").pack(anchor="w", padx=8)
        text = tk.Text(box, width=50, height=6)
        text.pack(padx=8)
        ttk.Label(box, text="Input string (precedence for ambiguity)").pack(anchor="w", padx=8)
        word = ttk.Entry(box)
        word.pack(fill="x", padx=8)

        def save():
            new = {"title": title.get().strip(), "kind": list(KINDS)[kind.current()],
                   "text": text.get("1.0", "end").strip(), "input": word.get().strip()}
            if not new["title"] or not new["text"]:
                messagebox.showinfo("Missing", "Give a title and a grammar or regex.", parent=box)
                return
            save_user_problems(user_problems() + [new])
            box.destroy()
            self.fill()

        ttk.Button(box, text="Save", command=save).pack(pady=8)

    def delete(self):
        picked = self.list.selection()
        p = self.shown.get(picked[0]) if picked else None
        if not p or p["topic"] != MINE:
            messagebox.showinfo("Delete", "Select one of your own problems.")
        elif messagebox.askyesno("Delete", f"Delete '{p['title']}'?"):
            mine = user_problems()
            mine.remove({k: v for k, v in p.items() if k != "topic"})
            save_user_problems(mine)
            self.fill()