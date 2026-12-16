from __future__ import annotations

from tkinter import messagebox
from typing import Dict
import customtkinter as ctk

from gui.order_management import OrderManagementFrame
from gui.product_management import ProductManagementFrame
from gui.theme import (
    AMBER,
    AMBER_HOVER,
    BG_CARD,
    BG_MUTED,
    BG_PAGE,
    BLUE_ACCENT,
    BORDER_COLOR,
    DANGER_RED,
    FONT_FAMILY,
    NAVY,
    NAVY_DARK,
    NAVY_SOFT,
    SUCCESS_GREEN,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    format_rupiah,
)


class AdminDashboard(ctk.CTkFrame):
    """Dashboard Administrator dengan sidebar navigasi kiri dan area konten utama di kanan."""

    def __init__(self, master, app_controller) -> None:
        super().__init__(master, fg_color=BG_PAGE)
        self._app = app_controller
        self._nav_buttons: Dict[str, ctk.CTkButton] = {}
        self._active_menu = "dashboard"
        self._build_layout()
        self.select_menu("dashboard")

    def _build_layout(self) -> None:
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Sidebar Kiri
        sidebar = ctk.CTkFrame(self, fg_color=NAVY, width=250, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsw")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="BOOKSTORE",
            font=(FONT_FAMILY, 22, "bold"),
            text_color="#FFFFFF",
        ).pack(anchor="w", padx=22, pady=(24, 2))
        ctk.CTkLabel(
            sidebar,
            text="Panel Administrator",
            font=(FONT_FAMILY, 12),
            text_color="#94A3B8",
        ).pack(anchor="w", padx=22, pady=(0, 20))

        menu_items = [
            ("dashboard", "Dashboard"),
            ("products", "Kelola Produk"),
            ("categories", "Kategori"),
            ("stock", "Stok Produk"),
            ("customers", "Data Pelanggan"),
            ("orders", "Data Pesanan"),
            ("reports", "Laporan Penjualan"),
        ]
        for key, label in menu_items:
            btn = ctk.CTkButton(
                sidebar,
                text=label,
                height=40,
                anchor="w",
                corner_radius=8,
                fg_color="transparent",
                hover_color=NAVY_SOFT,
                text_color="#E2E8F0",
                font=(FONT_FAMILY, 13, "bold"),
                command=lambda k=key: self.select_menu(k),
            )
            btn.pack(fill="x", padx=14, pady=3)
            self._nav_buttons[key] = btn

        # Footer sidebar (Logout)
        user = self._app.auth_service.current_user
        user_name = user.full_name if user else "Administrator"
        ctk.CTkLabel(
            sidebar,
            text=f"Masuk sebagai:\n{user_name}",
            font=(FONT_FAMILY, 11),
            text_color="#94A3B8",
            justify="left",
            anchor="w",
        ).pack(side="bottom", anchor="w", padx=20, pady=(6, 18))

        ctk.CTkButton(
            sidebar,
            text="Logout",
            height=38,
            fg_color=AMBER,
            hover_color=AMBER_HOVER,
            font=(FONT_FAMILY, 12, "bold"),
            command=self._app.logout,
        ).pack(side="bottom", fill="x", padx=16, pady=(6, 8))

        # Area Konten Utama
        self._content = ctk.CTkFrame(self, fg_color=BG_PAGE, corner_radius=0)
        self._content.grid(row=0, column=1, sticky="nsew")
        self._content.grid_rowconfigure(0, weight=1)
        self._content.grid_columnconfigure(0, weight=1)

    def select_menu(self, menu_key: str) -> None:
        self._active_menu = menu_key
        for k, btn in self._nav_buttons.items():
            btn.configure(fg_color=BLUE_ACCENT if k == menu_key else "transparent")

        for w in self._content.winfo_children():
            w.destroy()

        if menu_key == "dashboard":
            self._render_overview()
        elif menu_key == "products":
            pm = ProductManagementFrame(
                self._content,
                product_service=self._app.product_service,
                image_manager=self._app.image_manager,
                on_data_changed=lambda: None,
            )
            pm.grid(row=0, column=0, sticky="nsew")
        elif menu_key == "categories":
            self._render_categories()
        elif menu_key == "stock":
            self._render_stock_pricing()
        elif menu_key == "customers":
            self._render_customers()
        elif menu_key == "orders":
            om = OrderManagementFrame(
                self._content,
                order_service=self._app.order_service,
                on_data_changed=lambda: None,
            )
            om.grid(row=0, column=0, sticky="nsew")
        elif menu_key == "reports":
            self._render_sales_report()

    def _render_overview(self) -> None:
        summary = self._app.order_service.get_sales_summary()
        scroll = ctk.CTkScrollableFrame(self._content, fg_color=BG_PAGE)
        scroll.grid(row=0, column=0, sticky="nsew", padx=24, pady=20)
        scroll.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)

        ctk.CTkLabel(
            scroll,
            text="Ringkasan Operasional Toko",
            font=(FONT_FAMILY, 22, "bold"),
            text_color=TEXT_PRIMARY,
            anchor="w",
        ).grid(row=0, column=0, columnspan=5, sticky="ew", pady=(0, 16))

        kpis = [
            ("Jumlah Produk", str(summary["total_products"]), NAVY),
            ("Kategori", str(summary["total_categories"]), BLUE_ACCENT),
            ("Pelanggan", str(summary["total_customers"]), "#0F766E"),
            ("Total Pesanan", str(summary["total_orders"]), AMBER),
            ("Total Penjualan", format_rupiah(summary["total_revenue"]), SUCCESS_GREEN),
        ]
        for idx, (label, val, color) in enumerate(kpis):
            card = ctk.CTkFrame(
                scroll, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER_COLOR
            )
            card.grid(row=1, column=idx, padx=6, pady=(0, 18), sticky="ew")
            ctk.CTkLabel(
                card, text=label, font=(FONT_FAMILY, 11, "bold"), text_color=TEXT_MUTED, anchor="w"
            ).pack(anchor="w", padx=16, pady=(14, 4))
            ctk.CTkLabel(
                card, text=val, font=(FONT_FAMILY, 19, "bold"), text_color=color, anchor="w"
            ).pack(anchor="w", padx=16, pady=(0, 14))

        # Akses cepat & pesanan terbaru
        recent_card = ctk.CTkFrame(
            scroll, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER_COLOR
        )
        recent_card.grid(row=2, column=0, columnspan=3, sticky="nsew", padx=(0, 8), pady=4)
        ctk.CTkLabel(
            recent_card,
            text="Pesanan Terbaru",
            font=(FONT_FAMILY, 16, "bold"),
            text_color=TEXT_PRIMARY,
        ).pack(anchor="w", padx=18, pady=(16, 10))

        for ord_obj in self._app.order_service.get_all_orders()[:5]:
            row = ctk.CTkFrame(recent_card, fg_color=BG_PAGE, corner_radius=8)
            row.pack(fill="x", padx=16, pady=4)
            ctk.CTkLabel(
                row,
                text=f"{ord_obj.order_code} · {ord_obj.customer_name}",
                font=(FONT_FAMILY, 12, "bold"),
                text_color=TEXT_PRIMARY,
            ).pack(side="left", padx=12, pady=10)
            ctk.CTkLabel(
                row,
                text=f"{ord_obj.status}  |  {format_rupiah(ord_obj.grand_total)}",
                font=(FONT_FAMILY, 12, "bold"),
                text_color=NAVY,
            ).pack(side="right", padx=12, pady=10)

        top_card = ctk.CTkFrame(
            scroll, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER_COLOR
        )
        top_card.grid(row=2, column=3, columnspan=2, sticky="nsew", padx=(8, 0), pady=4)
        ctk.CTkLabel(
            top_card,
            text="Produk Terlaris",
            font=(FONT_FAMILY, 16, "bold"),
            text_color=TEXT_PRIMARY,
        ).pack(anchor="w", padx=18, pady=(16, 10))

        for prod in summary["top_products"]:
            row = ctk.CTkFrame(top_card, fg_color=BG_PAGE, corner_radius=8)
            row.pack(fill="x", padx=16, pady=4)
            ctk.CTkLabel(
                row,
                text=prod["name"][:28],
                font=(FONT_FAMILY, 12, "bold"),
                text_color=TEXT_PRIMARY,
            ).pack(side="left", padx=12, pady=10)
            ctk.CTkLabel(
                row,
                text=f"{prod['sold_count']} terjual",
                font=(FONT_FAMILY, 11, "bold"),
                text_color=AMBER,
            ).pack(side="right", padx=12, pady=10)

    def _render_categories(self) -> None:
        wrap = ctk.CTkFrame(self._content, fg_color=BG_PAGE)
        wrap.grid(row=0, column=0, sticky="nsew", padx=24, pady=20)
        wrap.grid_columnconfigure(0, weight=6)
        wrap.grid_columnconfigure(1, weight=4)
        wrap.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            wrap, text="Kelola Kategori Produk", font=(FONT_FAMILY, 22, "bold"), text_color=TEXT_PRIMARY
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        list_card = ctk.CTkScrollableFrame(
            wrap, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER_COLOR
        )
        list_card.grid(row=1, column=0, sticky="nsew", padx=(0, 14))
        list_card.grid_columnconfigure(0, weight=1)

        form_card = ctk.CTkFrame(
            wrap, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER_COLOR
        )
        form_card.grid(row=1, column=1, sticky="new")
        form_card.grid_columnconfigure(0, weight=1)

        editing_id = {"id": None}
        ctk.CTkLabel(
            form_card, text="Tambah / Ubah Kategori", font=(FONT_FAMILY, 16, "bold"), text_color=TEXT_PRIMARY
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 10))

        ctk.CTkLabel(form_card, text="Nama Kategori", font=(FONT_FAMILY, 11, "bold")).grid(
            row=1, column=0, sticky="w", padx=18
        )
        name_e = ctk.CTkEntry(form_card, height=36)
        name_e.grid(row=2, column=0, sticky="ew", padx=18, pady=(4, 10))

        ctk.CTkLabel(form_card, text="Deskripsi", font=(FONT_FAMILY, 11, "bold")).grid(
            row=3, column=0, sticky="w", padx=18
        )
        desc_e = ctk.CTkEntry(form_card, height=36)
        desc_e.grid(row=4, column=0, sticky="ew", padx=18, pady=(4, 10))

        is_book_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(form_card, text="Kategori Buku", variable=is_book_var).grid(
            row=5, column=0, sticky="w", padx=18, pady=(4, 14)
        )

        def refresh_list() -> None:
            for w in list_card.winfo_children():
                w.destroy()
            for idx, c in enumerate(self._app.product_service.get_all_categories()):
                row = ctk.CTkFrame(list_card, fg_color=BG_PAGE, corner_radius=8)
                row.grid(row=idx, column=0, sticky="ew", padx=8, pady=4)
                ctk.CTkLabel(
                    row,
                    text=f"{c.name} ({c.product_count} produk)\n{c.description}",
                    font=(FONT_FAMILY, 12, "bold"),
                    justify="left",
                    anchor="w",
                    wraplength=360,
                ).pack(side="left", padx=12, pady=10)

                btns = ctk.CTkFrame(row, fg_color="transparent")
                btns.pack(side="right", padx=10)
                ctk.CTkButton(
                    btns,
                    text="Edit",
                    width=56,
                    height=28,
                    fg_color=NAVY,
                    command=lambda cat=c: load_edit(cat),
                ).pack(side="left", padx=(0, 4))
                ctk.CTkButton(
                    btns,
                    text="Hapus",
                    width=58,
                    height=28,
                    fg_color="#FEE2E2",
                    text_color=DANGER_RED,
                    hover_color="#FECACA",
                    command=lambda cid=c.id: remove_cat(cid),
                ).pack(side="left")

        def load_edit(cat) -> None:
            editing_id["id"] = cat.id
            name_e.delete(0, "end")
            name_e.insert(0, cat.name)
            desc_e.delete(0, "end")
            desc_e.insert(0, cat.description)
            is_book_var.set(cat.is_book_category)

        def save_cat() -> None:
            try:
                if editing_id["id"] is None:
                    self._app.product_service.create_category(
                        name_e.get(), desc_e.get(), is_book_var.get()
                    )
                else:
                    self._app.product_service.update_category(
                        editing_id["id"], name_e.get(), desc_e.get(), is_book_var.get()
                    )
                editing_id["id"] = None
                name_e.delete(0, "end")
                desc_e.delete(0, "end")
                refresh_list()
                messagebox.showinfo("Berhasil", "Data kategori berhasil disimpan.")
            except ValueError as err:
                messagebox.showwarning("Validasi", str(err))

        def remove_cat(cid: int) -> None:
            try:
                self._app.product_service.delete_category(cid)
                refresh_list()
            except ValueError as err:
                messagebox.showwarning("Tidak Dapat Dihapus", str(err))

        ctk.CTkButton(
            form_card,
            text="Simpan Kategori",
            height=40,
            fg_color=NAVY,
            hover_color=NAVY_DARK,
            font=(FONT_FAMILY, 12, "bold"),
            command=save_cat,
        ).grid(row=6, column=0, sticky="ew", padx=18, pady=(0, 18))

        refresh_list()

    def _render_stock_pricing(self) -> None:
        wrap = ctk.CTkFrame(self._content, fg_color=BG_PAGE)
        wrap.grid(row=0, column=0, sticky="nsew", padx=24, pady=20)
        wrap.grid_rowconfigure(1, weight=1)
        wrap.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            wrap,
            text="Pengaturan Harga, Diskon, dan Stok Produk",
            font=(FONT_FAMILY, 22, "bold"),
            text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, sticky="w", pady=(0, 12))

        scroll = ctk.CTkScrollableFrame(
            wrap, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER_COLOR
        )
        scroll.grid(row=1, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        products = self._app.product_service.list_products(sort_by="terbaru")
        for idx, p in enumerate(products):
            row = ctk.CTkFrame(scroll, fg_color=BG_PAGE, corner_radius=8)
            row.grid(row=idx, column=0, sticky="ew", padx=10, pady=4)
            row.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row,
                text=f"#{p.id}  {p.name} ({p.category_name})",
                font=(FONT_FAMILY, 12, "bold"),
                anchor="w",
            ).grid(row=0, column=0, sticky="w", padx=12, pady=10)

            price_e = ctk.CTkEntry(row, width=110, height=30)
            price_e.insert(0, str(p.price))
            price_e.grid(row=0, column=1, padx=6)

            disc_e = ctk.CTkEntry(row, width=64, height=30)
            disc_e.insert(0, str(p.discount_percent))
            disc_e.grid(row=0, column=2, padx=6)

            stock_e = ctk.CTkEntry(row, width=70, height=30)
            stock_e.insert(0, str(p.stock))
            stock_e.grid(row=0, column=3, padx=6)

            def apply_row(pid=p.id, pe=price_e, de=disc_e, se=stock_e) -> None:
                try:
                    self._app.product_service.update_stock_and_pricing(
                        pid, int(se.get()), int(pe.get()), int(de.get())
                    )
                    messagebox.showinfo("Berhasil", "Harga, diskon, dan stok berhasil diperbarui.")
                except ValueError as err:
                    messagebox.showwarning("Validasi", str(err))

            ctk.CTkButton(
                row,
                text="Simpan",
                width=82,
                height=30,
                fg_color=NAVY,
                hover_color=NAVY_DARK,
                font=(FONT_FAMILY, 11, "bold"),
                command=apply_row,
            ).grid(row=0, column=4, padx=12, pady=8)

    def _render_customers(self) -> None:
        wrap = ctk.CTkFrame(self._content, fg_color=BG_PAGE)
        wrap.grid(row=0, column=0, sticky="nsew", padx=24, pady=20)
        wrap.grid_rowconfigure(1, weight=1)
        wrap.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            wrap, text="Data Pelanggan Terdaftar", font=(FONT_FAMILY, 22, "bold"), text_color=TEXT_PRIMARY
        ).grid(row=0, column=0, sticky="w", pady=(0, 12))

        scroll = ctk.CTkScrollableFrame(
            wrap, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER_COLOR
        )
        scroll.grid(row=1, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        for idx, cust in enumerate(self._app.auth_service.list_customers()):
            orders_count = len(self._app.order_service.get_orders_for_user(cust.id))
            row = ctk.CTkFrame(scroll, fg_color=BG_PAGE, corner_radius=8)
            row.grid(row=idx, column=0, sticky="ew", padx=10, pady=5)
            ctk.CTkLabel(
                row,
                text=f"{cust.full_name} ({cust.email})\nTelp: {cust.phone or '-'}  ·  Alamat: {cust.address or '-'}",
                font=(FONT_FAMILY, 12),
                justify="left",
                anchor="w",
            ).pack(side="left", padx=14, pady=10)
            ctk.CTkLabel(
                row,
                text=f"{orders_count} pesanan",
                font=(FONT_FAMILY, 12, "bold"),
                text_color=NAVY,
            ).pack(side="right", padx=14)

    def _render_sales_report(self) -> None:
        summary = self._app.order_service.get_sales_summary()
        wrap = ctk.CTkScrollableFrame(self._content, fg_color=BG_PAGE)
        wrap.grid(row=0, column=0, sticky="nsew", padx=24, pady=20)
        wrap.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            wrap, text="Laporan Penjualan Sederhana", font=(FONT_FAMILY, 22, "bold"), text_color=TEXT_PRIMARY
        ).grid(row=0, column=0, sticky="w", pady=(0, 14))

        rev_card = ctk.CTkFrame(
            wrap, fg_color=NAVY, corner_radius=14
        )
        rev_card.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        ctk.CTkLabel(
            rev_card,
            text="Total Pendapatan Penjualan (Tidak Termasuk Dibatalkan)",
            font=(FONT_FAMILY, 12),
            text_color="#CBD5E1",
        ).pack(anchor="w", padx=22, pady=(16, 4))
        ctk.CTkLabel(
            rev_card,
            text=format_rupiah(summary["total_revenue"]),
            font=(FONT_FAMILY, 28, "bold"),
            text_color="#FFFFFF",
        ).pack(anchor="w", padx=22, pady=(0, 16))

        st_card = ctk.CTkFrame(
            wrap, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER_COLOR
        )
        st_card.grid(row=2, column=0, sticky="ew", pady=(0, 16))
        ctk.CTkLabel(
            st_card, text="Ringkasan Berdasarkan Status Pesanan", font=(FONT_FAMILY, 15, "bold")
        ).pack(anchor="w", padx=18, pady=(14, 8))
        for st in summary["status_breakdown"]:
            r = ctk.CTkFrame(st_card, fg_color=BG_PAGE, corner_radius=8)
            r.pack(fill="x", padx=16, pady=4)
            ctk.CTkLabel(r, text=f"{st['status']} ({st['count']} transaksi)", font=(FONT_FAMILY, 12, "bold")).pack(
                side="left", padx=12, pady=8
            )
            ctk.CTkLabel(r, text=format_rupiah(st["revenue"]), font=(FONT_FAMILY, 12, "bold"), text_color=NAVY).pack(
                side="right", padx=12, pady=8
            )
