from __future__ import annotations

from tkinter import messagebox
from typing import Callable
import customtkinter as ctk
from models.order import Order
from models.user import User
from services.cart_service import CartService
from services.order_service import OrderService
from gui.theme import (
    AMBER,
    AMBER_HOVER,
    BG_CARD,
    BG_MUTED,
    BG_PAGE,
    BORDER_COLOR,
    FONT_FAMILY,
    NAVY,
    NAVY_DARK,
    SUCCESS_GREEN,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    format_rupiah,
)


class CheckoutFrame(ctk.CTkFrame):
    """Halaman checkout simulasi lengkap dengan pilihan pengiriman, pembayaran, dan bukti transaksi."""

    def __init__(
        self,
        master,
        user: User,
        cart_service: CartService,
        order_service: OrderService,
        on_back_to_cart: Callable[[], None],
        on_order_completed: Callable[[Order], None],
    ) -> None:
        super().__init__(master, fg_color=BG_PAGE)
        self._user = user
        self._cart_service = cart_service
        self._order_service = order_service
        self._on_back_to_cart = on_back_to_cart
        self._on_order_completed = on_order_completed

        self._shipping_var = ctk.StringVar(value="delivery")
        self._payment_var = ctk.StringVar(value=OrderService.PAYMENT_METHODS[0])
        self._build_ui()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(16, 8))
        ctk.CTkButton(
            header,
            text="← Kembali ke Keranjang",
            fg_color=BG_CARD,
            border_width=1,
            border_color=BORDER_COLOR,
            text_color=NAVY,
            hover_color=BG_MUTED,
            height=36,
            font=(FONT_FAMILY, 12, "bold"),
            command=self._on_back_to_cart,
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="Checkout & Pembayaran Simulasi",
            font=(FONT_FAMILY, 22, "bold"),
            text_color=TEXT_PRIMARY,
        ).pack(side="left", padx=18)

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=24, pady=(4, 20))
        body.grid_columnconfigure(0, weight=6)
        body.grid_columnconfigure(1, weight=4)
        body.grid_rowconfigure(0, weight=1)

        # Kolom kiri: Form Pelanggan, Pengiriman, Pembayaran
        left = ctk.CTkScrollableFrame(
            body,
            fg_color=BG_CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 14), pady=4)
        left.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            left,
            text="1. Informasi Penerima",
            font=(FONT_FAMILY, 15, "bold"),
            text_color=TEXT_PRIMARY,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 8))

        ctk.CTkLabel(
            left, text="Nama Penerima", font=(FONT_FAMILY, 11, "bold"), text_color=TEXT_SECONDARY, anchor="w"
        ).grid(row=1, column=0, sticky="ew", padx=20)
        self._name_entry = ctk.CTkEntry(left, height=38, border_color=BORDER_COLOR)
        self._name_entry.insert(0, self._user.full_name)
        self._name_entry.grid(row=2, column=0, sticky="ew", padx=20, pady=(4, 10))

        ctk.CTkLabel(
            left, text="Alamat Pengiriman Lengkap", font=(FONT_FAMILY, 11, "bold"), text_color=TEXT_SECONDARY, anchor="w"
        ).grid(row=3, column=0, sticky="ew", padx=20)
        self._address_box = ctk.CTkTextbox(
            left, height=76, border_width=1, border_color=BORDER_COLOR
        )
        self._address_box.insert("1.0", self._user.address or "Jl. Merdeka No. 10, Jakarta Pusat")
        self._address_box.grid(row=4, column=0, sticky="ew", padx=20, pady=(4, 16))

        ctk.CTkLabel(
            left,
            text="2. Metode Pengiriman / Pengambilan",
            font=(FONT_FAMILY, 15, "bold"),
            text_color=TEXT_PRIMARY,
            anchor="w",
        ).grid(row=5, column=0, sticky="ew", padx=20, pady=(4, 8))

        ship_box = ctk.CTkFrame(left, fg_color=BG_MUTED, corner_radius=10)
        ship_box.grid(row=6, column=0, sticky="ew", padx=20, pady=(0, 16))
        ctk.CTkRadioButton(
            ship_box,
            text="Pengiriman Kurir Reguler (Rp15.000 — Gratis jika belanja >= Rp150.000)",
            variable=self._shipping_var,
            value="delivery",
            font=(FONT_FAMILY, 12),
            command=self._refresh_totals,
        ).pack(anchor="w", padx=14, pady=(12, 6))
        ctk.CTkRadioButton(
            ship_box,
            text="Ambil di Toko / Store Pickup (Gratis Rp0)",
            variable=self._shipping_var,
            value="pickup",
            font=(FONT_FAMILY, 12),
            command=self._refresh_totals,
        ).pack(anchor="w", padx=14, pady=(4, 12))

        ctk.CTkLabel(
            left,
            text="3. Metode Pembayaran (Simulasi Akademik)",
            font=(FONT_FAMILY, 15, "bold"),
            text_color=TEXT_PRIMARY,
            anchor="w",
        ).grid(row=7, column=0, sticky="ew", padx=20, pady=(4, 8))

        pay_box = ctk.CTkFrame(left, fg_color=BG_MUTED, corner_radius=10)
        pay_box.grid(row=8, column=0, sticky="ew", padx=20, pady=(0, 20))
        for method in OrderService.PAYMENT_METHODS:
            ctk.CTkRadioButton(
                pay_box,
                text=method,
                variable=self._payment_var,
                value=method,
                font=(FONT_FAMILY, 12),
            ).pack(anchor="w", padx=14, pady=7)

        # Kolom kanan: Daftar barang & Total Pembayaran
        self._right = ctk.CTkFrame(
            body,
            fg_color=BG_CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        self._right.grid(row=0, column=1, sticky="new", pady=4)
        self._right.grid_columnconfigure(0, weight=1)
        self._refresh_totals()

    def _refresh_totals(self) -> None:
        for w in self._right.winfo_children():
            w.destroy()

        cart = self._cart_service.get_cart(self._user.id)
        strategy = self._order_service.resolve_shipping_strategy(self._shipping_var.get())
        shipping_cost = strategy.calculate_cost(cart.subtotal)
        grand_total = cart.subtotal + shipping_cost

        ctk.CTkLabel(
            self._right,
            text="Daftar Barang & Pembayaran",
            font=(FONT_FAMILY, 16, "bold"),
            text_color=TEXT_PRIMARY,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 10))

        items_frame = ctk.CTkScrollableFrame(self._right, fg_color=BG_PAGE, height=190, corner_radius=10)
        items_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 14))
        items_frame.grid_columnconfigure(0, weight=1)

        for idx, item in enumerate(cart.items):
            line = ctk.CTkFrame(items_frame, fg_color="transparent")
            line.grid(row=idx, column=0, sticky="ew", padx=8, pady=4)
            ctk.CTkLabel(
                line,
                text=f"{item.quantity}x {item.product.name[:34]}",
                font=(FONT_FAMILY, 12),
                text_color=TEXT_PRIMARY,
                anchor="w",
            ).pack(side="left")
            ctk.CTkLabel(
                line,
                text=format_rupiah(item.subtotal),
                font=(FONT_FAMILY, 12, "bold"),
                text_color=NAVY,
            ).pack(side="right")

        self._row(self._right, "Subtotal Produk", format_rupiah(cart.subtotal), 2)
        self._row(self._right, "Hemat Diskon", f"- {format_rupiah(cart.total_discount)}", 3, amber=True)
        self._row(
            self._right,
            "Biaya Pengiriman",
            "Gratis (Rp0)" if shipping_cost == 0 else format_rupiah(shipping_cost),
            4,
        )

        ctk.CTkFrame(self._right, height=1, fg_color=BORDER_COLOR).grid(
            row=5, column=0, sticky="ew", padx=20, pady=10
        )

        gt_row = ctk.CTkFrame(self._right, fg_color="transparent")
        gt_row.grid(row=6, column=0, sticky="ew", padx=20, pady=(0, 14))
        ctk.CTkLabel(
            gt_row, text="Total Pembayaran", font=(FONT_FAMILY, 15, "bold"), text_color=TEXT_PRIMARY
        ).pack(side="left")
        ctk.CTkLabel(
            gt_row, text=format_rupiah(grand_total), font=(FONT_FAMILY, 20, "bold"), text_color=NAVY
        ).pack(side="right")

        ctk.CTkButton(
            self._right,
            text="Konfirmasi & Bayar Pesanan",
            height=44,
            fg_color=AMBER,
            hover_color=AMBER_HOVER,
            font=(FONT_FAMILY, 13, "bold"),
            command=self._confirm_order,
        ).grid(row=7, column=0, sticky="ew", padx=20, pady=(0, 10))

        ctk.CTkLabel(
            self._right,
            text="Transaksi bersifat simulasi untuk pengujian akademik.",
            font=(FONT_FAMILY, 10),
            text_color=TEXT_MUTED,
        ).grid(row=8, column=0, pady=(0, 16))

    def _row(self, parent, k: str, v: str, r: int, amber: bool = False) -> None:
        fr = ctk.CTkFrame(parent, fg_color="transparent")
        fr.grid(row=r, column=0, sticky="ew", padx=20, pady=3)
        ctk.CTkLabel(fr, text=k, font=(FONT_FAMILY, 12), text_color=TEXT_SECONDARY).pack(side="left")
        ctk.CTkLabel(
            fr,
            text=v,
            font=(FONT_FAMILY, 12, "bold"),
            text_color=AMBER if amber else TEXT_PRIMARY,
        ).pack(side="right")

    def _confirm_order(self) -> None:
        name = self._name_entry.get().strip()
        address = self._address_box.get("1.0", "end").strip()
        try:
            order = self._order_service.checkout(
                user_id=self._user.id,
                customer_name=name,
                shipping_address=address,
                shipping_method_code=self._shipping_var.get(),
                payment_method=self._payment_var.get(),
            )
            self._show_receipt_modal(order)
            self._on_order_completed(order)
        except ValueError as err:
            messagebox.showwarning("Validasi Checkout", str(err))
        except Exception as exc:
            messagebox.showerror("Gagal Memproses Pesanan", str(exc))

    def _show_receipt_modal(self, order: Order) -> None:
        modal = ctk.CTkToplevel(self)
        modal.title(f"Bukti Transaksi — {order.order_code}")
        modal.geometry("500x540")
        modal.transient(self.winfo_toplevel())
        modal.grab_set()
        modal.configure(fg_color=BG_CARD)

        ctk.CTkLabel(
            modal,
            text="Pesanan Berhasil Dikonfirmasi!",
            font=(FONT_FAMILY, 18, "bold"),
            text_color=SUCCESS_GREEN,
        ).pack(pady=(22, 4))
        ctk.CTkLabel(
            modal,
            text=f"Kode Transaksi: {order.order_code}",
            font=(FONT_FAMILY, 13, "bold"),
            text_color=NAVY,
        ).pack(pady=(0, 14))

        box = ctk.CTkScrollableFrame(modal, fg_color=BG_PAGE, corner_radius=12, width=440, height=340)
        box.pack(padx=24, pady=(0, 16), fill="both", expand=True)

        lines = [
            f"Penerima      : {order.customer_name}",
            f"Pengiriman    : {order.shipping_method}",
            f"Alamat        : {order.shipping_address}",
            f"Pembayaran    : {order.payment_method}",
            f"Status        : {order.status}",
            "-" * 46,
            "Rincian Produk:",
        ]
        for it in order.items:
            lines.append(f"• {it.quantity}x {it.product_name}  =  {format_rupiah(it.subtotal)}")
        lines.extend(
            [
                "-" * 46,
                f"Subtotal      : {format_rupiah(order.subtotal)}",
                f"Hemat Diskon  : {format_rupiah(order.discount_total)}",
                f"Ongkos Kirim  : {format_rupiah(order.shipping_cost)}",
                f"TOTAL BAYAR   : {format_rupiah(order.grand_total)}",
            ]
        )

        ctk.CTkLabel(
            box,
            text="\n".join(lines),
            font=("Consolas", 12),
            text_color=TEXT_PRIMARY,
            justify="left",
            anchor="nw",
        ).pack(padx=14, pady=14, fill="both", expand=True)

        ctk.CTkButton(
            modal,
            text="Tutup & Lihat Riwayat Pesanan",
            height=40,
            fg_color=NAVY,
            hover_color=NAVY_DARK,
            font=(FONT_FAMILY, 12, "bold"),
            command=modal.destroy,
        ).pack(pady=(0, 20), padx=24, fill="x")
        modal.wait_window()
