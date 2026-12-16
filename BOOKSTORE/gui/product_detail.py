from __future__ import annotations

from tkinter import messagebox
from typing import Callable
import customtkinter as ctk
from models.product import Product
from services.image_manager import ImageManager
from gui.theme import (
    AMBER,
    AMBER_HOVER,
    BG_CARD,
    BG_MUTED,
    BG_PAGE,
    BORDER_COLOR,
    DANGER_RED,
    FONT_FAMILY,
    NAVY,
    NAVY_DARK,
    SUCCESS_GREEN,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    format_rupiah,
)


class ProductDetailFrame(ctk.CTkFrame):
    """Halaman detail produk lengkap termasuk spesifikasi buku dan kontrol jumlah pembelian."""

    def __init__(
        self,
        master,
        product: Product,
        image_manager: ImageManager,
        on_back: Callable[[], None],
        on_add_to_cart: Callable[[Product, int], None],
        on_buy_now: Callable[[Product, int], None],
    ) -> None:
        super().__init__(master, fg_color=BG_PAGE)
        self._product = product
        self._image_manager = image_manager
        self._on_back = on_back
        self._on_add_to_cart = on_add_to_cart
        self._on_buy_now = on_buy_now
        self._qty = 1
        self._build_ui()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.grid(row=0, column=0, sticky="ew", padx=24, pady=(16, 8))

        ctk.CTkButton(
            top_bar,
            text="← Kembali ke Katalog",
            fg_color=BG_CARD,
            border_width=1,
            border_color=BORDER_COLOR,
            text_color=NAVY,
            hover_color=BG_MUTED,
            height=36,
            font=(FONT_FAMILY, 12, "bold"),
            command=self._on_back,
        ).pack(side="left")

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 20))
        scroll.grid_columnconfigure(0, weight=4)
        scroll.grid_columnconfigure(1, weight=6)

        # Kolom Kiri: Foto Produk Besar
        left_card = ctk.CTkFrame(
            scroll,
            fg_color=BG_CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        left_card.grid(row=0, column=0, sticky="new", padx=(0, 16), pady=8)

        large_img = self._image_manager.get_ctk_image(self._product.image_path, size=(380, 440))
        ctk.CTkLabel(left_card, text="", image=large_img).pack(padx=20, pady=20)

        # Kolom Kanan: Info Produk & Kontrol Pembelian
        right_card = ctk.CTkFrame(
            scroll,
            fg_color=BG_CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        right_card.grid(row=0, column=1, sticky="new", padx=(8, 0), pady=8)
        right_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            right_card,
            text=f"{self._product.category_name}  ·  ★ {self._product.rating:.1f}  ·  Terjual {self._product.sold_count}",
            font=(FONT_FAMILY, 12, "bold"),
            text_color=TEXT_MUTED,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=24, pady=(22, 6))

        ctk.CTkLabel(
            right_card,
            text=self._product.name,
            font=(FONT_FAMILY, 24, "bold"),
            text_color=TEXT_PRIMARY,
            anchor="w",
            justify="left",
            wraplength=560,
        ).grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 4))

        ctk.CTkLabel(
            right_card,
            text=f"Oleh / Merek: {self._product.author_or_brand}",
            font=(FONT_FAMILY, 13),
            text_color=TEXT_SECONDARY,
            anchor="w",
        ).grid(row=2, column=0, sticky="ew", padx=24, pady=(0, 14))

        price_box = ctk.CTkFrame(right_card, fg_color=BG_MUTED, corner_radius=10)
        price_box.grid(row=3, column=0, sticky="ew", padx=24, pady=(0, 16))
        ctk.CTkLabel(
            price_box,
            text=format_rupiah(self._product.discounted_price),
            font=(FONT_FAMILY, 24, "bold"),
            text_color=NAVY,
        ).pack(side="left", padx=16, pady=12)

        if self._product.discount_percent > 0:
            ctk.CTkLabel(
                price_box,
                text=f"Hemat {self._product.discount_percent}% (Normal {format_rupiah(self._product.price)})",
                font=(FONT_FAMILY, 12, "bold"),
                text_color=AMBER,
            ).pack(side="left", padx=(4, 16))

        # Status stok & kontrol jumlah
        stock_color = SUCCESS_GREEN if self._product.is_in_stock else DANGER_RED
        ctk.CTkLabel(
            right_card,
            text=f"Ketersediaan Stok: {self._product.stock} unit ({self._product.stock_status_label})",
            font=(FONT_FAMILY, 12, "bold"),
            text_color=stock_color,
            anchor="w",
        ).grid(row=4, column=0, sticky="ew", padx=24, pady=(0, 12))

        qty_row = ctk.CTkFrame(right_card, fg_color="transparent")
        qty_row.grid(row=5, column=0, sticky="ew", padx=24, pady=(0, 16))

        ctk.CTkLabel(
            qty_row,
            text="Jumlah Pembelian:",
            font=(FONT_FAMILY, 12, "bold"),
            text_color=TEXT_PRIMARY,
        ).pack(side="left", padx=(0, 12))

        ctk.CTkButton(
            qty_row,
            text="−",
            width=34,
            height=34,
            fg_color=BG_MUTED,
            hover_color="#DCE3EC",
            text_color=NAVY,
            font=(FONT_FAMILY, 15, "bold"),
            command=self._dec_qty,
        ).pack(side="left")

        self._qty_label = ctk.CTkLabel(
            qty_row,
            text="1",
            width=44,
            font=(FONT_FAMILY, 14, "bold"),
            text_color=TEXT_PRIMARY,
        )
        self._qty_label.pack(side="left")

        ctk.CTkButton(
            qty_row,
            text="+",
            width=34,
            height=34,
            fg_color=BG_MUTED,
            hover_color="#DCE3EC",
            text_color=NAVY,
            font=(FONT_FAMILY, 15, "bold"),
            command=self._inc_qty,
        ).pack(side="left")

        btn_row = ctk.CTkFrame(right_card, fg_color="transparent")
        btn_row.grid(row=6, column=0, sticky="ew", padx=24, pady=(0, 20))
        btn_row.grid_columnconfigure((0, 1), weight=1)

        state = "normal" if self._product.is_in_stock else "disabled"
        ctk.CTkButton(
            btn_row,
            text="Tambah ke Keranjang",
            height=42,
            fg_color=NAVY,
            hover_color=NAVY_DARK,
            font=(FONT_FAMILY, 13, "bold"),
            state=state,
            command=lambda: self._on_add_to_cart(self._product, self._qty),
        ).grid(row=0, column=0, padx=(0, 8), sticky="ew")

        ctk.CTkButton(
            btn_row,
            text="Beli Sekarang",
            height=42,
            fg_color=AMBER,
            hover_color=AMBER_HOVER,
            font=(FONT_FAMILY, 13, "bold"),
            state=state,
            command=lambda: self._on_buy_now(self._product, self._qty),
        ).grid(row=0, column=1, padx=(8, 0), sticky="ew")

        # Deskripsi
        ctk.CTkLabel(
            right_card,
            text="Deskripsi Produk",
            font=(FONT_FAMILY, 14, "bold"),
            text_color=TEXT_PRIMARY,
            anchor="w",
        ).grid(row=7, column=0, sticky="ew", padx=24, pady=(4, 6))

        ctk.CTkLabel(
            right_card,
            text=self._product.description,
            font=(FONT_FAMILY, 12),
            text_color=TEXT_SECONDARY,
            anchor="w",
            justify="left",
            wraplength=560,
        ).grid(row=8, column=0, sticky="ew", padx=24, pady=(0, 18))

        # Spesifikasi Buku / Fisik
        spec_title = "Detail & Spesifikasi Buku" if self._product.is_book else "Detail Dimensi & Berat"
        ctk.CTkLabel(
            right_card,
            text=spec_title,
            font=(FONT_FAMILY, 14, "bold"),
            text_color=TEXT_PRIMARY,
            anchor="w",
        ).grid(row=9, column=0, sticky="ew", padx=24, pady=(4, 8))

        spec_grid = ctk.CTkFrame(right_card, fg_color=BG_MUTED, corner_radius=10)
        spec_grid.grid(row=10, column=0, sticky="ew", padx=24, pady=(0, 24))
        spec_grid.grid_columnconfigure((0, 1), weight=1)

        specs = []
        if self._product.is_book:
            specs = [
                ("ISBN", self._product.isbn or "-"),
                ("Penerbit", self._product.publisher or "-"),
                ("Jumlah Halaman", f"{self._product.pages} halaman" if self._product.pages else "-"),
                ("Tanggal Terbit", self._product.published_date or "-"),
                ("Format Buku", self._product.book_format or "-"),
                ("Ukuran", self._product.dimensions or "-"),
                ("Berat", f"{self._product.weight_grams} gram" if self._product.weight_grams else "-"),
            ]
        else:
            specs = [
                ("Merek", self._product.author_or_brand),
                ("Kategori", self._product.category_name),
                ("Ukuran", self._product.dimensions or "-"),
                ("Berat", f"{self._product.weight_grams} gram" if self._product.weight_grams else "-"),
            ]

        for idx, (k, v) in enumerate(specs):
            r = idx // 2
            c = idx % 2
            cell = ctk.CTkFrame(spec_grid, fg_color="transparent")
            cell.grid(row=r, column=c, sticky="ew", padx=14, pady=8)
            ctk.CTkLabel(
                cell, text=k, font=(FONT_FAMILY, 10, "bold"), text_color=TEXT_MUTED, anchor="w"
            ).pack(anchor="w")
            ctk.CTkLabel(
                cell, text=v, font=(FONT_FAMILY, 12), text_color=TEXT_PRIMARY, anchor="w"
            ).pack(anchor="w")

    def _inc_qty(self) -> None:
        if self._qty >= self._product.stock:
            messagebox.showwarning("Batas Stok", f"Stok tersisa hanya {self._product.stock} unit.")
            return
        self._qty += 1
        self._qty_label.configure(text=str(self._qty))

    def _dec_qty(self) -> None:
        if self._qty > 1:
            self._qty -= 1
            self._qty_label.configure(text=str(self._qty))
