import tkinter as tk
from tkinter import ttk
from pathlib import Path

from .widgets import BG, WHITE, NAVY, NAVY_DARK, TEAL, MUTED, BORDER, TEXT, configure_styles
from .auth_views import SetupFrame, LoginFrame
from .pages import DashboardPage, CashierPage, ProductsPage, TransactionsPage, SettingsPage

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = ImageTk = None


class KasirApplication:
    def __init__(self, root, db, base_dir):
        self.root = root
        self.db = db
        self.base_dir = Path(base_dir)
        self.current_user = None
        self.main_window = None
        self.root.title("KASIRKU | Aplikasi Kasir Desktop")
        self.root.geometry("1280x790")
        self.root.minsize(1040, 680)
        self.root.configure(bg=BG)
        configure_styles(root)
        if not self.db.get_setting("store_name") or not self.db.get_setting("business_type"):
            self.show_setup()
        else:
            self.show_login()

    def _clear(self):
        for child in self.root.winfo_children():
            child.destroy()

    def show_setup(self):
        self._clear()
        SetupFrame(self.root, self.db, self.show_login).pack(fill="both", expand=True)

    def show_login(self):
        self._clear()
        self.main_window = None
        self.current_user = None
        LoginFrame(self.root, self.db, self.on_login).pack(fill="both", expand=True)

    def on_login(self, user):
        self.current_user = user
        self._clear()
        self.main_window = MainWindow(self.root, self)
        self.main_window.pack(fill="both", expand=True)
        self.main_window.show_page("Dashboard")

    def logout(self):
        self.show_login()


