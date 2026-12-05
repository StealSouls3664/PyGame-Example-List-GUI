"""
Pygame Example Launcher
-----------------------
Lists every example that ships with your installed pygame and gives each
one a Play button. Uses only tkinter (bundled with Python) plus pygame.

Run:  python pygame_example_launcher.py
"""
#--EXENOCRASH--
import sys, os, runpy

if getattr(sys, "frozen", False) and len(sys.argv) > 1 and sys.argv[1].lower().endswith(".py"):
    script = sys.argv[1]
    os.chdir(os.path.dirname(script))      # examples load data relative to their folder
    sys.argv = [script] + sys.argv[2:]
    runpy.run_path(script, run_name="__main__")
    sys.exit(0)
#--EXENOCRASH END--



import os
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox, ttk


def find_examples_dir():
    """Return the path of pygame's installed examples folder, or None."""
    try:
        import pygame
    except ImportError:
        return None

    base = os.path.dirname(pygame.__file__)
    path = os.path.join(base, "examples")
    return path if os.path.isdir(path) else None


def list_examples(examples_dir):
    """Return a sorted list of runnable example filenames."""
    skip = {"__init__.py", "__main__.py"}
    return sorted(
        f
        for f in os.listdir(examples_dir)
        if f.endswith(".py") and f not in skip and not f.startswith("_")
    )


class Launcher(tk.Tk):
    def __init__(self, examples_dir, examples):
        super().__init__()
        self.title("Pygame Examples")
        self.geometry("460x560")
        self.minsize(380, 300)

        self.examples_dir = examples_dir
        self.examples = examples
        self.processes = []

        # --- header + search -------------------------------------------------
        top = ttk.Frame(self, padding=(10, 10, 10, 0))
        top.pack(fill="x")
        ttk.Label(
            top,
            text=f"{len(examples)} examples found",
            font=("TkDefaultFont", 11, "bold"),
        ).pack(anchor="w")
        ttk.Label(top, text=examples_dir, foreground="gray").pack(anchor="w")

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.populate())
        search = ttk.Entry(top, textvariable=self.search_var)
        search.pack(fill="x", pady=(8, 0))
        search.focus()

        # --- scrollable list -------------------------------------------------
        container = ttk.Frame(self, padding=10)
        container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(container, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.list_frame = ttk.Frame(self.canvas)
        self.window_id = self.canvas.create_window((0, 0), window=self.list_frame, anchor="nw")

        self.list_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfigure(self.window_id, width=e.width),
        )

        # mouse wheel (Windows/macOS use <MouseWheel>, Linux uses Button-4/5)
        self.bind_all("<MouseWheel>", self._on_wheel)
        self.bind_all("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
        self.bind_all("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))

        self.populate()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _on_wheel(self, event):
        # macOS reports small deltas, Windows reports multiples of 120
        step = -1 if event.delta > 0 else 1
        self.canvas.yview_scroll(step, "units")

    def populate(self):
        for child in self.list_frame.winfo_children():
            child.destroy()

        query = self.search_var.get().strip().lower()
        shown = [e for e in self.examples if query in e.lower()]

        for name in shown:
            row = ttk.Frame(self.list_frame)
            row.pack(fill="x", pady=2)
            row.columnconfigure(0, weight=1)

            ttk.Label(row, text=name).grid(row=0, column=0, sticky="w", padx=(0, 8))
            ttk.Button(
                row, text="▶ Play", width=8, command=lambda n=name: self.play(n)
            ).grid(row=0, column=1, sticky="e")

        if not shown:
            ttk.Label(self.list_frame, text="No matching examples.").pack(pady=20)

        self.canvas.yview_moveto(0)

    def play(self, filename):
        path = os.path.join(self.examples_dir, filename)
        try:
            # cwd = examples dir so examples can find their "data" folder
            proc = subprocess.Popen([sys.executable, path], cwd=self.examples_dir)
            self.processes.append(proc)
        except Exception as exc:
            messagebox.showerror("Could not launch", f"{filename}\n\n{exc}")

    def on_close(self):
        # Leave running examples alone; just close the launcher.
        self.destroy()


def main():
    examples_dir = find_examples_dir()
    if examples_dir is None:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Pygame examples not found",
            "Could not find pygame or its examples folder.\n\n"
            "Install pygame with:\n    pip install pygame",
        )
        return

    examples = list_examples(examples_dir)
    Launcher(examples_dir, examples).mainloop()


if __name__ == "__main__":
    main()
