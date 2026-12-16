from tkinter import messagebox
from typing import Callable, Optional
import customtkinter as ctk
from models import Customer, Product
from services import CartService, ImageManager, OrderService, ProductService
from .theme import COLORS, format_rupiah


class ProductFrame(ctk.CTkFrame):
    """Katalog produk interaktif dengan pencarian dan filter kategori."""

    def __init__(
        self,
        master,
        product_service: ProductService,
        image_manager: ImageManager,
        on_open_detail: Callable[[Product], None],
        on_add_to_cart: Callable[[Product], None],
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self._product_service = product_service
        self._image_manager = image_manager
        self._on_open_detail = on_open_detail
        self._on_add_to_cart = on_add_to_cart
        self._selected_cat: Optional[int] = None

        filter_bar = ctk.CTkFrame(self, fg_color=COLORS["card"], corner_radius=12)
        filter_bar.pack(fill="x", pady=(0, 12))

        self.search_entry = ctk.CTkEntry(
            filter_bar,
            placeholder_text="Cari obat, vitamin, atau produk kesehatan...",
            width=320,
            height=36,
        )
        self.search_entry.pack(side="left", padx=12, pady=10)

        categories = self._product_service.list_categories()
        self._cat_map = {"Semua Kategori": None}
        for c in categories:
            self._cat_map[c.name] = c.id

        self.cat_menu = ctk.CTkOptionMenu(
            filter_bar,
            values=list(self._cat_map.keys()),
            command=self._on_category_change,
            fg_color=COLORS["secondary"],
            text_color=COLORS["text_primary"],
            button_color=COLORS["primary"],
        )
        self.cat_menu.pack(side="left", padx=6, pady=10)

        ctk.CTkButton(
            filter_bar,
            text="Cari",
            width=80,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self.refresh,
        ).pack(side="left", padx=6, pady=10)

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True)
        self.refresh()

    def _on_category_change(self, label: str) -> None:
        self._selected_cat = self._cat_map.get(label)
        self.refresh()

    def refresh(self) -> None:
        for w in self.scroll.winfo_children():
            w.destroy()

        products = self._product_service.list_products(
            search=self.search_entry.get(),
            category_id=self._selected_cat,
        )

        if not products:
            ctk.CTkLabel(
                self.scroll,
                text="Produk tidak ditemukan.",
                text_color=COLORS["text_secondary"],
            ).pack(pady=40)
            return

        cols = 3
        for idx, prod in enumerate(products):
            row_idx = idx // cols
            col_idx = idx % cols
            card = ctk.CTkFrame(
                self.scroll,
                fg_color=COLORS["card"],
                corner_radius=14,
                border_width=1,
                border_color=COLORS["border"],
            )
            card.grid(row=row_idx, column=col_idx, padx=8, pady=8, sticky="nsew")
            self.scroll.grid_columnconfigure(col_idx, weight=1)

            img = self._image_manager.load_ctk_image(prod.image_path, size=(160, 120))
            ctk.CTkLabel(card, image=img, text="").pack(pady=(12, 6))

            ctk.CTkLabel(
                card,
                text=prod.category_name,
                font=("DM Sans", 10),
                text_color=COLORS["text_secondary"],
            ).pack(padx=12, anchor="w")

            ctk.CTkLabel(
                card,
                text=prod.name,
                font=("Plus Jakarta Sans", 13, "bold"),
                text_color=COLORS["text_primary"],
                wraplength=220,
                justify="left",
            ).pack(padx=12, pady=(2, 4), anchor="w")

            ctk.CTkLabel(
                card,
                text=format_rupiah(prod.get_final_price()),
                font=("Plus Jakarta Sans", 14, "bold"),
                text_color=COLORS["primary"],
            ).pack(padx=12, anchor="w")

            ctk.CTkLabel(
                card,
                text=f"Stok: {prod.stock} unit",
                font=("DM Sans", 11),
                text_color=COLORS["success"] if prod.stock > 0 else COLORS["danger"],
            ).pack(padx=12, pady=(2, 8), anchor="w")

            btn_row = ctk.CTkFrame(card, fg_color="transparent")
            btn_row.pack(fill="x", padx=12, pady=(0, 12))

            ctk.CTkButton(
                btn_row,
                text="Detail",
                width=90,
                fg_color=COLORS["secondary"],
                text_color=COLORS["primary"],
                hover_color="#F8BBD0",
                command=lambda p=prod: self._on_open_detail(p),
            ).pack(side="left", padx=(0, 6))

            ctk.CTkButton(
                btn_row,
                text="+ Keranjang",
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                state="normal" if prod.stock > 0 else "disabled",
                command=lambda p=prod: self._on_add_to_cart(p),
            ).pack(side="left", fill="x", expand=True)


