"""Runs a solver in another process so the window stays usable and can cancel."""
import multiprocessing as mp
import queue
import tkinter as tk
from tkinter import ttk, messagebox


def worker(func, args, out):
    try:
        out.put((True, func(*args)))
    except Exception as e:
        plain = isinstance(e, (ValueError, AssertionError)) and str(e)
        out.put((False, str(e) if plain else f"Check the input. ({type(e).__name__}: {e})"))


def run(widget, func, args, done):
    """Call done(func(*args)) later, unless the user cancels."""
    out = mp.Queue()
    proc = mp.Process(target=worker, args=(func, args, out), daemon=True)
    box = tk.Toplevel(widget)
    box.title("Solving")
    box.transient(widget.winfo_toplevel())
    ttk.Label(box, text="Working on it…").pack(padx=40, pady=8)
    bar = ttk.Progressbar(box, mode="indeterminate", length=220)
    bar.pack(padx=20)
    bar.start()

    def cancel():
        proc.terminate()
        box.destroy()

    ttk.Button(box, text="Cancel", command=cancel).pack(pady=8)
    box.protocol("WM_DELETE_WINDOW", cancel)
    proc.start()
    box.wait_visibility()
    box.grab_set()

    def poll():
        if not box.winfo_exists():
            return
        try:
            ok, value = out.get_nowait()
        except queue.Empty:
            if proc.is_alive() or not out.empty():
                widget.after(100, poll)
                return
            ok, value = False, "The solver stopped unexpectedly."
        box.destroy()
        done(value) if ok else messagebox.showerror("Could not solve", value)

    poll()