class MainWindow(tk.Frame):
    PAGE_CLASSES = {
        "Dashboard": DashboardPage,
        "Kasir": CashierPage,
        "Produk": ProductsPage,
        "Riwayat Transaksi": TransactionsPage,
        "Pengaturan": SettingsPage,
    }

    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        self.db = app.db
        self.active_page = "Dashboard"
        self.nav_buttons = {}
        self.header_logo = None
        self._build()
        self.refresh_header()

    def _build(self):
        self.sidebar = tk.Frame(self, bg=NAVY, width=225)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        brand = tk.Frame(self.sidebar, bg=NAVY)
        brand.pack(fill="x", padx=18, pady=(22, 23))
        tk.Label(brand, text="KASIRKU", bg=NAVY, fg=WHITE, font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(brand, text="DESKTOP POINT OF SALE", bg=NAVY, fg="#9CB2C9", font=("Segoe UI", 7, "bold")).pack(anchor="w", pady=(2, 0))
        tk.Frame(self.sidebar, bg="#2A4059", height=1).pack(fill="x", padx=17, pady=(0, 12))

        self.nav_area = tk.Frame(self.sidebar, bg=NAVY)
        self.nav_area.pack(fill="x", padx=10)
        profile = self.db.get_setting("business_type", "UMKM")
        pages = ["Dashboard", "Kasir", "Produk", "Riwayat Transaksi"]
        if profile == "UMKM":
            pages.append("Laporan Excel")
        pages.append("Pengaturan")
        for page in pages:
            if page == "Laporan Excel":
                # Aksi laporan diarahkan ke halaman riwayat, tempat ekspor tersedia.
                command = lambda: self.show_page("Riwayat Transaksi")
                label = "▤   Laporan Excel"
            else:
                command = lambda p=page: self.show_page(p)
                label = {"Dashboard": "⌂   Dashboard", "Kasir": "▣   Kasir", "Produk": "□   Produk",
                         "Riwayat Transaksi": "▤   Riwayat Transaksi", "Pengaturan": "⚙   Pengaturan"}.get(page, page)
            btn = ttk.Button(self.nav_area, text=label, style="Nav.TButton", command=command)
            btn.pack(fill="x", pady=3)
            self.nav_buttons[page] = btn

        spacer = tk.Frame(self.sidebar, bg=NAVY)
        spacer.pack(fill="both", expand=True)
        self.sidebar_bottom = tk.Frame(self.sidebar, bg=NAVY_DARK)
        self.sidebar_bottom.pack(fill="x", side="bottom")
        self.sidebar_user = tk.Label(self.sidebar_bottom, text="", bg=NAVY_DARK, fg=WHITE,
                                     font=("Segoe UI", 9, "bold"), anchor="w")
        self.sidebar_user.pack(fill="x", padx=17, pady=(12, 2))
        self.sidebar_role = tk.Label(self.sidebar_bottom, text="", bg=NAVY_DARK, fg="#A7B8C9",
                                     font=("Segoe UI", 8), anchor="w")
        self.sidebar_role.pack(fill="x", padx=17, pady=(0, 12))

        self.main_area = tk.Frame(self, bg=BG)
        self.main_area.pack(side="left", fill="both", expand=True)
        self.header = tk.Frame(self.main_area, bg=WHITE, height=67, highlightbackground=BORDER, highlightthickness=1)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        self.header_left = tk.Frame(self.header, bg=WHITE)
        self.header_left.pack(side="left", fill="y", padx=24)
        self.header_logo_label = tk.Label(self.header_left, text="", bg=WHITE, fg=NAVY)
        self.header_logo_label.pack(side="left", padx=(0, 10))
        self.store_text_box = tk.Frame(self.header_left, bg=WHITE)
        self.store_text_box.pack(side="left", fill="y")
        self.store_title = tk.Label(self.store_text_box, text="", bg=WHITE, fg=NAVY, font=("Segoe UI", 12, "bold"))
        self.store_title.pack(anchor="w", pady=(13, 0))
        self.profile_label = tk.Label(self.store_text_box, text="", bg=WHITE, fg=MUTED, font=("Segoe UI", 8))
        self.profile_label.pack(anchor="w")
        right = tk.Frame(self.header, bg=WHITE)
        right.pack(side="right", padx=22)
        self.user_label = tk.Label(right, text="", bg=WHITE, fg=TEXT, font=("Segoe UI", 9, "bold"))
        self.user_label.pack(side="left", padx=(0, 14))
        ttk.Button(right, text="Logout", style="Secondary.TButton", command=self.app.logout).pack(side="right", pady=14)
        self.page_container = tk.Frame(self.main_area, bg=BG)
        self.page_container.pack(fill="both", expand=True, padx=24, pady=20)

    def refresh_header(self):
        store = self.db.get_setting("store_name", "TOKO ANDA")
        profile = self.db.get_setting("business_type", "UMKM")
        self.store_title.configure(text=store)
        self.profile_label.configure(text="Profil " + ("UMKM" if profile == "UMKM" else "Supermarket / Swalayan"))
        logo_path = self.db.get_setting("logo_path", "")
        if logo_path and Image and Path(logo_path).exists():
            try:
                image = Image.open(logo_path).convert("RGBA")
                image.thumbnail((42, 42))
                self.header_logo = ImageTk.PhotoImage(image)
                self.header_logo_label.configure(image=self.header_logo, text="")
            except Exception:
                self.header_logo_label.configure(image="", text="")
        else:
            self.header_logo_label.configure(image="", text="")
        self.user_label.configure(text=f"{self.app.current_user['username']}  ·  {self.app.current_user['role']}")
        self.sidebar_user.configure(text=self.app.current_user["username"])
        self.sidebar_role.configure(text=self.app.current_user["role"])

    def show_page(self, page_name):
        if page_name == "Laporan Excel":
            page_name = "Riwayat Transaksi"
        if page_name not in self.PAGE_CLASSES:
            return
        for child in self.page_container.winfo_children():
            child.destroy()
        self.active_page = page_name
        style = ttk.Style(self)
        style.configure("NavActive.TButton", background=TEAL, foreground=WHITE, anchor="w",
                        borderwidth=0, padding=(15, 12), font=("Segoe UI", 10, "bold"))
        style.map("NavActive.TButton", background=[("active", "#0B5F59")])
        for name, button in self.nav_buttons.items():
            if name == page_name or (name == "Laporan Excel" and page_name == "Riwayat Transaksi"):
                button.configure(style="NavActive.TButton")
            else:
                button.configure(style="Nav.TButton")
        page_class = self.PAGE_CLASSES[page_name]
        page = page_class(self.page_container, self.app)
        page.pack(fill="both", expand=True)
