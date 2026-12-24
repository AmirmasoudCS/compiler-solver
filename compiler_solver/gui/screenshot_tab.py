import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from ..ocr import read_image
from ..solution import KINDS, solve
from .background import run
from .show import show


class ScreenshotTab(ttk.Frame):
    title = "From screenshot"

    def __init__(self, parent):
        super().__init__(parent, padding=8)
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Button(top, text="Paste screenshot", command=self.paste).pack(side="left")
        ttk.Button(top, text="Open image…", command=self.browse).pack(side="left", padx=6)
        self.preview = ttk.Label(self)
        self.preview.pack(anchor="w", pady=4)
        ttk.Label(self, text="Check and correct the text before solving "
                             "(look at ε, |, ' and the spaces)").pack(anchor="w")
        self.text = tk.Text(self, height=5, undo=True)
        self.text.pack(fill="x")
        row = ttk.Frame(self)
        row.pack(fill="x", pady=4)
        self.kind = ttk.Combobox(row, values=list(KINDS.values()), state="readonly", width=16)
        self.kind.current(1)
        self.kind.pack(side="left")
        ttk.Button(row, text="Insert ε", command=lambda: self.text.insert("insert", "ε")).pack(side="left", padx=6)
        ttk.Label(row, text="Input string").pack(side="left")
        self.input = ttk.Entry(row)
        self.input.pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(row, text="Solve", command=self.solve).pack(side="left")
        self.results = ttk.Notebook(self)
        self.results.pack(fill="both", expand=True)

    def paste(self):
        try:
            from PIL import Image, ImageGrab
            found = ImageGrab.grabclipboard()
            if isinstance(found, list):
                found = Image.open(found[0])
        except Exception as e:
            messagebox.showerror("Cannot paste", str(e))
            return
        if found is None:
            messagebox.showinfo("No image", "Copy a screenshot first (Win+Shift+S).")
        else:
            self.load(found)

    def browse(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp")])
        if path:
            try:
                from PIL import Image
                self.load(Image.open(path))
            except Exception as e:
                messagebox.showerror("Cannot open", str(e))

    def load(self, image):
        from PIL import ImageTk
        small = image.copy()
        small.thumbnail((600, 150))
        self.photo = ImageTk.PhotoImage(small)  # keep a reference or Tk drops it
        self.preview.config(image=self.photo)

        def done(text):
            self.text.delete("1.0", "end")
            self.text.insert("1.0", text)
            self.kind.current(1 if "->" in text else 0)

        run(self, read_image, (image,), done)

    def problem(self):
        text = self.text.get("1.0", "end").strip()
        if not text:
            return None
        return {"kind": list(KINDS)[self.kind.current()], "title": "From screenshot",
                "text": text, "input": self.input.get().strip()}

    def solve(self):
        problem = self.problem()
        if problem:
            run(self, solve, (problem,), lambda items: show(self.results, items))