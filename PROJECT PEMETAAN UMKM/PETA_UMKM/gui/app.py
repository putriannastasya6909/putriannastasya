from __future__ import annotations
import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
import tkinter as tk
import webbrowser
import urllib.parse
import shutil
import uuid
from pathlib import Path
from PIL import Image

try:
    import tkintermapview
    MAP_AVAILABLE = True
except Exception:
    tkintermapview = None
    MAP_AVAILABLE = False

from database.db_manager import DatabaseManager
from services.auth_service import AuthService
from services.category_service import CategoryService
from services.umkm_service import UMKMService
from services.report_service import ReportService

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

COLORS = {
    "navy": "#183B36", "green": "#23836D", "green_dark": "#176653",
    "mint": "#EAF5F0", "bg": "#F5F7F6", "card": "#FFFFFF",
    "text": "#20332E", "muted": "#71817B", "border": "#E2EAE6",
    "orange": "#E69A47", "red": "#C65C5C", "blue": "#4E83A5"
}

class PetaUMKMApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PETA UMKM | Temukan Usaha Lokal")
        self.geometry("1440x860")
        self.minsize(1120, 720)
        self.configure(fg_color=COLORS["bg"])
        self.db = DatabaseManager()
        self.auth = AuthService(self.db)
        self.categories = CategoryService(self.db)
        self.umkm = UMKMService(self.db)
        self.reports = ReportService(self.db)
        self.current_user = None
        self.current_page = "explore"
        self.selected_umkm = None
        self.category_filter = "Semua kategori"
        self.sort_filter = "Nama A–Z"
        self.favorites_only = False
        self._build_shell()
        self.show_explore()

    def _build_shell(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.sidebar = ctk.CTkFrame(self, width=226, corner_radius=0, fg_color=COLORS["navy"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=20, pady=(25, 32))
        mark = ctk.CTkLabel(brand, text="⌖", width=42, height=42, corner_radius=14,
                            fg_color="#2B806C", text_color="white", font=ctk.CTkFont(size=27, weight="bold"))
        mark.pack(side="left")
        titlebox = ctk.CTkFrame(brand, fg_color="transparent")
        titlebox.pack(side="left", padx=10)
        ctk.CTkLabel(titlebox, text="PETA UMKM", text_color="white", font=ctk.CTkFont(size=17, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(titlebox, text="Jelajahi usaha lokal", text_color="#AFC9C0", font=ctk.CTkFont(size=10)).pack(anchor="w")
        ctk.CTkLabel(self.sidebar, text="MENU UTAMA", text_color="#83A79B", font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=23, pady=(0, 10))
        self.nav_buttons = {}
        self._nav_button("explore", "⌕", "Jelajahi UMKM")
        self._nav_button("favorites", "♡", "UMKM Favorit")
        self._nav_button("map", "◎", "Peta Sebaran")
        ctk.CTkFrame(self.sidebar, height=1, fg_color="#36574F").pack(fill="x", padx=20, pady=18)
        ctk.CTkLabel(self.sidebar, text="AREA ADMIN", text_color="#83A79B", font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=23, pady=(0, 10))
        self.admin_nav = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.admin_nav.pack(fill="x")
        self._nav_button("dashboard", "▦", "Dashboard Admin", parent=self.admin_nav)
        self._nav_button("manage", "▤", "Kelola UMKM", parent=self.admin_nav)
        self._nav_button("categories", "◈", "Kelola Kategori", parent=self.admin_nav)
        self._nav_button("reports", "▥", "Laporan & Ekspor", parent=self.admin_nav)
        self._update_admin_nav()
        bottom = ctk.CTkFrame(self.sidebar, fg_color="#21463E", corner_radius=14)
        bottom.pack(side="bottom", fill="x", padx=15, pady=18)
        ctk.CTkLabel(bottom, text="Dukung usaha sekitar", text_color="white", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=12, pady=(12, 3))
        ctk.CTkLabel(bottom, text="Temukan produk lokal,\nbelanja lebih dekat.", text_color="#B7D0C7", justify="left", font=ctk.CTkFont(size=10)).pack(anchor="w", padx=12, pady=(0, 12))

        self.main = ctk.CTkFrame(self, fg_color=COLORS["bg"], corner_radius=0)
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.grid_rowconfigure(1, weight=1)
        self.main.grid_columnconfigure(0, weight=1)
        self.header = ctk.CTkFrame(self.main, fg_color="white", corner_radius=0, height=68)
        self.header.grid(row=0, column=0, sticky="ew")
        self.header.grid_columnconfigure(0, weight=1)
        self.header_label = ctk.CTkLabel(self.header, text="Temukan UMKM di Sekitarmu", text_color=COLORS["text"], font=ctk.CTkFont(size=19, weight="bold"))
        self.header_label.grid(row=0, column=0, sticky="w", padx=26, pady=18)
        self.role_label = ctk.CTkLabel(self.header, text="MODE PENGUNJUNG", text_color=COLORS["green"], fg_color=COLORS["mint"], corner_radius=20, font=ctk.CTkFont(size=10, weight="bold"), padx=12, pady=7)
        self.role_label.grid(row=0, column=1, padx=(0, 12), pady=15)
        self.login_btn = ctk.CTkButton(self.header, text="Masuk Admin", width=125, height=36, command=self.open_login)
        self.login_btn.grid(row=0, column=2, padx=(0, 25), pady=15)

        self.content = ctk.CTkFrame(self.main, fg_color=COLORS["bg"], corner_radius=0)
        self.content.grid(row=1, column=0, sticky="nsew", padx=23, pady=20)

    def _nav_button(self, key, icon, label, parent=None):
        parent = parent or self.sidebar
        btn = ctk.CTkButton(parent, text=f"{icon}   {label}", anchor="w", height=42, corner_radius=10,
                            fg_color="transparent", hover_color="#2B554B", text_color="#D8E8E1",
                            font=ctk.CTkFont(size=12), command=lambda k=key: self.navigate(k))
        btn.pack(fill="x", padx=12 if parent is self.sidebar else 12, pady=3)
        self.nav_buttons[key] = btn

    def _update_admin_nav(self):
        for key in ("dashboard", "manage", "categories", "reports"):
            if self.current_user:
                self.nav_buttons[key].configure(state="normal", text_color="#D8E8E1")
            else:
                self.nav_buttons[key].configure(state="disabled", text_color="#66877D")

    def navigate(self, page):
        if page in ("dashboard", "manage", "categories", "reports") and not self.current_user:
            self.open_login(); return
        self.current_page = page
        {"explore": self.show_explore, "favorites": self.show_favorites, "map": self.show_map,
         "dashboard": self.show_dashboard, "manage": self.show_manage,
         "categories": self.show_categories, "reports": self.show_reports}.get(page, self.show_explore)()
        for key, btn in self.nav_buttons.items():
            btn.configure(fg_color="#2D6357" if key == page else "transparent")

    def _clear(self):
        for widget in self.content.winfo_children(): widget.destroy()

    def _set_header(self, title):
        self.header_label.configure(text=title)
        if self.current_user:
            self.role_label.configure(text=f"ADMIN • {self.current_user.full_name.upper()}", text_color=COLORS["green"])
            self.login_btn.configure(text="Keluar", command=self.logout)
        else:
            self.role_label.configure(text="MODE PENGUNJUNG", text_color=COLORS["green"])
            self.login_btn.configure(text="Masuk Admin", command=self.open_login)

    def open_login(self):
        win = ctk.CTkToplevel(self); win.title("Login Admin"); win.geometry("420x400"); win.resizable(False, False)
        win.transient(self); win.grab_set()
        ctk.CTkLabel(win, text="Akses Administrator", font=ctk.CTkFont(size=23, weight="bold"), text_color=COLORS["text"]).pack(pady=(32, 5))
        ctk.CTkLabel(win, text="Masuk untuk mengelola data UMKM dan kategori", text_color=COLORS["muted"]).pack(pady=(0, 22))
        user = ctk.CTkEntry(win, width=310, height=42, placeholder_text="Username")
        user.pack(pady=8); user.insert(0, "admin")
        pwd = ctk.CTkEntry(win, width=310, height=42, placeholder_text="Password", show="•")
        pwd.pack(pady=8)
        err = ctk.CTkLabel(win, text="", text_color=COLORS["red"]); err.pack(pady=3)
        def submit(event=None):
            try:
                self.current_user = self.auth.login(user.get(), pwd.get())
                win.destroy(); self._update_admin_nav(); self._set_header("Dashboard Pengelolaan UMKM")
                self.navigate("dashboard")
            except ValueError as e: err.configure(text=str(e))
        ctk.CTkButton(win, text="Masuk", width=310, height=42, command=submit).pack(pady=12)
        ctk.CTkLabel(win, text="Demo: admin  |  umkm12345", text_color=COLORS["muted"], font=ctk.CTkFont(size=11)).pack(pady=4)
        pwd.bind("<Return>", submit); user.focus()

    def logout(self):
        self.current_user = None; self._update_admin_nav(); self._set_header("Temukan UMKM di Sekitarmu"); self.navigate("explore")

    def _section_title(self, parent, title, subtitle=""):
        ctk.CTkLabel(parent, text=title, text_color=COLORS["text"], font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w")
        if subtitle: ctk.CTkLabel(parent, text=subtitle, text_color=COLORS["muted"], font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(3, 0))

    def show_explore(self):
        self.current_page = "explore"; self._set_header("Temukan UMKM di Sekitarmu"); self._clear()
        self.content.grid_columnconfigure(0, weight=1); self.content.grid_rowconfigure(2, weight=1)
        hero = ctk.CTkFrame(self.content, fg_color=COLORS["navy"], corner_radius=18, height=145)
        hero.grid(row=0, column=0, sticky="ew", pady=(0, 16)); hero.grid_propagate(False)
        hero.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(hero, text="Jelajahi potensi usaha lokal", text_color="white", font=ctk.CTkFont(size=25, weight="bold")).grid(row=0, column=0, sticky="w", padx=24, pady=(20, 4))
        ctk.CTkLabel(hero, text="Cari makanan, sembako, camilan, dan berbagai usaha di wilayah pilihanmu.", text_color="#C5DCD3", font=ctk.CTkFont(size=12)).grid(row=1, column=0, sticky="w", padx=24)
        self.search_entry = ctk.CTkEntry(hero, height=39, width=430, placeholder_text="Cari nama UMKM, produk, atau alamat…", corner_radius=10)
        self.search_entry.grid(row=2, column=0, sticky="w", padx=24, pady=13)
        self.search_entry.bind("<Return>", lambda e: self.refresh_explore())
        ctk.CTkButton(hero, text="Cari UMKM", height=39, command=self.refresh_explore).grid(row=2, column=0, sticky="w", padx=(465, 0), pady=13)
        ctk.CTkLabel(hero, text="PETA UMKM  /  MEDAN DEMO", text_color="#B8D4C9", font=ctk.CTkFont(size=10, weight="bold")).grid(row=0, column=1, sticky="e", padx=24)

        filters = ctk.CTkFrame(self.content, fg_color="white", corner_radius=14)
        filters.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        self.category_var = ctk.StringVar(value="Semua kategori")
        self.area_var = ctk.StringVar(value="")
        self.sort_var = ctk.StringVar(value="Nama A–Z")
        cats = ["Semua kategori"] + [c["name"] for c in self.categories.list_all()]
        ctk.CTkLabel(filters, text="Kategori", text_color=COLORS["muted"], font=ctk.CTkFont(size=10, weight="bold")).pack(side="left", padx=(15, 5), pady=12)
        self.category_menu = ctk.CTkOptionMenu(filters, values=cats, variable=self.category_var, width=180, height=34, command=lambda _: self.refresh_explore())
        self.category_menu.pack(side="left", padx=5, pady=10)
        ctk.CTkLabel(filters, text="Wilayah", text_color=COLORS["muted"], font=ctk.CTkFont(size=10, weight="bold")).pack(side="left", padx=(16, 5))
        area = ctk.CTkEntry(filters, textvariable=self.area_var, width=175, height=34, placeholder_text="Kecamatan / kota…")
        area.pack(side="left", padx=5, pady=10); area.bind("<Return>", lambda e: self.refresh_explore())
        ctk.CTkLabel(filters, text="Urutkan", text_color=COLORS["muted"], font=ctk.CTkFont(size=10, weight="bold")).pack(side="left", padx=(16, 5))
        ctk.CTkOptionMenu(filters, values=["Nama A–Z", "Terbaru", "Kategori", "Wilayah"], variable=self.sort_var, width=125, height=34, command=lambda _: self.refresh_explore()).pack(side="left", padx=5, pady=10)
        self.result_label = ctk.CTkLabel(filters, text="", text_color=COLORS["green"], font=ctk.CTkFont(size=11, weight="bold"))
        self.result_label.pack(side="right", padx=16)

        body = ctk.CTkFrame(self.content, fg_color="transparent")
        body.grid(row=2, column=0, sticky="nsew"); body.grid_columnconfigure(0, weight=4); body.grid_columnconfigure(1, weight=6); body.grid_rowconfigure(0, weight=1)
        self.results_frame = ctk.CTkScrollableFrame(body, fg_color="transparent", corner_radius=0)
        self.results_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self.map_panel = ctk.CTkFrame(body, fg_color="white", corner_radius=16)
        self.map_panel.grid(row=0, column=1, sticky="nsew")
        self.map_panel.grid_rowconfigure(1, weight=1); self.map_panel.grid_columnconfigure(0, weight=1)
        maphead = ctk.CTkFrame(self.map_panel, fg_color="transparent")
        maphead.grid(row=0, column=0, sticky="ew", padx=15, pady=(12, 4))
        ctk.CTkLabel(maphead, text="Peta sebaran UMKM", text_color=COLORS["text"], font=ctk.CTkFont(size=15, weight="bold")).pack(side="left")
        ctk.CTkButton(maphead, text="Buka peta penuh ↗", width=125, height=29, fg_color=COLORS["mint"], text_color=COLORS["green_dark"], hover_color="#DDEFE6", command=self.open_map_full).pack(side="right")
        self._create_map_widget(self.map_panel)
        self._explore_body = body
        self.refresh_explore()

    def _create_map_widget(self, parent):
        self.map_widget = None
        if MAP_AVAILABLE:
            self.map_widget = tkintermapview.TkinterMapView(parent, corner_radius=12)
            self.map_widget.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 8))
            self.map_widget.set_position(3.575, 98.675); self.map_widget.set_zoom(12)
            self.map_widget.set_tile_server("https://a.tile.openstreetmap.org/{z}/{x}/{y}.png")
            self.map_widget.add_right_click_menu_command(label="Salin koordinat (klik kanan)", command=self._map_right_click, pass_coords=True)
            self._map_note = ctk.CTkLabel(parent, text="© OpenStreetMap contributors · koneksi internet diperlukan untuk memuat tile.", text_color=COLORS["muted"], font=ctk.CTkFont(size=9))
        else:
            self.map_widget = None
            placeholder = ctk.CTkFrame(parent, fg_color="#EDF3F0", corner_radius=12)
            placeholder.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 8))
            placeholder.grid_columnconfigure(0, weight=1); placeholder.grid_rowconfigure(0, weight=1)
            inner = ctk.CTkFrame(placeholder, fg_color="transparent")
            inner.grid(row=0, column=0)
            ctk.CTkLabel(inner, text="◎", font=ctk.CTkFont(size=58), text_color=COLORS["green"]).pack()
            ctk.CTkLabel(inner, text="Panel peta interaktif", font=ctk.CTkFont(size=18, weight="bold"), text_color=COLORS["text"]).pack(pady=4)
            ctk.CTkLabel(inner, text="Pasang tkintermapview untuk menampilkan peta\nlangsung di dalam aplikasi.", justify="center", text_color=COLORS["muted"]).pack(pady=4)
            ctk.CTkButton(inner, text="Buka OpenStreetMap", command=self.open_map_full).pack(pady=9)
            self._map_note = ctk.CTkLabel(parent, text="Peta © OpenStreetMap contributors · peta browser tetap dapat dibuka.", text_color=COLORS["muted"], font=ctk.CTkFont(size=9))
        self._map_note.grid(row=2, column=0, sticky="w", padx=15, pady=(0, 9))

    def _show_map_detail(self, umkm_id):
        row = self.umkm.get(umkm_id)
        if row: self.show_detail(row)

    def _map_right_click(self, coords):
        self.clipboard_clear(); self.clipboard_append(f"{coords[0]:.6f}, {coords[1]:.6f}")
        messagebox.showinfo("Koordinat", f"Koordinat disalin: {coords[0]:.6f}, {coords[1]:.6f}")

    def _map_rows(self, rows):
        if not self.map_widget: return
        try:
            self.map_widget.delete_all_marker()
        except Exception:
            return
        if not rows: return
        for item in rows:
            label = f"{item['name']} · {item['category_name']}"
            try: self.map_widget.set_marker(float(item["latitude"]), float(item["longitude"]), text=label, command=lambda marker, uid=item["id"]: self._show_map_detail(uid))
            except Exception: pass
        first = rows[0]
        self.map_widget.set_position(float(first["latitude"]), float(first["longitude"]))
        self.map_widget.set_zoom(12 if len(rows) > 1 else 15)

    def _fetch_explore(self, favorites=False):
        catname = getattr(self, "category_var", None).get() if hasattr(self, "category_var") else "Semua kategori"
        cat_id = next((c["id"] for c in self.categories.list_all() if c["name"] == catname), None)
        search = self.search_entry.get() if hasattr(self, "search_entry") and self.search_entry.winfo_exists() else ""
        area = self.area_var.get() if hasattr(self, "area_var") else ""
        sort_key = {"Nama A–Z":"name", "Terbaru":"newest", "Kategori":"category", "Wilayah":"area"}.get(self.sort_var.get() if hasattr(self, "sort_var") else "Nama A–Z", "name")
        return self.umkm.list_umkm(search, cat_id, area, sort_key, favorites_only=favorites)

    def refresh_explore(self):
        if not hasattr(self, "results_frame") or not self.results_frame.winfo_exists(): return
        rows = self._fetch_explore(favorites=(self.current_page == "favorites"))
        for w in self.results_frame.winfo_children(): w.destroy()
        self.result_label.configure(text=f"{len(rows)} UMKM ditemukan")
        if not rows:
            ctk.CTkLabel(self.results_frame, text="Belum ada UMKM yang cocok.\nCoba ubah kata kunci atau filter wilayah.", text_color=COLORS["muted"], justify="center").pack(pady=60)
        for row in rows: self._umkm_card(self.results_frame, row)
        self._map_rows(rows)

    def _umkm_card(self, parent, row):
        card = ctk.CTkFrame(parent, fg_color="white", corner_radius=13, border_width=1, border_color=COLORS["border"])
        card.pack(fill="x", pady=(0, 10), padx=2)
        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=13, pady=(11, 4))
        ctk.CTkLabel(top, text=row["category_name"].upper(), text_color=COLORS["green"], fg_color=COLORS["mint"], corner_radius=8, font=ctk.CTkFont(size=9, weight="bold"), padx=8, pady=4).pack(side="left")
        ctk.CTkButton(top, text="♥" if row.get("is_favorite") else "♡", width=30, height=27, fg_color="transparent", hover_color=COLORS["mint"], text_color=COLORS["red"], command=lambda r=row: self._toggle_favorite(r["id"])).pack(side="right")
        name = ctk.CTkLabel(card, text=row["name"], text_color=COLORS["text"], font=ctk.CTkFont(size=15, weight="bold"), anchor="w")
        name.pack(fill="x", padx=13, pady=(0, 3))
        ctk.CTkLabel(card, text=f"⌖  {row['district']}, {row['city']}  ·  {row['address']}", text_color=COLORS["muted"], font=ctk.CTkFont(size=10), anchor="w", wraplength=400).pack(fill="x", padx=13)
        ctk.CTkLabel(card, text=(row.get("description") or "Belum ada deskripsi.")[:110], text_color="#53645D", font=ctk.CTkFont(size=11), anchor="w", justify="left", wraplength=410).pack(fill="x", padx=13, pady=(6, 7))
        bottom = ctk.CTkFrame(card, fg_color="transparent")
        bottom.pack(fill="x", padx=13, pady=(0, 11))
        ctk.CTkLabel(bottom, text=row.get("price_range") or "Harga hubungi pemilik", text_color=COLORS["green_dark"], font=ctk.CTkFont(size=10, weight="bold")).pack(side="left")
        ctk.CTkButton(bottom, text="Detail & lokasi  →", width=115, height=28, font=ctk.CTkFont(size=10), command=lambda r=row: self.show_detail(r)).pack(side="right")

    def _toggle_favorite(self, umkm_id):
        state = self.umkm.toggle_favorite(umkm_id)
        if self.current_page == "favorites": self.show_favorites()
        elif hasattr(self, "results_frame"): self.refresh_explore()

    def show_detail(self, row):
        self.selected_umkm = row
        win = ctk.CTkToplevel(self); win.title(row["name"]); win.geometry("560x700"); win.minsize(520, 650); win.transient(self)
        ctk.CTkFrame(win, fg_color=COLORS["navy"], height=105, corner_radius=0).pack(fill="x")
        ctk.CTkLabel(win, text=row["category_name"].upper(), text_color=COLORS["green"], fg_color=COLORS["mint"], corner_radius=8, font=ctk.CTkFont(size=10, weight="bold"), padx=10, pady=5).pack(anchor="w", padx=24, pady=(18, 7))
        ctk.CTkLabel(win, text=row["name"], text_color=COLORS["text"], font=ctk.CTkFont(size=23, weight="bold"), wraplength=475).pack(anchor="w", padx=24)
        info = ctk.CTkFrame(win, fg_color="white", corner_radius=14)
        info.pack(fill="both", expand=True, padx=18, pady=15)
        image_value = row.get("image_path", "")
        if image_value:
            image_path = Path(image_value)
            if not image_path.is_absolute(): image_path = Path(__file__).resolve().parents[1] / image_path
            if image_path.exists():
                try:
                    photo = Image.open(image_path).convert("RGB")
                    photo.thumbnail((470, 150))
                    display_image = ctk.CTkImage(light_image=photo, dark_image=photo, size=photo.size)
                    ctk.CTkLabel(info, text="", image=display_image).pack(pady=(12, 2))
                    win._umkm_image_ref = display_image
                except Exception:
                    pass
        fields = [("Deskripsi", row.get("description") or "Belum tersedia"), ("Alamat", row["address"]), ("Wilayah", f"{row.get('village','')}, {row['district']}, {row['city']}"), ("Jam operasional", row.get("opening_hours") or "Belum tersedia"), ("Kisaran harga", row.get("price_range") or "Hubungi pemilik"), ("Telepon", row.get("phone") or "Belum tersedia"), ("Koordinat", f"{row['latitude']:.6f}, {row['longitude']:.6f}")]
        for label, value in fields:
            group = ctk.CTkFrame(info, fg_color="transparent"); group.pack(fill="x", padx=18, pady=7)
            ctk.CTkLabel(group, text=label.upper(), text_color=COLORS["muted"], font=ctk.CTkFont(size=9, weight="bold")).pack(anchor="w")
            ctk.CTkLabel(group, text=value, text_color=COLORS["text"], font=ctk.CTkFont(size=12), anchor="w", justify="left", wraplength=455).pack(anchor="w", pady=(2, 0))
        actions = ctk.CTkFrame(win, fg_color="transparent"); actions.pack(fill="x", padx=18, pady=(0, 15))
        ctk.CTkButton(actions, text="Lihat di Peta", command=lambda: self._open_osm(row), width=130).pack(side="left", padx=4)
        ctk.CTkButton(actions, text="Hubungi / WhatsApp", fg_color="#23836D", command=lambda: self._contact(row), width=160).pack(side="left", padx=4)
        ctk.CTkButton(actions, text="Tutup", fg_color="#E8EFEB", text_color=COLORS["text"], hover_color="#DCE7E1", command=win.destroy, width=85).pack(side="right", padx=4)

    def _open_osm(self, row):
        url = f"https://www.openstreetmap.org/?mlat={row['latitude']}&mlon={row['longitude']}#map=18/{row['latitude']}/{row['longitude']}"
        webbrowser.open(url)

    def open_map_full(self):
        rows = self._fetch_explore() if self.current_page != "favorites" else self.umkm.list_umkm(favorites_only=True)
        if rows:
            r = rows[0]; webbrowser.open(f"https://www.openstreetmap.org/?mlat={r['latitude']}&mlon={r['longitude']}#map=13/{r['latitude']}/{r['longitude']}")
        else: webbrowser.open("https://www.openstreetmap.org/#map=12/3.575/98.675")

    def _contact(self, row):
        phone = ''.join(ch for ch in row.get("phone", "") if ch.isdigit())
        if not phone:
            messagebox.showinfo("Kontak", "Nomor kontak belum tersedia."); return
        if phone.startswith("0"): phone = "62" + phone[1:]
        webbrowser.open(f"https://wa.me/{phone}")

    def show_favorites(self):
        self.current_page = "favorites"; self.map_widget = None; self._set_header("UMKM Favoritmu"); self._clear()
        self.content.grid_rowconfigure(1, weight=1)
        self._section_title(self.content, "UMKM Favorit", "Daftar usaha yang kamu simpan di perangkat ini.")
        ctk.CTkLabel(self.content, text="Pilih ikon hati pada kartu UMKM untuk menambah atau menghapus favorit.", text_color=COLORS["muted"]).pack(anchor="w", pady=(7, 12))
        self.results_frame = ctk.CTkScrollableFrame(self.content, fg_color="transparent")
        self.results_frame.pack(fill="both", expand=True)
        rows = self.umkm.list_umkm(favorites_only=True)
        if not rows: ctk.CTkLabel(self.results_frame, text="Belum ada UMKM favorit.", text_color=COLORS["muted"]).pack(pady=70)
        for row in rows: self._umkm_card(self.results_frame, row)

    def show_map(self):
        self.current_page = "map"; self.map_widget = None; self._set_header("Peta Sebaran UMKM"); self._clear()
        self.content.grid_rowconfigure(1, weight=1); self.content.grid_columnconfigure(0, weight=1)
        self._section_title(self.content, "Peta Sebaran UMKM", "Lokasi usaha yang tercatat pada database aplikasi.")
        frame = ctk.CTkFrame(self.content, fg_color="white", corner_radius=16)
        frame.pack(fill="both", expand=True, pady=(15, 0)); frame.grid_rowconfigure(0, weight=1); frame.grid_columnconfigure(0, weight=1)
        if MAP_AVAILABLE:
            self.map_widget = tkintermapview.TkinterMapView(frame, corner_radius=12)
            self.map_widget.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
            rows = self.umkm.list_umkm(); self._map_rows(rows)
        else:
            ctk.CTkLabel(frame, text="Peta interaktif tersedia setelah tkintermapview dipasang.\nPeta lokasi dapat dibuka melalui OpenStreetMap.", justify="center", text_color=COLORS["muted"]).grid(row=0, column=0)
            ctk.CTkButton(frame, text="Buka OpenStreetMap", command=self.open_map_full).grid(row=1, column=0, pady=12)

    def show_dashboard(self):
        self.current_page = "dashboard"; self._set_header("Dashboard Pengelolaan UMKM"); self._clear()
        self.content.grid_columnconfigure(0, weight=1)
        summary = self.reports.summary()
        self._section_title(self.content, "Ringkasan Peta UMKM", "Pantau jumlah usaha, kategori, dan cakupan wilayah yang terdata.")
        stats = ctk.CTkFrame(self.content, fg_color="transparent"); stats.pack(fill="x", pady=18)
        for i, (label, value, icon, color) in enumerate([("Total UMKM",summary["total"],"⌂",COLORS["green"]),("Kategori Aktif",summary["categories"],"◈",COLORS["blue"]),("Kecamatan",summary["districts"],"◎",COLORS["orange"]),("Favorit",len(self.umkm.favorite_ids()),"♡",COLORS["red"]) ]):
            stats.grid_columnconfigure(i, weight=1)
            card = ctk.CTkFrame(stats, fg_color="white", corner_radius=14); card.grid(row=0,column=i,sticky="ew",padx=(0 if i==0 else 8,0))
            ctk.CTkLabel(card,text=icon,text_color=color,font=ctk.CTkFont(size=25)).pack(anchor="w",padx=16,pady=(14,1))
            ctk.CTkLabel(card,text=str(value),text_color=COLORS["text"],font=ctk.CTkFont(size=25,weight="bold")).pack(anchor="w",padx=16)
            ctk.CTkLabel(card,text=label,text_color=COLORS["muted"],font=ctk.CTkFont(size=11)).pack(anchor="w",padx=16,pady=(0,14))
        lower = ctk.CTkFrame(self.content, fg_color="transparent"); lower.pack(fill="both",expand=True)
        lower.grid_columnconfigure((0,1),weight=1); lower.grid_rowconfigure(0,weight=1)
        self._simple_bar_panel(lower, "UMKM per Kategori", summary["top_categories"], "name", "total", 0)
        self._simple_bar_panel(lower, "Sebaran per Kecamatan", summary["top_areas"], "district", "total", 1)
        ctk.CTkLabel(self.content, text="Data demo menggunakan titik koordinat ilustratif. Verifikasi lokasi sebelum digunakan sebagai direktori publik.", text_color=COLORS["muted"], font=ctk.CTkFont(size=10)).pack(anchor="w", pady=(10,0))

    def _simple_bar_panel(self, parent, title, rows, namekey, valuekey, col):
        panel = ctk.CTkFrame(parent, fg_color="white", corner_radius=15); panel.grid(row=0,column=col,sticky="nsew",padx=(0,8) if col==0 else (8,0),pady=2)
        ctk.CTkLabel(panel,text=title,text_color=COLORS["text"],font=ctk.CTkFont(size=15,weight="bold")).pack(anchor="w",padx=18,pady=(16,12))
        maxv = max([r[valuekey] for r in rows], default=1) or 1
        for r in rows:
            line = ctk.CTkFrame(panel,fg_color="transparent"); line.pack(fill="x",padx=18,pady=7)
            ctk.CTkLabel(line,text=str(r[namekey]),text_color=COLORS["text"],font=ctk.CTkFont(size=11)).pack(anchor="w")
            barbg = ctk.CTkFrame(line,fg_color="#EAF1ED",height=9,corner_radius=6); barbg.pack(fill="x",pady=(4,0))
            fill = ctk.CTkFrame(barbg,fg_color=COLORS["green"],height=9,corner_radius=6,width=max(8,int(340*r[valuekey]/maxv))); fill.place(x=0,y=0)
            ctk.CTkLabel(line,text=str(r[valuekey]),text_color=COLORS["muted"],font=ctk.CTkFont(size=10)).pack(anchor="e")

    def show_manage(self):
        self.current_page = "manage"; self._set_header("Kelola Data UMKM"); self._clear()
        self.content.grid_columnconfigure(0,weight=1); self.content.grid_rowconfigure(2,weight=1)
        top=ctk.CTkFrame(self.content,fg_color="transparent"); top.pack(fill="x")
        self._section_title(top,"Data UMKM","Tambah, perbarui, atau nonaktifkan data usaha lokal.")
        actions=ctk.CTkFrame(top,fg_color="transparent"); actions.pack(side="right",anchor="e")
        ctk.CTkButton(actions,text="＋ Tambah UMKM",command=self.open_umkm_form).pack(side="left",padx=4)
        ctk.CTkButton(actions,text="Ekspor CSV",fg_color=COLORS["blue"],command=self.export_csv).pack(side="left",padx=4)
        searchrow=ctk.CTkFrame(self.content,fg_color="white",corner_radius=12); searchrow.pack(fill="x",pady=14)
        self.admin_search=ctk.CTkEntry(searchrow,placeholder_text="Cari nama, kategori, kecamatan…",height=36,width=330);self.admin_search.pack(side="left",padx=12,pady=10)
        self.admin_search.bind("<Return>",lambda e:self.refresh_manage())
        ctk.CTkButton(searchrow,text="Cari",width=80,command=self.refresh_manage).pack(side="left",padx=4)
        self.manage_count=ctk.CTkLabel(searchrow,text="",text_color=COLORS["muted"]);self.manage_count.pack(side="right",padx=14)
        tablebox=ctk.CTkFrame(self.content,fg_color="white",corner_radius=12);tablebox.pack(fill="both",expand=True)
        cols=("id","name","category_name","district","city","phone")
        self.tree=ttk.Treeview(tablebox,columns=cols,show="headings",height=15)
        headings={"id":"ID","name":"Nama UMKM","category_name":"Kategori","district":"Kecamatan","city":"Kota","phone":"Kontak"}
        widths={"id":48,"name":220,"category_name":145,"district":130,"city":90,"phone":120}
        for c in cols:self.tree.heading(c,text=headings[c]);self.tree.column(c,width=widths[c],anchor="w")
        y=ttk.Scrollbar(tablebox,orient="vertical",command=self.tree.yview);self.tree.configure(yscrollcommand=y.set)
        self.tree.pack(side="left",fill="both",expand=True,padx=(10,0),pady=10);y.pack(side="right",fill="y",pady=10,padx=(0,8))
        footer=ctk.CTkFrame(self.content,fg_color="transparent");footer.pack(fill="x",pady=(12,0))
        ctk.CTkButton(footer,text="Edit Data",fg_color=COLORS["blue"],command=self.edit_selected).pack(side="left",padx=(0,7))
        ctk.CTkButton(footer,text="Hapus / Nonaktifkan",fg_color=COLORS["red"],hover_color="#A74747",command=self.delete_selected).pack(side="left",padx=7)
        ctk.CTkButton(footer,text="Lihat Lokasi",fg_color=COLORS["green"],command=self.focus_selected_map).pack(side="left",padx=7)
        self.refresh_manage()

    def refresh_manage(self):
        if not hasattr(self,"tree") or not self.tree.winfo_exists():return
        for i in self.tree.get_children():self.tree.delete(i)
        search=self.admin_search.get().strip() if hasattr(self,"admin_search") else ""
        rows=self.umkm.list_umkm(search=search)
        for r in rows:self.tree.insert("","end",iid=str(r["id"]),values=(r["id"],r["name"],r["category_name"],r["district"],r["city"],r["phone"]))
        self.manage_count.configure(text=f"{len(rows)} data aktif")

    def _selected_id(self):
        sel=self.tree.selection() if hasattr(self,"tree") else ()
        if not sel:messagebox.showwarning("Pilih Data","Pilih satu baris UMKM terlebih dahulu.");return None
        return int(sel[0])

    def edit_selected(self):
        umkm_id=self._selected_id()
        if umkm_id:self.open_umkm_form(self.umkm.get(umkm_id))

    def delete_selected(self):
        umkm_id=self._selected_id()
        if not umkm_id:return
        row=self.umkm.get(umkm_id)
        if messagebox.askyesno("Konfirmasi",f"Nonaktifkan UMKM '{row['name']}'? Data tidak dihapus permanen."):
            try:self.umkm.delete(umkm_id,self.current_user.id);self.refresh_manage();messagebox.showinfo("Berhasil","Data UMKM dinonaktifkan.")
            except Exception as e:messagebox.showerror("Gagal",str(e))

    def focus_selected_map(self):
        umkm_id=self._selected_id()
        if not umkm_id:return
        row=self.umkm.get(umkm_id)
        self.current_page="explore";self.navigate("explore")
        # After creating new page, open selected location on the map panel.
        if self.map_widget:
            self.map_widget.set_position(row["latitude"],row["longitude"]);self.map_widget.set_zoom(17)
            self.map_widget.set_marker(row["latitude"],row["longitude"],text=row["name"])
        else:self._open_osm(row)

    def _prepare_image_path(self, selected_path):
        if not selected_path:
            return ""
        base_dir = Path(__file__).resolve().parents[1]
        source = Path(selected_path)
        if not source.is_absolute():
            candidate = base_dir / source
            return str(source) if candidate.exists() else ""
        if not source.exists() or not source.is_file():
            return ""
        target_dir = base_dir / "assets" / "umkm"
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / f"umkm_{uuid.uuid4().hex[:12]}{source.suffix.lower()}"
        shutil.copy2(source, target)
        return str(target.relative_to(base_dir))

    def open_umkm_form(self, existing=None):
        win=ctk.CTkToplevel(self);win.title("Edit UMKM" if existing else "Tambah UMKM Baru");win.geometry("720x790");win.minsize(680,700);win.transient(self);win.grab_set()
        win.grid_columnconfigure((0,1),weight=1)
        ctk.CTkLabel(win,text="Perbarui Data UMKM" if existing else "Daftarkan UMKM Baru",font=ctk.CTkFont(size=22,weight="bold"),text_color=COLORS["text"]).grid(row=0,column=0,columnspan=2,sticky="w",padx=24,pady=(20,4))
        ctk.CTkLabel(win,text="Masukkan informasi yang benar agar lokasi mudah ditemukan.",text_color=COLORS["muted"]).grid(row=1,column=0,columnspan=2,sticky="w",padx=24,pady=(0,15))
        fields={}
        def entry(label,key,row,col=0,placeholder=""):
            ctk.CTkLabel(win,text=label,text_color=COLORS["text"],font=ctk.CTkFont(size=11,weight="bold")).grid(row=row,column=col,sticky="w",padx=(24 if col==0 else 12,8),pady=(6,1))
            e=ctk.CTkEntry(win,height=36,placeholder_text=placeholder)
            e.grid(row=row+1,column=col,sticky="ew",padx=(24 if col==0 else 12,12 if col==0 else 24),pady=(0,4));fields[key]=e
            if existing and existing.get(key) is not None:e.insert(0,str(existing[key]))
        entry("Nama UMKM *","name",2,0,"Contoh: Dapur Rasa")
        entry("Alamat lengkap *","address",2,1,"Nama jalan dan nomor")
        ctk.CTkLabel(win,text="Kategori *",text_color=COLORS["text"],font=ctk.CTkFont(size=11,weight="bold")).grid(row=4,column=0,sticky="w",padx=24,pady=(6,1))
        cats=self.categories.list_all();catnames=[c["name"] for c in cats]
        catvar=ctk.StringVar(value=(existing["category_name"] if existing and existing.get("category_name") else (catnames[0] if catnames else "")))
        ctk.CTkOptionMenu(win,values=catnames or ["Belum ada kategori"],variable=catvar,height=36).grid(row=5,column=0,sticky="ew",padx=(24,12),pady=(0,4))
        entry("Kelurahan / Desa","village",4,1,"Opsional")
        entry("Kecamatan *","district",6,0,"Contoh: Medan Baru")
        entry("Kota / Kabupaten *","city",6,1,"Contoh: Medan")
        entry("Latitude *","latitude",8,0,"Contoh: 3.58")
        entry("Longitude *","longitude",8,1,"Contoh: 98.66")
        entry("Nomor kontak / WhatsApp","phone",10,0,"08xxxxxxxxxx")
        entry("Jam operasional","opening_hours",10,1,"08.00–20.00")
        entry("Kisaran harga","price_range",12,0,"Rp10.000–Rp30.000")
        ctk.CTkLabel(win,text="Gambar (opsional)",text_color=COLORS["text"],font=ctk.CTkFont(size=11,weight="bold")).grid(row=12,column=1,sticky="w",padx=(12,8),pady=(6,1))
        image_var=tk.StringVar(master=win, value=existing.get("image_path", "") if existing else "")
        fields["image_path"]=image_var
        image_label=ctk.CTkLabel(win,text=(Path(image_var.get()).name if image_var.get() else "Belum ada gambar dipilih"),text_color=COLORS["muted"],anchor="w")
        image_label.grid(row=13,column=1,sticky="ew",padx=(12,12),pady=(0,4))
        def pick_image():
            path=filedialog.askopenfilename(filetypes=[("Gambar","*.png *.jpg *.jpeg *.webp")])
            if path:image_var.set(path);image_label.configure(text=Path(path).name)
        ctk.CTkButton(win,text="Pilih Gambar",width=110,height=30,command=pick_image).grid(row=14,column=1,sticky="e",padx=24,pady=2)
        ctk.CTkLabel(win,text="Deskripsi usaha",text_color=COLORS["text"],font=ctk.CTkFont(size=11,weight="bold")).grid(row=15,column=0,columnspan=2,sticky="w",padx=24,pady=(6,2))
        desc=ctk.CTkTextbox(win,height=85);desc.grid(row=16,column=0,columnspan=2,sticky="ew",padx=24,pady=(0,8))
        if existing:desc.insert("1.0",existing.get("description", ""))
        def choose_coords():
            if not MAP_AVAILABLE:
                messagebox.showinfo("Koordinat","Pasang tkintermapview untuk memilih titik langsung di peta. Kamu tetap bisa mengisi latitude dan longitude secara manual.");return
            picker=ctk.CTkToplevel(win);picker.title("Pilih Titik Lokasi");picker.geometry("600x500");picker.transient(win);picker.grab_set()
            ctk.CTkLabel(picker,text="Klik kanan pada peta untuk memilih koordinat.",text_color=COLORS["muted"]).pack(pady=8)
            mv=tkintermapview.TkinterMapView(picker);mv.pack(fill="both",expand=True,padx=12,pady=8);mv.set_position(3.575,98.675);mv.set_zoom(12)
            coordlabel=ctk.CTkLabel(picker,text="Belum ada titik dipilih");coordlabel.pack(pady=5)
            selected={"lat":None,"lon":None}
            def callback(coords):selected["lat"],selected["lon"]=coords;coordlabel.configure(text=f"{coords[0]:.6f}, {coords[1]:.6f}")
            mv.add_right_click_menu_command(label="Gunakan titik ini",command=callback,pass_coords=True)
            def apply():
                if selected["lat"] is None:messagebox.showwarning("Pilih titik","Klik kanan pada lokasi yang dipilih terlebih dahulu.");return
                fields["latitude"].delete(0,"end");fields["latitude"].insert(0,f"{selected['lat']:.6f}")
                fields["longitude"].delete(0,"end");fields["longitude"].insert(0,f"{selected['lon']:.6f}");picker.destroy()
            ctk.CTkButton(picker,text="Gunakan Koordinat",command=apply).pack(pady=10)
        ctk.CTkButton(win,text="◎ Pilih Koordinat di Peta",fg_color=COLORS["blue"],command=choose_coords).grid(row=17,column=0,sticky="w",padx=24,pady=7)
        ctk.CTkLabel(win,text="* Wajib diisi. Koordinat menentukan posisi pin pada peta.",text_color=COLORS["muted"],font=ctk.CTkFont(size=10)).grid(row=18,column=0,columnspan=2,sticky="w",padx=24,pady=(3,7))
        def save():
            try:
                chosen=next(c["id"] for c in cats if c["name"]==catvar.get())
                data={k:v.get().strip() for k,v in fields.items()};data["category_id"]=chosen;data["description"]=desc.get("1.0","end").strip()
                data["image_path"]=self._prepare_image_path(data.get("image_path", ""))
                if existing:self.umkm.update(existing["id"],data,self.current_user.id)
                else:self.umkm.create(data,self.current_user.id)
                win.destroy();self.refresh_manage();messagebox.showinfo("Berhasil","Data UMKM berhasil disimpan.")
            except (ValueError,StopIteration) as e:messagebox.showerror("Periksa Data",str(e) or "Pilih kategori yang tersedia.")
            except Exception as e:messagebox.showerror("Gagal Menyimpan",str(e))
        buttons=ctk.CTkFrame(win,fg_color="transparent");buttons.grid(row=19,column=0,columnspan=2,sticky="e",padx=24,pady=(8,18))
        ctk.CTkButton(buttons,text="Batal",fg_color="#E8EFEB",text_color=COLORS["text"],hover_color="#DCE7E1",command=win.destroy).pack(side="left",padx=5)
        ctk.CTkButton(buttons,text="Simpan UMKM",command=save,width=130).pack(side="left",padx=5)

    def show_categories(self):
        self.current_page="categories";self._set_header("Kelola Kategori UMKM");self._clear()
        self._section_title(self.content,"Kategori Usaha","Kategori membantu pengguna menemukan UMKM sesuai kebutuhan.")
        top=ctk.CTkFrame(self.content,fg_color="white",corner_radius=13);top.pack(fill="x",pady=15)
        self.new_category=ctk.CTkEntry(top,placeholder_text="Nama kategori baru…",width=280,height=38);self.new_category.pack(side="left",padx=13,pady=13)
        self.new_category_desc=ctk.CTkEntry(top,placeholder_text="Keterangan singkat (opsional)",width=350,height=38);self.new_category_desc.pack(side="left",padx=5,pady=13)
        ctk.CTkButton(top,text="＋ Tambah Kategori",command=self.add_category).pack(side="left",padx=10)
        self.category_list=ctk.CTkScrollableFrame(self.content,fg_color="transparent");self.category_list.pack(fill="both",expand=True)
        self.refresh_categories()

    def refresh_categories(self):
        if not hasattr(self,"category_list") or not self.category_list.winfo_exists():return
        for w in self.category_list.winfo_children():w.destroy()
        for cat in self.categories.list_all():
            row=ctk.CTkFrame(self.category_list,fg_color="white",corner_radius=12);row.pack(fill="x",pady=5)
            ctk.CTkFrame(row,fg_color=cat["color"],width=8,corner_radius=4).pack(side="left",fill="y",padx=(12,10),pady=12)
            text=ctk.CTkFrame(row,fg_color="transparent");text.pack(side="left",fill="x",expand=True,pady=10)
            ctk.CTkLabel(text,text=cat["name"],text_color=COLORS["text"],font=ctk.CTkFont(size=14,weight="bold")).pack(anchor="w")
            ctk.CTkLabel(text,text=cat["description"],text_color=COLORS["muted"],font=ctk.CTkFont(size=10)).pack(anchor="w")
            ctk.CTkButton(row,text="Nonaktifkan",width=95,height=30,fg_color="#F9EAEA",text_color=COLORS["red"],hover_color="#F1DADA",command=lambda x=cat:self.deactivate_category(x)).pack(side="right",padx=14)

    def add_category(self):
        try:self.categories.add(self.new_category.get(),self.new_category_desc.get());self.new_category.delete(0,"end");self.new_category_desc.delete(0,"end");self.refresh_categories();messagebox.showinfo("Berhasil","Kategori baru ditambahkan.")
        except Exception as e:messagebox.showerror("Gagal",str(e))

    def deactivate_category(self,cat):
        if not messagebox.askyesno("Konfirmasi",f"Nonaktifkan kategori {cat['name']}?"):return
        try:self.categories.deactivate(cat["id"]);self.refresh_categories()
        except Exception as e:messagebox.showerror("Tidak dapat dinonaktifkan",str(e))

    def show_reports(self):
        self.current_page="reports";self._set_header("Laporan & Ekspor Data");self._clear()
        self._section_title(self.content,"Laporan Direktori UMKM","Ringkasan dan unduh data untuk dokumentasi atau pengolahan lebih lanjut.")
        summary=self.reports.summary()
        panel=ctk.CTkFrame(self.content,fg_color="white",corner_radius=14);panel.pack(fill="x",pady=18)
        for label,value in [("Total UMKM aktif",summary["total"]),("Kategori digunakan",summary["categories"]),("Kecamatan tercakup",summary["districts"])]:
            cell=ctk.CTkFrame(panel,fg_color="transparent");cell.pack(side="left",expand=True,fill="x",padx=12,pady=20)
            ctk.CTkLabel(cell,text=str(value),font=ctk.CTkFont(size=28,weight="bold"),text_color=COLORS["green"]).pack()
            ctk.CTkLabel(cell,text=label,text_color=COLORS["muted"]).pack()
        ctk.CTkLabel(self.content,text="Ekspor seluruh UMKM aktif dalam format CSV (dapat dibuka dengan Excel).",text_color=COLORS["muted"]).pack(anchor="w",pady=(10,4))
        ctk.CTkButton(self.content,text="⇩  Ekspor Data UMKM ke CSV",width=260,height=42,command=self.export_csv).pack(anchor="w",pady=7)
        ctk.CTkLabel(self.content,text="Catatan: aplikasi belum mengumpulkan rating, transaksi, atau jumlah pengunjung. Angka statistik hanya berdasarkan data UMKM yang tersimpan.",text_color=COLORS["muted"],wraplength=760,justify="left").pack(anchor="w",pady=15)

    def export_csv(self):
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV","*.csv")],initialfile="data_umkm.csv")
        if not path:return
        try:
            count=self.reports.export_csv(path);messagebox.showinfo("Ekspor Berhasil",f"{count} data UMKM berhasil diekspor ke:\n{path}")
        except Exception as e:messagebox.showerror("Ekspor Gagal",str(e))


def run_app():
    app=PetaUMKMApp();app.mainloop()
