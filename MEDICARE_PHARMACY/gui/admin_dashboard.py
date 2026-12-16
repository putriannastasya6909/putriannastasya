from tkinter import filedialog, messagebox
from typing import Callable
import customtkinter as ctk
from models import Admin
from services import (
    AuthService,
    ImageManager,
    OrderService,
    ProductService,
    ReportService,
    StockService,
)
from .theme import COLORS, format_rupiah


class StockFrame(ctk.CTkFrame):
    """Halaman manajemen stok masuk/keluar oleh Administrator."""

    def __init__(
        self,
        master,
        admin: Admin,
        product_service: ProductService,
        stock_service: StockService,
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self._admin = admin
        self._product_service = product_service
        self._stock_service = stock_service

        form = ctk.CTkFrame(self, fg_color=COLORS["card"], corner_radius=12)
        form.pack(fill="x", pady=(0, 12))

        self._products = self._product_service.list_products(active_only=False)
        self._prod_map = {f"{p.id} - {p.name} (Stok: {p.stock})": p for p in self._products}
        keys = list(self._prod_map.keys()) or ["Belum ada produk"]

        self.prod_menu = ctk.CTkOptionMenu(form, values=keys, width=320)
        self.prod_menu.pack(side="left", padx=12, pady=12)

        self.type_menu = ctk.CTkOptionMenu(form, values=["IN", "OUT"], width=90)
        self.type_menu.pack(side="left", padx=6)

        self.qty_entry = ctk.CTkEntry(form, placeholder_text="Jumlah", width=90)
        self.qty_entry.insert(0, "10")
        self.qty_entry.pack(side="left", padx=6)

        self.reason_entry = ctk.CTkEntry(
            form, placeholder_text="Keterangan pergerakan stok", width=220
        )
        self.reason_entry.insert(0, "Penyesuaian gudang")
        self.reason_entry.pack(side="left", padx=6)

        ctk.CTkButton(
            form,
            text="Simpan Stok",
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self._apply_stock,
        ).pack(side="left", padx=10)

        self.log_scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["card"], corner_radius=12
        )
        self.log_scroll.pack(fill="both", expand=True)
        self._refresh_logs()

    def _apply_stock(self) -> None:
        prod = self._prod_map.get(self.prod_menu.get())
        if not prod:
            return
        try:
            qty = int(self.qty_entry.get())
            new_stock = self._stock_service.adjust_stock(
                product_id=prod.id,
                movement_type=self.type_menu.get(),
                quantity=qty,
                reason=self.reason_entry.get(),
                actor_name=self._admin.full_name,
            )
            messagebox.showinfo(
                "Stok Diperbarui",
                f"Stok '{prod.name}' kini {new_stock} unit.",
            )
            self._refresh_logs()
        except Exception as exc:
            messagebox.showerror("Error Stok", str(exc))

    def _refresh_logs(self) -> None:
        for w in self.log_scroll.winfo_children():
            w.destroy()
        for mv in self._stock_service.list_movements():
            ctk.CTkLabel(
                self.log_scroll,
                text=(
                    f"[{mv.created_at}] {mv.movement_type} {mv.quantity} unit — "
                    f"{mv.product_name} ({mv.previous_stock} → {mv.new_stock}) | {mv.reason}"
                ),
                font=("DM Sans", 12),
                text_color=COLORS["text_primary"],
            ).pack(anchor="w", padx=14, pady=4)


