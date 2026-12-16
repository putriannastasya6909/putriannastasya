from __future__ import annotations

from tkinter import messagebox
from typing import Callable
import customtkinter as ctk
from models.cart import Cart
from services.cart_service import CartService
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
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    format_rupiah,
)


class CartFrame(ctk.CTkFrame):
    """Halaman keranjang belanja pelanggan dengan kontrol jumlah, subtotal, dan checkout."""

    def __init__(
        self,
        master,
        user_id: int,
        cart_service: CartService,
        image_manager: ImageManager,
        on_back: Callable[[], None],
        on_proceed_checkout: Callable[[], None],
        on_cart_changed: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color=BG_PAGE)
        self._user_id = user_id
        self._cart_service = cart_service
        self._image_manager = image_manager
        self._on_back = on_back
        self._on_proceed_checkout = on_proceed_checkout
        self._on_cart_changed = on_cart_changed
        self._build_ui()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(16, 8))
        ctk.CTkButton(
            header,
            text="← Lanjut Belanja",
            fg_color=BG_CARD,
            border_width=1,
            border_color=BORDER_COLOR,
            text_color=NAVY,
            hover_color=BG_MUTED,
            height=36,
            font=(FONT_FAMILY, 12, "bold"),
            command=self._on_back,
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="Keranjang Belanja",
            font=(FONT_FAMILY, 22, "bold"),
            text_color=TEXT_PRIMARY,
        ).pack(side="left", padx=18)

        self._body = ctk.CTkFrame(self, fg_color="transparent")
        self._body.grid(row=1, column=0, sticky="nsew", padx=24, pady=(4, 20))
        self._body.grid_columnconfigure(0, weight=7)
        self._body.grid_columnconfigure(1, weight=3)
        self._body.grid_rowconfigure(0, weight=1)

        self.refresh()

    def refresh(self) -> None:
        for widget in self._body.winfo_children():
            widget.destroy()

        cart: Cart = self._cart_service.get_cart(self._user_id)

        if cart.is_empty:
            empty_box = ctk.CTkFrame(
                self._body,
                fg_color=BG_CARD,
                corner_radius=14,
                border_width=1,
                border_color=BORDER_COLOR,
            )
            empty_box.grid(row=0, column=0, columnspan=2, sticky="nsew", pady=8)
            ctk.CTkLabel(
                empty_box,
                text="Keranjang Belanja Anda Masih Kosong",
                font=(FONT_FAMILY, 18, "bold"),
                text_color=TEXT_PRIMARY,
            ).pack(pady=(90, 8))
            ctk.CTkLabel(
                empty_box,
                text="Jelajahi katalog buku, komik, dan alat tulis pilihan untuk mulai berbelanja.",
                font=(FONT_FAMILY, 13),
                text_color=TEXT_SECONDARY,
            ).pack(pady=(0, 20))
            ctk.CTkButton(
                empty_box,
                text="Lihat Katalog Produk",
                height=40,
                fg_color=NAVY,
                hover_color=NAVY_DARK,
                font=(FONT_FAMILY, 13, "bold"),
                command=self._on_back,
            ).pack()
            return

        # Daftar item
        list_scroll = ctk.CTkScrollableFrame(
            self._body,
            fg_color=BG_CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        list_scroll.grid(row=0, column=0, sticky="nsew", padx=(0, 14), pady=4)
        list_scroll.grid_columnconfigure(0, weight=1)

        for idx, item in enumerate(cart.items):
            row = ctk.CTkFrame(
                list_scroll,
                fg_color=BG_PAGE,
                corner_radius=10,
                border_width=1,
                border_color=BORDER_COLOR,
            )
            row.grid(row=idx, column=0, sticky="ew", padx=12, pady=8)
            row.grid_columnconfigure(1, weight=1)

            thumb = self._image_manager.get_ctk_image(item.product.image_path, size=(76, 92))
            ctk.CTkLabel(row, text="", image=thumb).grid(row=0, column=0, padx=12, pady=10)

            info = ctk.CTkFrame(row, fg_color="transparent")
            info.grid(row=0, column=1, sticky="ew", padx=6, pady=10)
            ctk.CTkLabel(
                info,
                text=item.product.name,
                font=(FONT_FAMILY, 14, "bold"),
                text_color=TEXT_PRIMARY,
                anchor="w",
            ).pack(anchor="w")
            ctk.CTkLabel(
                info,
                text=f"{item.product.author_or_brand} · Stok tersedia: {item.product.stock}",
                font=(FONT_FAMILY, 11),
                text_color=TEXT_MUTED,
                anchor="w",
            ).pack(anchor="w", pady=(2, 6))
            ctk.CTkLabel(
                info,
                text=f"Harga satuan: {format_rupiah(item.unit_final_price)}",
                font=(FONT_FAMILY, 12, "bold"),
                text_color=NAVY,
                anchor="w",
            ).pack(anchor="w")

            ctrl = ctk.CTkFrame(row, fg_color="transparent")
            ctrl.grid(row=0, column=2, padx=14, pady=10, sticky="e")

            qty_bar = ctk.CTkFrame(ctrl, fg_color="transparent")
            qty_bar.pack(anchor="e")

            ctk.CTkButton(
                qty_bar,
                text="−",
                width=30,
                height=30,
                fg_color=BG_CARD,
                border_width=1,
                border_color=BORDER_COLOR,
                text_color=NAVY,
                hover_color=BG_MUTED,
                command=lambda pid=item.product.id, q=item.quantity - 1: self._update_qty(pid, q),
            ).pack(side="left")

            ctk.CTkLabel(
                qty_bar,
                text=str(item.quantity),
                width=36,
                font=(FONT_FAMILY, 13, "bold"),
                text_color=TEXT_PRIMARY,
            ).pack(side="left")

            ctk.CTkButton(
                qty_bar,
                text="+",
                width=30,
                height=30,
                fg_color=BG_CARD,
                border_width=1,
                border_color=BORDER_COLOR,
                text_color=NAVY,
                hover_color=BG_MUTED,
                command=lambda pid=item.product.id, q=item.quantity + 1: self._update_qty(pid, q),
            ).pack(side="left")

            ctk.CTkLabel(
                ctrl,
                text=f"Subtotal: {format_rupiah(item.subtotal)}",
                font=(FONT_FAMILY, 13, "bold"),
                text_color=TEXT_PRIMARY,
            ).pack(anchor="e", pady=(8, 4))

            ctk.CTkButton(
                ctrl,
                text="Hapus",
                width=74,
                height=26,
                fg_color="#FEE2E2",
                hover_color="#FECACA",
                text_color=DANGER_RED,
                font=(FONT_FAMILY, 11, "bold"),
                command=lambda pid=item.product.id: self._remove_item(pid),
            ).pack(anchor="e")

        # Panel Ringkasan
        summary = ctk.CTkFrame(
            self._body,
            fg_color=BG_CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        summary.grid(row=0, column=1, sticky="new", pady=4)
        summary.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            summary,
            text="Ringkasan Belanja",
            font=(FONT_FAMILY, 16, "bold"),
            text_color=TEXT_PRIMARY,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 14))

        self._summary_row(summary, "Total Barang", f"{cart.total_items} item", 1)
        self._summary_row(summary, "Harga Awal", format_rupiah(cart.original_subtotal), 2)
        self._summary_row(summary, "Total Hemat Diskon", f"- {format_rupiah(cart.total_discount)}", 3, highlight=True)

        ctk.CTkFrame(summary, height=1, fg_color=BORDER_COLOR).grid(
            row=4, column=0, sticky="ew", padx=20, pady=12
        )

        total_row = ctk.CTkFrame(summary, fg_color="transparent")
        total_row.grid(row=5, column=0, sticky="ew", padx=20, pady=(0, 18))
        ctk.CTkLabel(
            total_row, text="Total Belanja", font=(FONT_FAMILY, 14, "bold"), text_color=TEXT_PRIMARY
        ).pack(side="left")
        ctk.CTkLabel(
            total_row, text=format_rupiah(cart.subtotal), font=(FONT_FAMILY, 18, "bold"), text_color=NAVY
        ).pack(side="right")

        ctk.CTkButton(
            summary,
            text="Lanjutkan Checkout",
            height=44,
            fg_color=AMBER,
            hover_color=AMBER_HOVER,
            font=(FONT_FAMILY, 13, "bold"),
            command=self._on_proceed_checkout,
        ).grid(row=6, column=0, sticky="ew", padx=20, pady=(0, 20))

    def _summary_row(self, parent, label: str, val: str, row_idx: int, highlight: bool = False) -> None:
        r = ctk.CTkFrame(parent, fg_color="transparent")
        r.grid(row=row_idx, column=0, sticky="ew", padx=20, pady=4)
        ctk.CTkLabel(r, text=label, font=(FONT_FAMILY, 12), text_color=TEXT_SECONDARY).pack(side="left")
        ctk.CTkLabel(
            r,
            text=val,
            font=(FONT_FAMILY, 12, "bold"),
            text_color=AMBER if highlight else TEXT_PRIMARY,
        ).pack(side="right")

    def _update_qty(self, product_id: int, new_qty: int) -> None:
        try:
            self._cart_service.update_quantity(self._user_id, product_id, new_qty)
            self._on_cart_changed()
            self.refresh()
        except ValueError as err:
            messagebox.showwarning("Batas Stok", str(err))

    def _remove_item(self, product_id: int) -> None:
        self._cart_service.remove_item(self._user_id, product_id)
        self._on_cart_changed()
        self.refresh()
