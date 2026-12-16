from __future__ import annotations

from tkinter import messagebox
from typing import Callable
import customtkinter as ctk

from models.order import Order
from services.order_service import OrderService
from gui.theme import (
    AMBER,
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


class OrderManagementFrame(ctk.CTkFrame):
    """Halaman administrator untuk memantau transaksi dan memperbarui status pesanan."""

    def __init__(
        self,
        master,
        order_service: OrderService,
        on_data_changed: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color=BG_PAGE)
        self._order_service = order_service
        self._on_data_changed = on_data_changed
        self._status_filter = ctk.StringVar(value="Semua")
        self._build_ui()
        self.refresh_orders()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))
        ctk.CTkLabel(
            header,
            text="Data Transaksi & Pesanan Pelanggan",
            font=(FONT_FAMILY, 22, "bold"),
            text_color=TEXT_PRIMARY,
        ).pack(side="left")

        ctk.CTkOptionMenu(
            header,
            values=["Semua"] + Order.VALID_STATUSES,
            variable=self._status_filter,
            width=200,
            height=34,
            fg_color=BG_CARD,
            text_color=TEXT_PRIMARY,
            button_color=NAVY,
            command=lambda _v: self.refresh_orders(),
        ).pack(side="right")

        self._scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self._scroll.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 20))
        self._scroll.grid_columnconfigure(0, weight=1)

    def refresh_orders(self) -> None:
        for w in self._scroll.winfo_children():
            w.destroy()

        orders = self._order_service.get_all_orders(self._status_filter.get())
        if not orders:
            ctk.CTkLabel(
                self._scroll,
                text="Tidak ada pesanan pada filter status ini.",
                font=(FONT_FAMILY, 13),
                text_color=TEXT_MUTED,
            ).grid(row=0, column=0, pady=50)
            return

        for idx, ord_obj in enumerate(orders):
            card = ctk.CTkFrame(
                self._scroll,
                fg_color=BG_CARD,
                corner_radius=12,
                border_width=1,
                border_color=BORDER_COLOR,
            )
            card.grid(row=idx, column=0, sticky="ew", pady=6)
            card.grid_columnconfigure(0, weight=1)

            top = ctk.CTkFrame(card, fg_color=BG_MUTED, corner_radius=8)
            top.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 8))

            ctk.CTkLabel(
                top,
                text=f"{ord_obj.order_code}  ·  {ord_obj.customer_name}  ·  {ord_obj.created_at}",
                font=(FONT_FAMILY, 12, "bold"),
                text_color=TEXT_PRIMARY,
            ).pack(side="left", padx=12, pady=8)

            status_var = ctk.StringVar(value=ord_obj.status)
            ctrl = ctk.CTkFrame(top, fg_color="transparent")
            ctrl.pack(side="right", padx=8, pady=4)

            ctk.CTkOptionMenu(
                ctrl,
                values=Order.VALID_STATUSES,
                variable=status_var,
                width=165,
                height=30,
                fg_color=BG_CARD,
                text_color=TEXT_PRIMARY,
                button_color=NAVY,
            ).pack(side="left", padx=(0, 6))

            ctk.CTkButton(
                ctrl,
                text="Simpan Status",
                width=105,
                height=30,
                fg_color=NAVY,
                hover_color=NAVY_DARK,
                font=(FONT_FAMILY, 11, "bold"),
                command=lambda oid=ord_obj.id, var=status_var: self._update_status(oid, var.get()),
            ).pack(side="left")

            items_txt = "\n".join(
                f"• {it.quantity}x {it.product_name}  —  {format_rupiah(it.subtotal)}"
                for it in ord_obj.items
            )
            ctk.CTkLabel(
                card,
                text=items_txt,
                font=(FONT_FAMILY, 12),
                text_color=TEXT_SECONDARY,
                justify="left",
                anchor="w",
            ).grid(row=1, column=0, sticky="ew", padx=16, pady=(2, 6))

            footer = ctk.CTkFrame(card, fg_color="transparent")
            footer.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 12))
            ctk.CTkLabel(
                footer,
                text=f"Pengiriman: {ord_obj.shipping_method} | Pembayaran: {ord_obj.payment_method} | Alamat: {ord_obj.shipping_address}",
                font=(FONT_FAMILY, 11),
                text_color=TEXT_MUTED,
                wraplength=680,
                anchor="w",
                justify="left",
            ).pack(side="left")
            ctk.CTkLabel(
                footer,
                text=f"Total: {format_rupiah(ord_obj.grand_total)}",
                font=(FONT_FAMILY, 14, "bold"),
                text_color=SUCCESS_GREEN if ord_obj.status == "Selesai" else AMBER,
            ).pack(side="right")

    def _update_status(self, order_id: int, new_status: str) -> None:
        try:
            self._order_service.update_order_status(order_id, new_status)
            self._on_data_changed()
            self.refresh_orders()
            messagebox.showinfo("Status Diperbarui", f"Status pesanan diubah menjadi '{new_status}'.")
        except ValueError as err:
            messagebox.showwarning("Validasi", str(err))
