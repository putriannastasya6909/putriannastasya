from __future__ import annotations

from tkinter import messagebox
from typing import List, Optional
import customtkinter as ctk

from models.category import Category
from models.order import Order
from models.product import Product
from models.user import User
from gui.cart import CartFrame
from gui.checkout import CheckoutFrame
from gui.product_card import ProductCard
from gui.product_detail import ProductDetailFrame
from gui.theme import (
    AMBER,
    AMBER_HOVER,
    BG_CARD,
    BG_MUTED,
    BG_PAGE,
    BLUE_ACCENT,
    BORDER_COLOR,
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


class CustomerDashboard(ctk.CTkFrame):
    """Tampilan utama pelanggan terinspirasi dari Gramedia: Header, Kategori, Banner, Katalog, Riwayat, Profil."""

    def __init__(self, master, app_controller) -> None:
        super().__init__(master, fg_color=BG_PAGE)
        self._app = app_controller
        self._selected_category_id: Optional[int] = None
        self._current_view: str = "home"
        self._build_layout()
        self.refresh_header()
        self.show_home()

    def _build_layout(self) -> None:
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # 1. Header Utama
        header = ctk.CTkFrame(self, fg_color=NAVY, corner_radius=0, height=72)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)

        brand_btn = ctk.CTkButton(
            header,
            text="BOOKSTORE",
            fg_color="transparent",
            hover_color=NAVY_SOFT,
            font=(FONT_FAMILY, 22, "bold"),
            text_color="#FFFFFF",
            width=165,
            command=self.show_home,
        )
        brand_btn.grid(row=0, column=0, padx=(24, 12), pady=14)

        search_wrap = ctk.CTkFrame(header, fg_color="#FFFFFF", corner_radius=10, height=40)
        search_wrap.grid(row=0, column=1, sticky="ew", padx=12, pady=16)
        search_wrap.grid_columnconfigure(0, weight=1)

        self._search_entry = ctk.CTkEntry(
            search_wrap,
            placeholder_text="Cari judul buku, penulis, atau produk",
            border_width=0,
            fg_color="transparent",
            text_color=TEXT_PRIMARY,
            height=36,
        )
        self._search_entry.grid(row=0, column=0, sticky="ew", padx=(12, 4))
        self._search_entry.bind("<Return>", lambda _e: self._on_search())

        ctk.CTkButton(
            search_wrap,
            text="Cari",
            width=72,
            height=32,
            fg_color=AMBER,
            hover_color=AMBER_HOVER,
            font=(FONT_FAMILY, 12, "bold"),
            command=self._on_search,
        ).grid(row=0, column=1, padx=4, pady=4)

        nav_actions = ctk.CTkFrame(header, fg_color="transparent")
        nav_actions.grid(row=0, column=2, padx=(8, 24), pady=14)

        ctk.CTkButton(
            nav_actions,
            text="Katalog",
            width=84,
            height=36,
            fg_color="transparent",
            hover_color=NAVY_SOFT,
            font=(FONT_FAMILY, 12, "bold"),
            command=lambda: self.show_catalog(reset_filters=False),
        ).pack(side="left", padx=3)

        self._orders_btn = ctk.CTkButton(
            nav_actions,
            text="Pesanan",
            width=84,
            height=36,
            fg_color="transparent",
            hover_color=NAVY_SOFT,
            font=(FONT_FAMILY, 12, "bold"),
            command=self.show_orders,
        )
        self._orders_btn.pack(side="left", padx=3)

        self._cart_btn = ctk.CTkButton(
            nav_actions,
            text="Keranjang (0)",
            width=126,
            height=36,
            fg_color=BLUE_ACCENT,
            hover_color="#164B85",
            font=(FONT_FAMILY, 12, "bold"),
            command=self.show_cart,
        )
        self._cart_btn.pack(side="left", padx=6)

        self._account_btn = ctk.CTkButton(
            nav_actions,
            text="Masuk / Daftar",
            width=140,
            height=36,
            fg_color="#FFFFFF",
            text_color=NAVY,
            hover_color="#E2E8F0",
            font=(FONT_FAMILY, 12, "bold"),
            command=self._handle_account_click,
        )
        self._account_btn.pack(side="left", padx=(6, 0))

        self._logout_btn = ctk.CTkButton(
            nav_actions,
            text="Keluar",
            width=72,
            height=36,
            fg_color="transparent",
            border_width=1,
            border_color="#475569",
            hover_color=NAVY_SOFT,
            font=(FONT_FAMILY, 12),
            command=self._app.logout,
        )

        # 2. Bar Navigasi Kategori Horizontal
        self._cat_bar = ctk.CTkScrollableFrame(
            self,
            fg_color=BG_CARD,
            orientation="horizontal",
            height=46,
            corner_radius=0,
        )
        self._cat_bar.grid(row=1, column=0, sticky="ew")
        self._render_category_bar()

        # 3. Area Konten Dinamis
        self._content_area = ctk.CTkFrame(self, fg_color=BG_PAGE, corner_radius=0)
        self._content_area.grid(row=2, column=0, sticky="nsew")
        self._content_area.grid_rowconfigure(0, weight=1)
        self._content_area.grid_columnconfigure(0, weight=1)

    def _render_category_bar(self) -> None:
        for w in self._cat_bar.winfo_children():
            w.destroy()

        categories: List[Category] = self._app.product_service.get_all_categories()
        ctk.CTkButton(
            self._cat_bar,
            text="Semua Kategori",
            height=30,
            fg_color=NAVY if self._selected_category_id is None else "transparent",
            text_color="#FFFFFF" if self._selected_category_id is None else TEXT_PRIMARY,
            hover_color=BG_MUTED if self._selected_category_id is not None else NAVY_DARK,
            font=(FONT_FAMILY, 11, "bold"),
            command=lambda: self._select_category(None),
        ).pack(side="left", padx=(18, 4), pady=6)

        for cat in categories:
            active = self._selected_category_id == cat.id
            ctk.CTkButton(
                self._cat_bar,
                text=cat.name,
                height=30,
                fg_color=NAVY if active else "transparent",
                text_color="#FFFFFF" if active else TEXT_SECONDARY,
                hover_color=BG_MUTED if not active else NAVY_DARK,
                font=(FONT_FAMILY, 11, "bold" if active else "normal"),
                command=lambda cid=cat.id: self._select_category(cid),
            ).pack(side="left", padx=4, pady=6)

    def refresh_header(self) -> None:
        user: Optional[User] = self._app.auth_service.current_user
        if user:
            short_name = user.full_name.split(" ")[0]
            self._account_btn.configure(text=f"Profil: {short_name}")
            self._logout_btn.pack(side="left", padx=(6, 0))
            cart = self._app.cart_service.get_cart(user.id)
            self._cart_btn.configure(text=f"Keranjang ({cart.total_items})")
        else:
            self._account_btn.configure(text="Masuk / Daftar")
            self._logout_btn.pack_forget()
            self._cart_btn.configure(text="Keranjang (0)")

    def _clear_content(self) -> None:
        for w in self._content_area.winfo_children():
            w.destroy()

    def _select_category(self, category_id: Optional[int]) -> None:
        self._selected_category_id = category_id
        self._render_category_bar()
        self.show_catalog(reset_filters=False)

    def _on_search(self) -> None:
        self.show_catalog(reset_filters=False)

    def _handle_account_click(self) -> None:
        if self._app.auth_service.current_user:
            self.show_profile()
        else:
            self._app.show_login()

    def show_home(self) -> None:
        self._current_view = "home"
        self._selected_category_id = None
        self._render_category_bar()
        self._clear_content()

        scroll = ctk.CTkScrollableFrame(self._content_area, fg_color=BG_PAGE)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        # Banner Promosi
        banner_card = ctk.CTkFrame(
            scroll, fg_color=NAVY, corner_radius=16, height=240
        )
        banner_card.grid(row=0, column=0, sticky="ew", padx=24, pady=(18, 20))
        banner_card.grid_columnconfigure(0, weight=5)
        banner_card.grid_columnconfigure(1, weight=5)

        left_hero = ctk.CTkFrame(banner_card, fg_color="transparent")
        left_hero.grid(row=0, column=0, sticky="nsew", padx=28, pady=24)

        ctk.CTkLabel(
            left_hero,
            text="Temukan Buku Favoritmu & Perlengkapan Belajar",
            font=(FONT_FAMILY, 24, "bold"),
            text_color="#FFFFFF",
            anchor="w",
            justify="left",
            wraplength=500,
        ).pack(anchor="w", pady=(4, 8))

        ctk.CTkLabel(
            left_hero,
            text="Diskon Buku Pilihan hingga 20% · Gratis ongkir kurir reguler mulai belanja Rp150.000.",
            font=(FONT_FAMILY, 13),
            text_color="#CBD5E1",
            anchor="w",
            justify="left",
            wraplength=480,
        ).pack(anchor="w", pady=(0, 16))

        cta_row = ctk.CTkFrame(left_hero, fg_color="transparent")
        cta_row.pack(anchor="w")
        ctk.CTkButton(
            cta_row,
            text="Jelajahi Semua Katalog",
            height=40,
            fg_color=AMBER,
            hover_color=AMBER_HOVER,
            font=(FONT_FAMILY, 12, "bold"),
            command=lambda: self.show_catalog(reset_filters=True),
        ).pack(side="left", padx=(0, 10))
        ctk.CTkButton(
            cta_row,
            text="Lihat Produk Diskon",
            height=40,
            fg_color="#1E3A5F",
            hover_color="#294D7A",
            font=(FONT_FAMILY, 12, "bold"),
            command=lambda: self.show_catalog(only_discounted=True),
        ).pack(side="left")

        banner_img = self._app.image_manager.get_banner_ctk_image(size=(560, 210))
        ctk.CTkLabel(banner_card, text="", image=banner_img).grid(
            row=0, column=1, padx=(0, 16), pady=15, sticky="e"
        )

        # Bagian Katalog Beranda
        ps = self._app.product_service
        sections = [
            ("Produk Terlaris", ps.list_products(sort_by="terlaris")[:4]),
            ("Buku Terbaru", ps.list_products(sort_by="terbaru")[:4]),
            ("Rekomendasi Pilihan", ps.list_products(only_featured=True)[:4]),
            ("Produk Diskon Pilihan", ps.list_products(only_discounted=True)[:4]),
        ]

        row_cursor = 1
        for title, items in sections:
            if not items:
                continue
            sec_header = ctk.CTkFrame(scroll, fg_color="transparent")
            sec_header.grid(row=row_cursor, column=0, sticky="ew", padx=24, pady=(8, 8))
            ctk.CTkLabel(
                sec_header,
                text=title,
                font=(FONT_FAMILY, 18, "bold"),
                text_color=TEXT_PRIMARY,
            ).pack(side="left")
            ctk.CTkButton(
                sec_header,
                text="Lihat Semua →",
                fg_color="transparent",
                text_color=BLUE_ACCENT,
                hover_color=BG_MUTED,
                font=(FONT_FAMILY, 12, "bold"),
                width=110,
                command=lambda disc=(title == "Produk Diskon Pilihan"): self.show_catalog(
                    only_discounted=disc
                ),
            ).pack(side="right")

            grid_row = ctk.CTkFrame(scroll, fg_color="transparent")
            grid_row.grid(row=row_cursor + 1, column=0, sticky="ew", padx=24, pady=(0, 18))
            grid_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

            for col_idx, prod in enumerate(items[:4]):
                card = ProductCard(
                    grid_row,
                    product=prod,
                    image_manager=self._app.image_manager,
                    on_open_detail=self.show_product_detail,
                    on_add_to_cart=lambda p: self._add_to_cart(p, 1),
                )
                card.grid(row=0, column=col_idx, padx=8, pady=4, sticky="nsew")

            row_cursor += 2

    def show_catalog(
        self, reset_filters: bool = False, only_discounted: bool = False
    ) -> None:
        self._current_view = "catalog"
        if reset_filters:
            self._selected_category_id = None
            self._search_entry.delete(0, "end")
            self._render_category_bar()

        self._clear_content()

        container = ctk.CTkFrame(self._content_area, fg_color=BG_PAGE)
        container.grid(row=0, column=0, sticky="nsew", padx=24, pady=16)
        container.grid_rowconfigure(1, weight=1)
        container.grid_columnconfigure(0, weight=1)

        # Toolbar Filter & Sortir
        toolbar = ctk.CTkFrame(
            container,
            fg_color=BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 14))

        ctk.CTkLabel(
            toolbar,
            text="Katalog Produk",
            font=(FONT_FAMILY, 16, "bold"),
            text_color=TEXT_PRIMARY,
        ).pack(side="left", padx=16, pady=12)

        sort_map = {
            "Terlaris": "terlaris",
            "Produk Terbaru": "terbaru",
            "Harga Terendah": "harga_terendah",
            "Harga Tertinggi": "harga_tertinggi",
            "Rating Tertinggi": "rating",
        }
        sort_var = ctk.StringVar(value="Terlaris")
        min_entry = ctk.CTkEntry(toolbar, width=105, placeholder_text="Min Rp", height=32)
        max_entry = ctk.CTkEntry(toolbar, width=105, placeholder_text="Max Rp", height=32)
        disc_var = ctk.BooleanVar(value=only_discounted)

        grid_scroll = ctk.CTkScrollableFrame(container, fg_color="transparent")
        grid_scroll.grid(row=1, column=0, sticky="nsew")
        grid_scroll.grid_columnconfigure((0, 1, 2, 3), weight=1)

        def render_grid() -> None:
            for w in grid_scroll.winfo_children():
                w.destroy()
            try:
                min_p = int(min_entry.get().strip()) if min_entry.get().strip() else None
                max_p = int(max_entry.get().strip()) if max_entry.get().strip() else None
            except ValueError:
                messagebox.showwarning("Filter Harga", "Masukkan angka yang valid untuk rentang harga.")
                return

            products = self._app.product_service.list_products(
                search_query=self._search_entry.get(),
                category_id=self._selected_category_id,
                min_price=min_p,
                max_price=max_p,
                sort_by=sort_map.get(sort_var.get(), "terlaris"),
                only_discounted=disc_var.get(),
            )
            if not products:
                ctk.CTkLabel(
                    grid_scroll,
                    text="Tidak ada produk yang sesuai dengan pencarian atau filter Anda.",
                    font=(FONT_FAMILY, 14),
                    text_color=TEXT_MUTED,
                ).grid(row=0, column=0, columnspan=4, pady=60)
                return

            for idx, prod in enumerate(products):
                r = idx // 4
                c = idx % 4
                card = ProductCard(
                    grid_scroll,
                    product=prod,
                    image_manager=self._app.image_manager,
                    on_open_detail=self.show_product_detail,
                    on_add_to_cart=lambda p: self._add_to_cart(p, 1),
                )
                card.grid(row=r, column=c, padx=8, pady=8, sticky="nsew")

        ctk.CTkButton(
            toolbar,
            text="Terapkan",
            width=84,
            height=32,
            fg_color=NAVY,
            hover_color=NAVY_DARK,
            font=(FONT_FAMILY, 11, "bold"),
            command=render_grid,
        ).pack(side="right", padx=(6, 16), pady=10)

        ctk.CTkOptionMenu(
            toolbar,
            values=list(sort_map.keys()),
            variable=sort_var,
            width=150,
            height=32,
            fg_color=BG_MUTED,
            text_color=TEXT_PRIMARY,
            button_color=NAVY,
            command=lambda _v: render_grid(),
        ).pack(side="right", padx=6, pady=10)

        max_entry.pack(side="right", padx=4, pady=10)
        min_entry.pack(side="right", padx=4, pady=10)
        ctk.CTkLabel(toolbar, text="Harga:", font=(FONT_FAMILY, 11), text_color=TEXT_SECONDARY).pack(
            side="right", padx=(8, 4)
        )

        ctk.CTkCheckBox(
            toolbar,
            text="Diskon",
            variable=disc_var,
            font=(FONT_FAMILY, 11),
            command=render_grid,
            width=70,
        ).pack(side="right", padx=8)

        render_grid()

    def show_product_detail(self, product: Product) -> None:
        fresh = self._app.product_service.get_product_by_id(product.id) or product
        self._clear_content()
        detail = ProductDetailFrame(
            self._content_area,
            product=fresh,
            image_manager=self._app.image_manager,
            on_back=lambda: self.show_catalog(reset_filters=False),
            on_add_to_cart=self._add_to_cart,
            on_buy_now=self._buy_now,
        )
        detail.grid(row=0, column=0, sticky="nsew")

    def _require_customer_login(self) -> Optional[User]:
        user = self._app.auth_service.current_user
        if not user:
            messagebox.showinfo(
                "Login Diperlukan",
                "Silakan masuk atau daftar akun pelanggan terlebih dahulu untuk melanjutkan.",
            )
            self._app.show_login()
            return None
        return user

    def _add_to_cart(self, product: Product, quantity: int) -> None:
        user = self._require_customer_login()
        if not user:
            return
        try:
            self._app.cart_service.add_to_cart(user.id, product.id, quantity)
            self.refresh_header()
            messagebox.showinfo(
                "Ditambahkan ke Keranjang",
                f"'{product.name}' ({quantity} unit) berhasil ditambahkan ke keranjang.",
            )
        except ValueError as err:
            messagebox.showwarning("Batas Stok", str(err))

    def _buy_now(self, product: Product, quantity: int) -> None:
        user = self._require_customer_login()
        if not user:
            return
        try:
            self._app.cart_service.add_to_cart(user.id, product.id, quantity)
            self.refresh_header()
            self.show_checkout()
        except ValueError as err:
            messagebox.showwarning("Batas Stok", str(err))

    def show_cart(self) -> None:
        user = self._require_customer_login()
        if not user:
            return
        self._clear_content()
        cart_view = CartFrame(
            self._content_area,
            user_id=user.id,
            cart_service=self._app.cart_service,
            image_manager=self._app.image_manager,
            on_back=lambda: self.show_catalog(reset_filters=False),
            on_proceed_checkout=self.show_checkout,
            on_cart_changed=self.refresh_header,
        )
        cart_view.grid(row=0, column=0, sticky="nsew")

    def show_checkout(self) -> None:
        user = self._require_customer_login()
        if not user:
            return
        cart = self._app.cart_service.get_cart(user.id)
        if cart.is_empty:
            messagebox.showwarning("Keranjang Kosong", "Tambahkan produk ke keranjang sebelum checkout.")
            self.show_cart()
            return
        self._clear_content()
        checkout = CheckoutFrame(
            self._content_area,
            user=user,
            cart_service=self._app.cart_service,
            order_service=self._app.order_service,
            on_back_to_cart=self.show_cart,
            on_order_completed=lambda _o: (self.refresh_header(), self.show_orders()),
        )
        checkout.grid(row=0, column=0, sticky="nsew")

    def show_orders(self) -> None:
        user = self._require_customer_login()
        if not user:
            return
        self._clear_content()
        orders: List[Order] = self._app.order_service.get_orders_for_user(user.id)

        wrap = ctk.CTkFrame(self._content_area, fg_color=BG_PAGE)
        wrap.grid(row=0, column=0, sticky="nsew", padx=24, pady=18)
        wrap.grid_rowconfigure(1, weight=1)
        wrap.grid_columnconfigure(0, weight=1)

        head = ctk.CTkFrame(wrap, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(
            head, text="Riwayat & Status Pesanan Anda", font=(FONT_FAMILY, 20, "bold"), text_color=TEXT_PRIMARY
        ).pack(side="left")
        ctk.CTkButton(
            head,
            text="Belanja Lagi",
            height=34,
            fg_color=NAVY,
            hover_color=NAVY_DARK,
            command=self.show_home,
        ).pack(side="right")

        scroll = ctk.CTkScrollableFrame(wrap, fg_color="transparent")
        scroll.grid(row=1, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        if not orders:
            ctk.CTkLabel(
                scroll,
                text="Belum ada riwayat pesanan. Mulai berbelanja sekarang!",
                font=(FONT_FAMILY, 14),
                text_color=TEXT_MUTED,
            ).grid(row=0, column=0, pady=60)
            return

        for idx, ord_obj in enumerate(orders):
            card = ctk.CTkFrame(
                scroll, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER_COLOR
            )
            card.grid(row=idx, column=0, sticky="ew", pady=6)
            card.grid_columnconfigure(0, weight=1)

            top = ctk.CTkFrame(card, fg_color=BG_MUTED, corner_radius=8)
            top.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 8))
            ctk.CTkLabel(
                top,
                text=f"{ord_obj.order_code}  ·  {ord_obj.created_at}",
                font=(FONT_FAMILY, 12, "bold"),
                text_color=TEXT_PRIMARY,
            ).pack(side="left", padx=12, pady=8)
            ctk.CTkLabel(
                top,
                text=f"Status: {ord_obj.status}",
                font=(FONT_FAMILY, 12, "bold"),
                text_color=SUCCESS_GREEN if ord_obj.status == "Selesai" else AMBER,
            ).pack(side="right", padx=12, pady=8)

            items_txt = "\n".join(
                f"• {it.quantity}x {it.product_name} ({format_rupiah(it.subtotal)})"
                for it in ord_obj.items
            )
            ctk.CTkLabel(
                card,
                text=items_txt,
                font=(FONT_FAMILY, 12),
                text_color=TEXT_SECONDARY,
                justify="left",
                anchor="w",
            ).grid(row=1, column=0, sticky="ew", padx=16, pady=(2, 8))

            bot = ctk.CTkFrame(card, fg_color="transparent")
            bot.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 12))
            ctk.CTkLabel(
                bot,
                text=f"{ord_obj.shipping_method} · {ord_obj.payment_method}",
                font=(FONT_FAMILY, 11),
                text_color=TEXT_MUTED,
            ).pack(side="left")
            ctk.CTkLabel(
                bot,
                text=f"Total: {format_rupiah(ord_obj.grand_total)}",
                font=(FONT_FAMILY, 14, "bold"),
                text_color=NAVY,
            ).pack(side="right")

    def show_profile(self) -> None:
        user = self._require_customer_login()
        if not user:
            return
        self._clear_content()

        wrap = ctk.CTkFrame(self._content_area, fg_color=BG_PAGE)
        wrap.grid(row=0, column=0, sticky="nsew")
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(0, weight=1)

        card = ctk.CTkFrame(
            wrap,
            fg_color=BG_CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER_COLOR,
            width=540,
        )
        card.grid(row=0, column=0, padx=24, pady=24)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text="Kelola Informasi Profil Pelanggan",
            font=(FONT_FAMILY, 18, "bold"),
            text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, sticky="w", padx=24, pady=(20, 4))
        ctk.CTkLabel(
            card,
            text=f"Email akun: {user.email}",
            font=(FONT_FAMILY, 12),
            text_color=TEXT_MUTED,
        ).grid(row=1, column=0, sticky="w", padx=24, pady=(0, 14))

        ctk.CTkLabel(card, text="Nama Lengkap", font=(FONT_FAMILY, 11, "bold")).grid(
            row=2, column=0, sticky="w", padx=24
        )
        name_e = ctk.CTkEntry(card, width=480, height=38, border_color=BORDER_COLOR)
        name_e.insert(0, user.full_name)
        name_e.grid(row=3, column=0, sticky="ew", padx=24, pady=(4, 10))

        ctk.CTkLabel(card, text="Nomor Telepon", font=(FONT_FAMILY, 11, "bold")).grid(
            row=4, column=0, sticky="w", padx=24
        )
        phone_e = ctk.CTkEntry(card, width=480, height=38, border_color=BORDER_COLOR)
        phone_e.insert(0, user.phone)
        phone_e.grid(row=5, column=0, sticky="ew", padx=24, pady=(4, 10))

        ctk.CTkLabel(card, text="Alamat Pengiriman", font=(FONT_FAMILY, 11, "bold")).grid(
            row=6, column=0, sticky="w", padx=24
        )
        addr_e = ctk.CTkEntry(card, width=480, height=38, border_color=BORDER_COLOR)
        addr_e.insert(0, user.address)
        addr_e.grid(row=7, column=0, sticky="ew", padx=24, pady=(4, 16))

        def save_profile() -> None:
            try:
                self._app.auth_service.update_profile(
                    user.id, name_e.get(), phone_e.get(), addr_e.get()
                )
                self.refresh_header()
                messagebox.showinfo("Berhasil", "Informasi profil berhasil diperbarui.")
            except ValueError as err:
                messagebox.showwarning("Validasi", str(err))

        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.grid(row=8, column=0, sticky="ew", padx=24, pady=(0, 22))
        ctk.CTkButton(
            btns,
            text="Simpan Perubahan",
            height=40,
            fg_color=NAVY,
            hover_color=NAVY_DARK,
            font=(FONT_FAMILY, 12, "bold"),
            command=save_profile,
        ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(
            btns,
            text="Kembali ke Beranda",
            height=40,
            fg_color=BG_MUTED,
            text_color=TEXT_PRIMARY,
            hover_color="#DCE3EC",
            command=self.show_home,
        ).pack(side="left")
