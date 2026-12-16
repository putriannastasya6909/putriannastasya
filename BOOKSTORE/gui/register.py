from __future__ import annotations

from tkinter import messagebox
import customtkinter as ctk
from gui.theme import (
    BG_CARD,
    BG_MUTED,
    BG_PAGE,
    BORDER_COLOR,
    FONT_FAMILY,
    NAVY,
    NAVY_DARK,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


class RegisterFrame(ctk.CTkFrame):
    """Halaman registrasi akun pelanggan baru."""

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
            width=520,
        )
        card.grid(row=0, column=0, padx=24, pady=20)
        card.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(card, fg_color=NAVY, corner_radius=12)
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 12))
        ctk.CTkLabel(
            header,
            text="Daftar Akun Pelanggan",
            font=(FONT_FAMILY, 20, "bold"),
            text_color="#FFFFFF",
        ).pack(pady=(14, 2))
        ctk.CTkLabel(
            header,
            text="Nikmati kemudahan belanja buku & alat tulis di BOOKSTORE",
            font=(FONT_FAMILY, 12),
            text_color="#CBD5E1",
        ).pack(pady=(0, 12))

        form = ctk.CTkFrame(card, fg_color="transparent")
        form.grid(row=1, column=0, sticky="ew", padx=28)
        form.grid_columnconfigure((0, 1), weight=1)

        self._name_entry = self._add_field(form, "Nama Lengkap *", "Nama lengkap Anda", 0, 0, span=2)
        self._email_entry = self._add_field(form, "Email *", "nama@email.com", 2, 0)
        self._phone_entry = self._add_field(form, "Nomor Telepon", "0812xxxxxxxx", 2, 1)
        self._address_entry = self._add_field(
            form, "Alamat Pengiriman", "Jalan, Kota, Kode Pos", 4, 0, span=2
        )
        self._pw_entry = self._add_field(
            form, "Kata Sandi *", "Minimal 4 karakter", 6, 0, show="*"
        )
        self._confirm_entry = self._add_field(
            form, "Konfirmasi Sandi *", "Ulangi kata sandi", 6, 1, show="*"
        )

        self._error_label = ctk.CTkLabel(
            form, text="", font=(FONT_FAMILY, 11), text_color="#B91C1C"
        )
        self._error_label.grid(row=8, column=0, columnspan=2, sticky="w", pady=(4, 6))

        ctk.CTkButton(
            form,
            text="Daftar Sekarang",
            height=42,
            fg_color=NAVY,
            hover_color=NAVY_DARK,
            font=(FONT_FAMILY, 13, "bold"),
            command=self._handle_register,
        ).grid(row=9, column=0, columnspan=2, sticky="ew", pady=(4, 10))

        footer = ctk.CTkFrame(card, fg_color="transparent")
        footer.grid(row=2, column=0, sticky="ew", padx=28, pady=(0, 18))
        footer.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            footer,
            text="Sudah Punya Akun? Masuk",
            fg_color="transparent",
            border_width=1,
            border_color=BORDER_COLOR,
            text_color=NAVY,
            hover_color=BG_MUTED,
            height=36,
            command=self._app.show_login,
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

    def _add_field(
        self,
        parent,
        label: str,
        placeholder: str,
        row: int,
        col: int,
        span: int = 1,
        show: str = "",
    ) -> ctk.CTkEntry:
        ctk.CTkLabel(
            parent, text=label, font=(FONT_FAMILY, 11, "bold"), text_color=TEXT_PRIMARY
        ).grid(row=row, column=col, columnspan=span, sticky="w", padx=4, pady=(6, 2))
        entry = ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            height=38,
            border_color=BORDER_COLOR,
            show=show,
        )
        entry.grid(row=row + 1, column=col, columnspan=span, sticky="ew", padx=4, pady=(0, 4))
        return entry

    def _handle_register(self) -> None:
        try:
            user = self._app.auth_service.register_customer(
                full_name=self._name_entry.get(),
                email=self._email_entry.get(),
                password=self._pw_entry.get(),
                confirm_password=self._confirm_entry.get(),
                phone=self._phone_entry.get(),
                address=self._address_entry.get(),
            )
            self._error_label.configure(text="")
            messagebox.showinfo(
                "Registrasi Berhasil",
                f"Selamat datang, {user.full_name}! Akun Anda berhasil dibuat.",
            )
            self._app.on_login_success(user)
        except ValueError as err:
            self._error_label.configure(text=str(err))
        except Exception as exc:
            messagebox.showerror("Kesalahan Sistem", f"Registrasi gagal: {exc}")
