import tkinter as tk
from tkinter import ttk

BG = "#F3F6FA"
WHITE = "#FFFFFF"
NAVY = "#142A43"
NAVY_DARK = "#0E1F33"
TEAL = "#0F766E"
TEAL_LIGHT = "#DFF5F0"
TEXT = "#172B4D"
MUTED = "#64748B"
BORDER = "#E2E8F0"
RED = "#B42318"


def configure_styles(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("TFrame", background=BG)
    style.configure("TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 10))
    style.configure("Title.TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 21, "bold"))
    style.configure("Subtitle.TLabel", background=BG, foreground=MUTED, font=("Segoe UI", 9))
    style.configure("Card.TFrame", background=WHITE, relief="flat")
    style.configure("TEntry", padding=8, fieldbackground=WHITE, font=("Segoe UI", 10))
    style.configure("TCombobox", padding=7, fieldbackground=WHITE, font=("Segoe UI", 10))
    style.configure("Treeview", background=WHITE, fieldbackground=WHITE, foreground=TEXT,
                    rowheight=30, borderwidth=0, font=("Segoe UI", 9))
    style.configure("Treeview.Heading", background="#EAF0F6", foreground=NAVY,
                    font=("Segoe UI", 9, "bold"), padding=8, relief="flat")
    style.map("Treeview", background=[("selected", "#D9F0EB")], foreground=[("selected", NAVY)])
    style.configure("Accent.TButton", background=TEAL, foreground=WHITE, borderwidth=0,
                    padding=(13, 9), font=("Segoe UI", 9, "bold"))
    style.map("Accent.TButton", background=[("active", "#0B5F59"), ("disabled", "#9CBDB8")])
    style.configure("Secondary.TButton", background="#E8EEF5", foreground=NAVY,
                    borderwidth=0, padding=(12, 8), font=("Segoe UI", 9, "bold"))
    style.map("Secondary.TButton", background=[("active", "#D8E2EC")])
    style.configure("Danger.TButton", background="#FDE8E7", foreground=RED,
                    borderwidth=0, padding=(12, 8), font=("Segoe UI", 9, "bold"))
    style.map("Danger.TButton", background=[("active", "#FAD2CF")])
    style.configure("Nav.TButton", background=NAVY, foreground="#D9E4F0", anchor="w",
                    borderwidth=0, padding=(15, 12), font=("Segoe UI", 10, "bold"))
    style.map("Nav.TButton", background=[("active", "#203D5B"), ("selected", TEAL)], foreground=[("active", WHITE)])
    style.configure("Small.TButton", background="#E8EEF5", foreground=NAVY,
                    borderwidth=0, padding=(8, 6), font=("Segoe UI", 8, "bold"))
    style.map("Small.TButton", background=[("active", "#D8E2EC")])
    return style


def card(parent, padding=16):
    frame = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightcolor=BORDER, highlightthickness=1, bd=0)
    inner = tk.Frame(frame, bg=WHITE)
    inner.pack(fill="both", expand=True, padx=padding, pady=padding)
    return frame, inner


def heading(parent, title, subtitle=None):
    tk.Label(parent, text=title, bg=BG, fg=TEXT, font=("Segoe UI", 20, "bold")).pack(anchor="w")
    if subtitle:
        tk.Label(parent, text=subtitle, bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 13))
    else:
        tk.Frame(parent, bg=BG, height=13).pack()


def field(parent, label_text, variable, width=24, show=None):
    wrap = tk.Frame(parent, bg=WHITE)
    tk.Label(wrap, text=label_text, bg=WHITE, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 5))
    ent = ttk.Entry(wrap, textvariable=variable, width=width, show=show)
    ent.pack(fill="x")
    return wrap, ent


def format_rupiah(value):
    return "Rp" + f"{int(value):,}".replace(",", ".")


def create_tree(parent, columns, headings, widths=None, height=9):
    container = tk.Frame(parent, bg=WHITE)
    tree = ttk.Treeview(container, columns=columns, show="headings", height=height)
    for i, (col, title) in enumerate(zip(columns, headings)):
        tree.heading(col, text=title)
        width = widths[i] if widths and i < len(widths) else 120
        tree.column(col, width=width, anchor="w" if i in (0, 1) else "center", stretch=True)
    yscroll = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=yscroll.set)
    tree.pack(side="left", fill="both", expand=True)
    yscroll.pack(side="right", fill="y")
    return container, tree