class AdminDashboard(ctk.CTkFrame):
    """Dashboard Administrator dengan sidebar terpisah."""

    def __init__(
        self,
        master,
        admin: Admin,
        auth_service: AuthService,
        product_service: ProductService,
        order_service: OrderService,
        stock_service: StockService,
        report_service: ReportService,
        image_manager: ImageManager,
        on_logout: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color=COLORS["background"])
        self._admin = admin
        self._auth_service = auth_service
        self._product_service = product_service
        self._order_service = order_service
        self._stock_service = stock_service
        self._report_service = report_service
        self._image_manager = image_manager

        sidebar = ctk.CTkFrame(
            self, fg_color=COLORS["sidebar"], width=220, corner_radius=0
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="MEDICARE ADMIN",
            font=("Plus Jakarta Sans", 16, "bold"),
            text_color="#FFFFFF",
        ).pack(padx=16, pady=(20, 4))
        ctk.CTkLabel(
            sidebar,
            text=admin.full_name,
            font=("DM Sans", 11),
            text_color="#94A3B8",
        ).pack(padx=16, pady=(0, 16))

        for label, key in [
            ("Dashboard", "home"),
            ("Kelola Produk", "products"),
            ("Kategori", "categories"),
            ("Manajemen Stok", "stock"),
            ("Pesanan", "orders"),
            ("Data Customer", "customers"),
            ("Laporan & CSV", "reports"),
        ]:
            ctk.CTkButton(
                sidebar,
                text=label,
                anchor="w",
                fg_color="transparent",
                hover_color="#334155",
                text_color="#E2E8F0",
                command=lambda k=key: self._show_tab(k),
            ).pack(fill="x", padx=12, pady=3)

        ctk.CTkButton(
            sidebar,
            text="Logout",
            fg_color=COLORS["danger"],
            command=on_logout,
        ).pack(side="bottom", fill="x", padx=12, pady=16)

        self.workspace = ctk.CTkFrame(self, fg_color="transparent")
        self.workspace.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        self._show_tab("home")

    def _clear(self) -> None:
        for w in self.workspace.winfo_children():
            w.destroy()

    def _show_tab(self, tab: str) -> None:
        self._clear()
        if tab == "home":
            summary = self._report_service.get_dashboard_summary()
            ctk.CTkLabel(
                self.workspace,
                text="Ringkasan Operasional Apotek",
                font=("Plus Jakarta Sans", 20, "bold"),
                text_color=COLORS["text_primary"],
            ).pack(anchor="w", pady=(0, 14))

            grid = ctk.CTkFrame(self.workspace, fg_color="transparent")
            grid.pack(fill="x")
            metrics = [
                ("Total Produk", str(summary["total_products"])),
                ("Total Customer", str(summary["total_customers"])),
                ("Total Pesanan", str(summary["total_orders"])),
                ("Menunggu Konfirmasi", str(summary["pending_orders"])),
                ("Stok Menipis", str(summary["low_stock"])),
                ("Nilai Transaksi", format_rupiah(summary["total_sales"])),
            ]
            for idx, (lbl, val) in enumerate(metrics):
                card = ctk.CTkFrame(grid, fg_color=COLORS["card"], corner_radius=12)
                card.grid(row=idx // 3, column=idx % 3, padx=6, pady=6, sticky="nsew")
                grid.grid_columnconfigure(idx % 3, weight=1)
                ctk.CTkLabel(
                    card, text=lbl, font=("DM Sans", 12), text_color=COLORS["text_secondary"]
                ).pack(anchor="w", padx=16, pady=(14, 2))
                ctk.CTkLabel(
                    card,
                    text=val,
                    font=("Plus Jakarta Sans", 20, "bold"),
                    text_color=COLORS["primary"],
                ).pack(anchor="w", padx=16, pady=(0, 14))

        elif tab == "products":
            self._render_products_tab()
        elif tab == "categories":
            self._render_categories_tab()
        elif tab == "stock":
            StockFrame(
                self.workspace, self._admin, self._product_service, self._stock_service
            ).pack(fill="both", expand=True)
        elif tab == "orders":
            self._render_orders_tab()
        elif tab == "customers":
            self._render_customers_tab()
        elif tab == "reports":
            self._render_reports_tab()

    def _render_products_tab(self) -> None:
        form = ctk.CTkFrame(self.workspace, fg_color=COLORS["card"], corner_radius=12)
        form.pack(fill="x", pady=(0, 12))

        name_in = ctk.CTkEntry(form, placeholder_text="Nama Produk Baru", width=220)
        name_in.pack(side="left", padx=8, pady=10)

        cats = self._product_service.list_categories()
        cat_map = {c.name: c.id for c in cats}
        cat_opt = ctk.CTkOptionMenu(form, values=list(cat_map.keys()), width=180)
        cat_opt.pack(side="left", padx=4)

        price_in = ctk.CTkEntry(form, placeholder_text="Harga", width=100)
        price_in.insert(0, "35000")
        price_in.pack(side="left", padx=4)

        stock_in = ctk.CTkEntry(form, placeholder_text="Stok", width=70)
        stock_in.insert(0, "25")
        stock_in.pack(side="left", padx=4)

        selected_img = {"path": "assets/images/prod_paracetamol.png"}

        def pick_image() -> None:
            fp = filedialog.askopenfilename(
                filetypes=[("Image Files", "*.png *.jpg *.jpeg")]
            )
            if fp:
                selected_img["path"] = self._image_manager.import_product_image(fp)
                messagebox.showinfo("Gambar", f"Dipilih: {selected_img['path']}")

        def add_prod() -> None:
            try:
                self._product_service.create_product(
                    name=name_in.get(),
                    category_id=cat_map[cat_opt.get()],
                    description="Produk katalog MEDICARE PHARMACY.",
                    price=float(price_in.get()),
                    discount_percent=0,
                    stock=int(stock_in.get()),
                    min_stock=5,
                    expiry_date="2028-12-31",
                    image_path=selected_img["path"],
                )
                self._show_tab("products")
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ctk.CTkButton(form, text="Upload Gambar", width=110, command=pick_image).pack(
            side="left", padx=4
        )
        ctk.CTkButton(
            form,
            text="+ Tambah",
            width=90,
            fg_color=COLORS["primary"],
            command=add_prod,
        ).pack(side="left", padx=6)

        scroll = ctk.CTkScrollableFrame(self.workspace, fg_color=COLORS["card"])
        scroll.pack(fill="both", expand=True)
        for p in self._product_service.list_products(active_only=False):
            row = ctk.CTkFrame(scroll, fg_color=COLORS["background"], corner_radius=8)
            row.pack(fill="x", padx=10, pady=4)
            ctk.CTkLabel(
                row,
                text=f"{p.name} | {p.category_name} | {format_rupiah(p.price)} | Stok: {p.stock}",
                font=("DM Sans", 12),
            ).pack(side="left", padx=12, pady=8)
            ctk.CTkButton(
                row,
                text="Hapus",
                width=65,
                fg_color=COLORS["danger"],
                command=lambda pid=p.id: (
                    self._product_service.delete_product(pid),
                    self._show_tab("products"),
                ),
            ).pack(side="right", padx=8, pady=6)

    def _render_categories_tab(self) -> None:
        form = ctk.CTkFrame(self.workspace, fg_color=COLORS["card"], corner_radius=12)
        form.pack(fill="x", pady=(0, 12))
        cat_in = ctk.CTkEntry(form, placeholder_text="Nama Kategori Baru", width=260)
        cat_in.pack(side="left", padx=12, pady=10)
        ctk.CTkButton(
            form,
            text="+ Tambah Kategori",
            fg_color=COLORS["primary"],
            command=lambda: (
                self._product_service.create_category(cat_in.get()),
                self._show_tab("categories"),
            ),
        ).pack(side="left", padx=6)

        scroll = ctk.CTkScrollableFrame(self.workspace, fg_color=COLORS["card"])
        scroll.pack(fill="both", expand=True)
        for c in self._product_service.list_categories():
            row = ctk.CTkFrame(scroll, fg_color=COLORS["background"])
            row.pack(fill="x", padx=10, pady=4)
            ctk.CTkLabel(row, text=c.name, font=("DM Sans", 13, "bold")).pack(
                side="left", padx=12, pady=8
            )

    def _render_orders_tab(self) -> None:
        scroll = ctk.CTkScrollableFrame(self.workspace, fg_color=COLORS["card"])
        scroll.pack(fill="both", expand=True)
        for o in self._order_service.list_orders():
            row = ctk.CTkFrame(scroll, fg_color=COLORS["background"], corner_radius=10)
            row.pack(fill="x", padx=10, pady=6)
            ctk.CTkLabel(
                row,
                text=f"{o.order_number} — {o.customer_name} — {format_rupiah(o.total_amount)}",
                font=("DM Sans", 12, "bold"),
            ).pack(side="left", padx=12, pady=10)

            opt = ctk.CTkOptionMenu(
                row,
                values=OrderService.VALID_STATUSES,
                command=lambda val, oid=o.id: (
                    self._order_service.update_status(oid, val),
                    messagebox.showinfo("Status", f"Diperbarui ke {val}"),
                ),
            )
            opt.set(o.status)
            opt.pack(side="right", padx=10, pady=8)

    def _render_customers_tab(self) -> None:
        scroll = ctk.CTkScrollableFrame(self.workspace, fg_color=COLORS["card"])
        scroll.pack(fill="both", expand=True)
        for c in self._auth_service.list_customers():
            ctk.CTkLabel(
                scroll,
                text=f"ID #{c.id} | {c.full_name} | {c.email} | Telp: {c.phone or '-'}",
                font=("DM Sans", 12),
            ).pack(anchor="w", padx=14, pady=6)

    def _render_reports_tab(self) -> None:
        ctk.CTkLabel(
            self.workspace,
            text="Ekspor Laporan Pesanan Simulasi (CSV)",
            font=("Plus Jakarta Sans", 18, "bold"),
        ).pack(anchor="w", pady=(0, 12))

        def do_export() -> None:
            path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")],
                initialfile="laporan_medicare_desktop.csv",
            )
            if path:
                count = self._report_service.export_orders_csv(path)
                messagebox.showinfo(
                    "Ekspor Berhasil", f"{count} baris pesanan diekspor ke {path}"
                )

        ctk.CTkButton(
            self.workspace,
            text="Ekspor CSV Sekarang",
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=do_export,
        ).pack(anchor="w")
