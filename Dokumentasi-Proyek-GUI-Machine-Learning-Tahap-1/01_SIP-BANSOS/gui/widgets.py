import tkinter as tk
from tkinter import ttk

BG = "#F4F7FB"
NAVY = "#142B4A"
BLUE = "#2563EB"
TEXT = "#172B4D"
MUTED = "#64748B"
BORDER = "#E2E8F0"
WHITE = "#FFFFFF"
GREEN = "#15803D"


def setup_style(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("Treeview", background=WHITE, foreground=TEXT, fieldbackground=WHITE,
                    rowheight=30, bordercolor=BORDER, borderwidth=0, font=("Segoe UI", 9))
    style.configure("Treeview.Heading", background="#EAF0F8", foreground=NAVY,
                    font=("Segoe UI", 9, "bold"), relief="flat", padding=(8, 9))
    style.map("Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", NAVY)])
    style.configure("TCombobox", padding=6)
    style.configure("TEntry", padding=6)
    style.configure("TButton", font=("Segoe UI", 9), padding=(10, 7))
    style.configure("Primary.TButton", background=BLUE, foreground=WHITE, borderwidth=0,
                    font=("Segoe UI", 9, "bold"), padding=(12, 9))
    style.map("Primary.TButton", background=[("active", "#1D4ED8")], foreground=[("active", WHITE)])
    style.configure("Soft.TButton", background="#E8F0FE", foreground=NAVY, borderwidth=0,
                    padding=(10, 8))
    style.map("Soft.TButton", background=[("active", "#D6E5FF")])
    style.configure("Danger.TButton", background="#FEE2E2", foreground="#991B1B", borderwidth=0,
                    padding=(10, 8))
    style.configure("TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 9))
    style.configure("Muted.TLabel", foreground=MUTED)
    style.configure("PageTitle.TLabel", font=("Segoe UI", 20, "bold"), foreground=NAVY)
    style.configure("Section.TLabel", font=("Segoe UI", 11, "bold"), foreground=NAVY)
    style.configure("CardValue.TLabel", font=("Segoe UI", 22, "bold"), foreground=NAVY)


def make_tree(parent, columns, headings=None, widths=None, height=12):
    frame = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=height)
    headings = headings or columns
    widths = widths or [130] * len(columns)
    for col, title, width in zip(columns, headings, widths):
        tree.heading(col, text=title)
        tree.column(col, width=width, minwidth=75, anchor="w", stretch=True)
    yscroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    xscroll = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
    tree.grid(row=0, column=0, sticky="nsew")
    yscroll.grid(row=0, column=1, sticky="ns")
    xscroll.grid(row=1, column=0, sticky="ew")
    frame.grid_rowconfigure(0, weight=1)
    frame.grid_columnconfigure(0, weight=1)
    return frame, tree


def page_header(parent, title, subtitle):
    wrapper = tk.Frame(parent, bg=BG)
    ttk.Label(wrapper, text=title, style="PageTitle.TLabel").pack(anchor="w")
    ttk.Label(wrapper, text=subtitle, style="Muted.TLabel", wraplength=950).pack(anchor="w", pady=(5, 0))
    return wrapper


def card(parent, label, value, note=""):
    box = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, padx=16, pady=14)
    tk.Label(box, text=label.upper(), bg=WHITE, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
    tk.Label(box, text=str(value), bg=WHITE, fg=NAVY, font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=(7, 1))
    if note:
        tk.Label(box, text=note, bg=WHITE, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w")
    return box
