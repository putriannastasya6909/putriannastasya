from __future__ import annotations

from typing import Callable
import customtkinter as ctk
from models.product import Product
from services.image_manager import ImageManager
from gui.theme import (
    AMBER,
    AMBER_HOVER,
    BG_CARD,
    BG_MUTED,
    BORDER_COLOR,
    DANGER_RED,
    FONT_FAMILY,
    NAVY,
    NAVY_DARK,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    format_rupiah,
)


class ProductCard(ctk.CTkFrame):
    """Komponen kartu produk bergaya toko buku modern dengan gambar, diskon, rating, dan aksi."""

    def __init__(
        self,
        master,
        product: Product,
        image_manager: ImageManager,
        on_open_detail: Callable[[Product], None],
        on_add_to_cart: Callable[[Product], None],
        width: int = 240,
    ) -> None:
        super().__init__(
            master,
            fg_color=BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
            width=width,
        )
        self._product = product
        self._image_manager = image_manager
        self._on_open_detail = on_open_detail
        self._on_add_to_cart = on_add_to_cart
        self._build_ui()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)

        # Wadah foto produk
        img_box = ctk.CTkFrame(self, fg_color="#F4F6F9", corner_radius=10, height=205)
        img_box.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 8))
        img_box.pack_propagate(False)

        ctk_img = self._image_manager.get_ctk_image(self._product.image_path, size=(180, 190))
        img_label = ctk.CTkLabel(img_box, text="", image=ctk_img, cursor="hand2")
        img_label.pack(expand=True, fill="both", padx=6, pady=6)
        img_label.bind("<Button-1>", lambda _e: self._on_open_detail(self._product))

        # Informasi kategori & rating
        meta_row = ctk.CTkFrame(self, fg_color="transparent")
        meta_row.grid(row=1, column=0, sticky="ew", padx=12)
        meta_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            meta_row,
            text=f"{self._product.category_name}",
            font=(FONT_FAMILY, 10, "bold"),
            text_color=TEXT_MUTED,
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            meta_row,
            text=f"★ {self._product.rating:.1f}",
            font=(FONT_FAMILY, 11, "bold"),
            text_color=AMBER,
            anchor="e",
        ).grid(row=0, column=1, sticky="e")

        # Judul produk (klik untuk membuka detail)
        title_text = (
            self._product.name
            if len(self._product.name) <= 44
            else self._product.name[:41] + "..."
        )
        title_btn = ctk.CTkLabel(
            self,
            text=title_text,
            font=(FONT_FAMILY, 13, "bold"),
            text_color=TEXT_PRIMARY,
            anchor="w",
            justify="left",
            wraplength=214,
            height=38,
            cursor="hand2",
        )
        title_btn.grid(row=2, column=0, sticky="ew", padx=12, pady=(4, 2))
        title_btn.bind("<Button-1>", lambda _e: self._on_open_detail(self._product))

        # Penulis / Merek
        author_text = (
            self._product.author_or_brand
            if len(self._product.author_or_brand) <= 28
            else self._product.author_or_brand[:25] + "..."
        )
        ctk.CTkLabel(
            self,
            text=author_text,
            font=(FONT_FAMILY, 11),
            text_color=TEXT_SECONDARY,
            anchor="w",
        ).grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 6))

        # Harga & Diskon
        price_frame = ctk.CTkFrame(self, fg_color="transparent")
        price_frame.grid(row=4, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(
            price_frame,
            text=format_rupiah(self._product.discounted_price),
            font=(FONT_FAMILY, 15, "bold"),
            text_color=NAVY,
        ).pack(side="left")

        if self._product.discount_percent > 0:
            ctk.CTkLabel(
                price_frame,
                text=f"  -{self._product.discount_percent}%",
                font=(FONT_FAMILY, 11, "bold"),
                text_color=AMBER,
            ).pack(side="left")
            ctk.CTkLabel(
                self,
                text=f"Harga normal: {format_rupiah(self._product.price)}",
                font=(FONT_FAMILY, 10),
                text_color=TEXT_MUTED,
                anchor="w",
            ).grid(row=5, column=0, sticky="ew", padx=12, pady=(0, 6))
        else:
            ctk.CTkLabel(
                self,
                text=f"Stok: {self._product.stock} · Terjual {self._product.sold_count}",
                font=(FONT_FAMILY, 10),
                text_color=TEXT_MUTED,
                anchor="w",
            ).grid(row=5, column=0, sticky="ew", padx=12, pady=(0, 6))

        # Baris tombol aksi
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.grid(row=6, column=0, sticky="ew", padx=12, pady=(2, 12))
        actions.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            actions,
            text="Detail",
            height=32,
            fg_color=BG_MUTED,
            hover_color="#E2E8F0",
            text_color=NAVY,
            font=(FONT_FAMILY, 11, "bold"),
            command=lambda: self._on_open_detail(self._product),
        ).grid(row=0, column=0, padx=(0, 4), sticky="ew")

        if self._product.is_in_stock:
            ctk.CTkButton(
                actions,
                text="+ Keranjang",
                height=32,
                fg_color=NAVY,
                hover_color=NAVY_DARK,
                font=(FONT_FAMILY, 11, "bold"),
                command=lambda: self._on_add_to_cart(self._product),
            ).grid(row=0, column=1, padx=(4, 0), sticky="ew")
        else:
            ctk.CTkButton(
                actions,
                text="Stok Habis",
                height=32,
                fg_color="#E2E8F0",
                text_color=DANGER_RED,
                state="disabled",
                font=(FONT_FAMILY, 11, "bold"),
            ).grid(row=0, column=1, padx=(4, 0), sticky="ew")
