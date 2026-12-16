from __future__ import annotations

from tkinter import messagebox
import customtkinter as ctk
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
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


class LoginFrame(ctk.CTkFrame):
    """Halaman login untuk Administrator dan Pelanggan."""

    def __init__(self, master, app_controller) -> None:
        super().__init__(master, fg_color=BG_PAGE)
        self._app = app_controller
        self._build_ui()

    def _build_ui(self) -> None:
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        card = ctk.CTkFrame(
            self,
            fg_color=BG_CARD,
            corner_radius=16,
            border_width=1,
            border_color=BORDER_COLOR,
            width=460,
        )
        card.grid(row=0, column=0, padx=24, pady=24)
        card.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(card, fg_color=NAVY, corner_radius=12)
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 16))
        ctk.CTkLabel(
            header,
            text="BOOKSTORE",
            font=(FONT_FAMILY, 22, "bold"),
            text_color="#FFFFFF",
        ).pack(pady=(16, 2))
        ctk.CTkLabel(
            header,
            text="Masuk ke akun pelanggan atau administrator",
            font=(FONT_FAMILY, 12),
            text_color="#CBD5E1",
        ).pack(pady=(0, 14))

        form = ctk.CTkFrame(card, fg_color="transparent")
        form.grid(row=1, column=0, sticky="ew", padx=28)
        form.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            form, text="Email", font=(FONT_FAMILY, 12, "bold"), text_color=TEXT_PRIMARY
        ).grid(row=0, column=0, sticky="w", pady=(4, 4))
        self._email_entry = ctk.CTkEntry(
            form,
            placeholder_text="contoh: budi@pelanggan.id",
            height=40,
            border_color=BORDER_COLOR,
        )
        self._email_entry.grid(row=1, column=0, sticky="ew", pady=(0, 12))

        ctk.CTkLabel(
            form, text="Kata Sandi", font=(FONT_FAMILY, 12, "bold"), text_color=TEXT_PRIMARY
        ).grid(row=2, column=0, sticky="w", pady=(0, 4))
        self._password_entry = ctk.CTkEntry(
            form,
            placeholder_text="Masukkan kata sandi",
            show="*",
            height=40,
            border_color=BORDER_COLOR,
        )
        self._password_entry.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        self._password_entry.bind("<Return>", lambda _e: self._handle_login())

        self._error_label = ctk.CTkLabel(
            form, text="", font=(FONT_FAMILY, 11), text_color="#B91C1C"
        )
        self._error_label.grid(row=4, column=0, sticky="w", pady=(2, 8))

        ctk.CTkButton(
            form,
            text="Masuk Sekarang",
            height=42,
            fg_color=NAVY,
            hover_color=NAVY_DARK,
            font=(FONT_FAMILY, 13, "bold"),
            command=self._handle_login,
        ).grid(row=5, column=0, sticky="ew", pady=(4, 12))

        # Demo quick-fill helper untuk memudahkan pengujian akademik
        demo_box = ctk.CTkFrame(form, fg_color=BG_MUTED, corner_radius=10)
        demo_box.grid(row=6, column=0, sticky="ew", pady=(0, 12))
        demo_box.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            demo_box,
            text="Akun Demo Cepat (Pengujian)",
            font=(FONT_FAMILY, 11, "bold"),
            text_color=TEXT_SECONDARY,
        ).grid(row=0, column=0, columnspan=2, pady=(8, 6))

        ctk.CTkButton(
            demo_box,
            text="Isi Demo Pelanggan",
            height=32,
            fg_color=BLUE_ACCENT,
            hover_color=NAVY,
            font=(FONT_FAMILY, 11, "bold"),
            command=lambda: self._fill_demo("budi@pelanggan.id", "pelanggan123"),
        ).grid(row=1, column=0, padx=(10, 5), pady=(0, 10), sticky="ew")

        ctk.CTkButton(
            demo_box,
            text="Isi Demo Admin",
            height=32,
            fg_color=AMBER,
            hover_color=AMBER_HOVER,
            font=(FONT_FAMILY, 11, "bold"),
            command=lambda: self._fill_demo("admin@bookstore.id", "admin123"),
        ).grid(row=1, column=1, padx=(5, 10), pady=(0, 10), sticky="ew")

        footer = ctk.CTkFrame(card, fg_color="transparent")
        footer.grid(row=2, column=0, sticky="ew", padx=28, pady=(0, 20))
        footer.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            footer,
            text="Daftar Akun Baru",
            fg_color="transparent",
            border_width=1,
            border_color=BORDER_COLOR,
            text_color=NAVY,
            hover_color=BG_MUTED,
            height=36,
            command=self._app.show_register,
        ).grid(row=0, column=0, padx=(0, 6), sticky="ew")

        ctk.CTkButton(
            footer,
            text="Kembali ke Toko",
            fg_color="transparent",
            border_width=1,
            border_color=BORDER_COLOR,
            text_color=TEXT_SECONDARY,
            hover_color=BG_MUTED,
            height=36,
            command=self._app.show_storefront,
        ).grid(row=0, column=1, padx=(6, 0), sticky="ew")

    def _fill_demo(self, email: str, password: str) -> None:
        self._email_entry.delete(0, "end")
        self._email_entry.insert(0, email)
        self._password_entry.delete(0, "end")
        self._password_entry.insert(0, password)
        self._error_label.configure(text="")

    def _handle_login(self) -> None:
        email = self._email_entry.get().strip()
        password = self._password_entry.get()
        try:
            user = self._app.auth_service.login(email, password)
            self._error_label.configure(text="")
            self._app.on_login_success(user)
        except ValueError as err:
            self._error_label.configure(text=str(err))
        except Exception as exc:
            messagebox.showerror("Kesalahan Sistem", f"Gagal masuk: {exc}")