class ProductDetailFrame(ctk.CTkFrame):
    """Halaman detail produk demonstrasi."""

    def __init__(
        self,
        master,
        product: Product,
        image_manager: ImageManager,
        on_add: Callable[[Product, int], None],
        on_back: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color=COLORS["card"], corner_radius=14)
        ctk.CTkButton(
            self,
            text="← Kembali ke Katalog",
            fg_color="transparent",
            text_color=COLORS["primary"],
            hover_color=COLORS["secondary"],
            command=on_back,
        ).pack(anchor="w", padx=20, pady=(16, 8))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=24, pady=12)

        img = image_manager.load_ctk_image(product.image_path, size=(260, 200))
        ctk.CTkLabel(body, image=img, text="").pack(side="left", padx=(0, 24))

        info = ctk.CTkFrame(body, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True)

        ctk.CTkLabel(
            info,
            text=product.category_name,
            font=("DM Sans", 12, "bold"),
            text_color=COLORS["primary"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            info,
            text=product.name,
            font=("Plus Jakarta Sans", 20, "bold"),
            text_color=COLORS["text_primary"],
            wraplength=460,
            justify="left",
        ).pack(anchor="w", pady=(4, 8))

        if product.requires_staff_review:
            ctk.CTkLabel(
                info,
                text="Memerlukan pemeriksaan petugas (Simulasi Administrasi)",
                font=("DM Sans", 11, "bold"),
                text_color=COLORS["warning"],
            ).pack(anchor="w", pady=(0, 8))

        ctk.CTkLabel(
            info,
            text=format_rupiah(product.get_final_price()),
            font=("Plus Jakarta Sans", 22, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", pady=(0, 8))

        ctk.CTkLabel(
            info,
            text=product.description,
            font=("DM Sans", 13),
            text_color=COLORS["text_secondary"],
            wraplength=460,
            justify="left",
        ).pack(anchor="w", pady=(0, 14))

        ctk.CTkLabel(
            info,
            text=f"Stok Tersedia: {product.stock} unit  |  Exp: {product.expiry_date or '-'}",
            font=("DM Sans", 12, "bold"),
            text_color=COLORS["success"] if product.stock > 0 else COLORS["danger"],
        ).pack(anchor="w", pady=(0, 14))

        ctk.CTkButton(
            info,
            text="Tambah ke Keranjang",
            height=40,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            state="normal" if product.stock > 0 else "disabled",
            command=lambda: on_add(product, 1),
        ).pack(anchor="w")


class CartFrame(ctk.CTkFrame):
    """Keranjang belanja persisten SQLite."""

    def __init__(
        self,
        master,
        customer: Customer,
        cart_service: CartService,
        on_checkout: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self._customer = customer
        self._cart_service = cart_service
        self._on_checkout = on_checkout

        self.scroll = ctk.CTkScrollableFrame(self, fg_color=COLORS["card"], corner_radius=14)
        self.scroll.pack(fill="both", expand=True, pady=(0, 12))

        self.summary_bar = ctk.CTkFrame(self, fg_color=COLORS["card"], corner_radius=14)
        self.summary_bar.pack(fill="x")

        self.total_label = ctk.CTkLabel(
            self.summary_bar,
            text="Total: Rp 0",
            font=("Plus Jakarta Sans", 16, "bold"),
            text_color=COLORS["primary"],
        )
        self.total_label.pack(side="left", padx=20, pady=14)

        self.checkout_btn = ctk.CTkButton(
            self.summary_bar,
            text="Lanjutkan Checkout",
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self._on_checkout,
        )
        self.checkout_btn.pack(side="right", padx=20, pady=12)

        self.refresh()

    def refresh(self) -> None:
        for w in self.scroll.winfo_children():
            w.destroy()

        cart = self._cart_service.load_cart(self._customer.id)
        if not cart.items:
            ctk.CTkLabel(
                self.scroll,
                text="Keranjang belanja masih kosong.",
                text_color=COLORS["text_secondary"],
            ).pack(pady=40)
            self.total_label.configure(text="Total Transaksi Simulasi: Rp 0")
            self.checkout_btn.configure(state="disabled")
            return

        self.checkout_btn.configure(state="normal")
        for item in cart.items:
            row = ctk.CTkFrame(
                self.scroll,
                fg_color=COLORS["background"],
                corner_radius=10,
            )
            row.pack(fill="x", padx=12, pady=6)

            ctk.CTkLabel(
                row,
                text=f"{item.product.name} ({format_rupiah(item.product.get_final_price())})",
                font=("DM Sans", 13, "bold"),
                text_color=COLORS["text_primary"],
            ).pack(side="left", padx=12, pady=10)

            ctk.CTkButton(
                row,
                text="Hapus",
                width=65,
                fg_color=COLORS["danger"],
                command=lambda pid=item.product.id: self._update_qty(pid, 0),
            ).pack(side="right", padx=8, pady=8)

            ctk.CTkButton(
                row,
                text="+",
                width=32,
                fg_color=COLORS["primary"],
                command=lambda pid=item.product.id, q=item.quantity: self._update_qty(pid, q + 1),
            ).pack(side="right", padx=4)

            ctk.CTkLabel(row, text=str(item.quantity), width=30).pack(side="right")

            ctk.CTkButton(
                row,
                text="-",
                width=32,
                fg_color=COLORS["secondary"],
                text_color=COLORS["primary"],
                command=lambda pid=item.product.id, q=item.quantity: self._update_qty(pid, q - 1),
            ).pack(side="right", padx=4)

        self.total_label.configure(
            text=f"Total (termasuk ongkir simulasi): {format_rupiah(cart.get_grand_total())}"
        )

    def _update_qty(self, product_id: int, qty: int) -> None:
        try:
            self._cart_service.update_quantity(self._customer.id, product_id, qty)
            self.refresh()
        except Exception as exc:
            messagebox.showerror("Stok", str(exc))


class CheckoutFrame(ctk.CTkFrame):
    """Halaman checkout simulasi akademik."""

    def __init__(
        self,
        master,
        customer: Customer,
        cart_service: CartService,
        order_service: OrderService,
        on_success: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color=COLORS["card"], corner_radius=14)
        self._customer = customer
        self._cart_service = cart_service
        self._order_service = order_service
        self._on_success = on_success

        ctk.CTkLabel(
            self,
            text="Checkout Pesanan Simulasi",
            font=("Plus Jakarta Sans", 20, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=24, pady=(20, 6))

        ctk.CTkLabel(
            self,
            text="Catatan: Pembayaran bersifat simulasi akademik tanpa transaksi nyata.",
            font=("DM Sans", 12),
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", padx=24, pady=(0, 14))

        self.addr_entry = ctk.CTkEntry(
            self, placeholder_text="Alamat Pengiriman Simulasi", width=520, height=40
        )
        self.addr_entry.insert(0, customer.address or "Jl. Kesehatan Kampus No. 15")
        self.addr_entry.pack(anchor="w", padx=24, pady=6)

        self.pay_menu = ctk.CTkOptionMenu(
            self,
            values=[
                "Transfer Bank Simulasi",
                "Virtual Account Simulasi",
                "COD Simulasi",
            ],
            width=300,
            fg_color=COLORS["secondary"],
            text_color=COLORS["text_primary"],
            button_color=COLORS["primary"],
        )
        self.pay_menu.pack(anchor="w", padx=24, pady=10)

        self.summary_label = ctk.CTkLabel(
            self,
            text="",
            font=("DM Sans", 13, "bold"),
            text_color=COLORS["primary"],
        )
        self.summary_label.pack(anchor="w", padx=24, pady=10)

        ctk.CTkButton(
            self,
            text="Konfirmasi Pesanan Simulasi",
            height=42,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self._confirm,
        ).pack(anchor="w", padx=24, pady=(8, 24))

        cart = self._cart_service.load_cart(self._customer.id)
        self.summary_label.configure(
            text=f"Total Pembayaran Simulasi: {format_rupiah(cart.get_grand_total())}"
        )

    def _confirm(self) -> None:
        try:
            cart = self._cart_service.load_cart(self._customer.id)
            order = self._order_service.checkout_simulation(
                cart=cart,
                customer_name=self._customer.full_name,
                shipping_address=self.addr_entry.get(),
                payment_method=self.pay_menu.get(),
            )
            messagebox.showinfo(
                "Pesanan Berhasil",
                f"Pesanan simulasi {order.order_number} berhasil dibuat!",
            )
            self._on_success()
        except Exception as exc:
            messagebox.showerror("Checkout Gagal", str(exc))


class OrderFrame(ctk.CTkFrame):
    """Riwayat pesanan milik customer."""

    def __init__(self, master, customer: Customer, order_service: OrderService) -> None:
        super().__init__(master, fg_color="transparent")
        scroll = ctk.CTkScrollableFrame(self, fg_color=COLORS["card"], corner_radius=14)
        scroll.pack(fill="both", expand=True)

        orders = order_service.list_orders(user_id=customer.id)
        if not orders:
            ctk.CTkLabel(
                scroll,
                text="Belum ada riwayat pesanan.",
                text_color=COLORS["text_secondary"],
            ).pack(pady=40)
            return

        for o in orders:
            box = ctk.CTkFrame(scroll, fg_color=COLORS["background"], corner_radius=10)
            box.pack(fill="x", padx=12, pady=6)
            ctk.CTkLabel(
                box,
                text=f"{o.order_number}  |  {o.status}  |  {format_rupiah(o.total_amount)}",
                font=("Plus Jakarta Sans", 13, "bold"),
                text_color=COLORS["text_primary"],
            ).pack(anchor="w", padx=14, pady=(10, 2))
            ctk.CTkLabel(
                box,
                text=f"Tanggal: {o.created_at}  |  Alamat: {o.shipping_address}",
                font=("DM Sans", 11),
                text_color=COLORS["text_secondary"],
            ).pack(anchor="w", padx=14, pady=(0, 10))


class CustomerDashboard(ctk.CTkFrame):
    """Workspace utama Customer dengan navigasi Katalog, Keranjang, Pesanan."""

    def __init__(
        self,
        master,
        customer: Customer,
        product_service: ProductService,
        cart_service: CartService,
        order_service: OrderService,
        image_manager: ImageManager,
        on_logout: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color=COLORS["background"])
        self._customer = customer
        self._product_service = product_service
        self._cart_service = cart_service
        self._order_service = order_service
        self._image_manager = image_manager

        topbar = ctk.CTkFrame(self, fg_color=COLORS["card"], height=58, corner_radius=0)
        topbar.pack(fill="x")

        ctk.CTkLabel(
            topbar,
            text=f"MEDICARE PHARMACY  —  Halo, {customer.full_name}",
            font=("Plus Jakarta Sans", 15, "bold"),
            text_color=COLORS["primary"],
        ).pack(side="left", padx=20, pady=14)

        ctk.CTkButton(
            topbar,
            text="Logout",
            width=80,
            fg_color=COLORS["secondary"],
            text_color=COLORS["primary"],
            command=on_logout,
        ).pack(side="right", padx=16, pady=12)

        for label, view_name in [
            ("Pesanan Saya", "orders"),
            ("Keranjang", "cart"),
            ("Katalog", "catalog"),
        ]:
            ctk.CTkButton(
                topbar,
                text=label,
                width=110,
                fg_color="transparent",
                text_color=COLORS["text_primary"],
                hover_color=COLORS["secondary"],
                command=lambda v=view_name: self._show_view(v),
            ).pack(side="right", padx=4)

        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.pack(fill="both", expand=True, padx=20, pady=16)
        self._show_view("catalog")

    def _clear(self) -> None:
        for w in self.content.winfo_children():
            w.destroy()

    def _show_view(self, view_name: str, detail_product: Optional[Product] = None) -> None:
        self._clear()
        if view_name == "catalog":
            ProductFrame(
                self.content,
                self._product_service,
                self._image_manager,
                on_open_detail=lambda p: self._show_view("detail", p),
                on_add_to_cart=lambda p: self._add_to_cart(p, 1),
            ).pack(fill="both", expand=True)
        elif view_name == "detail" and detail_product:
            ProductDetailFrame(
                self.content,
                detail_product,
                self._image_manager,
                on_add=self._add_to_cart,
                on_back=lambda: self._show_view("catalog"),
            ).pack(fill="both", expand=True)
        elif view_name == "cart":
            CartFrame(
                self.content,
                self._customer,
                self._cart_service,
                on_checkout=lambda: self._show_view("checkout"),
            ).pack(fill="both", expand=True)
        elif view_name == "checkout":
            CheckoutFrame(
                self.content,
                self._customer,
                self._cart_service,
                self._order_service,
                on_success=lambda: self._show_view("orders"),
            ).pack(fill="both", expand=True)
        elif view_name == "orders":
            OrderFrame(self.content, self._customer, self._order_service).pack(
                fill="both", expand=True
            )

    def _add_to_cart(self, product: Product, qty: int) -> None:
        try:
            self._cart_service.add_item(self._customer.id, product.id, qty)
            messagebox.showinfo(
                "Keranjang", f"'{product.name}' ditambahkan ke keranjang."
            )
        except Exception as exc:
            messagebox.showerror("Gagal", str(exc))
