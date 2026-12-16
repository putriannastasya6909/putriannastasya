from typing import Callable
import customtkinter as ctk
from models import User
from services import AuthService
from .theme import COLORS


class LoginFrame(ctk.CTkFrame):
    """Form login untuk Admin dan Customer."""

    def __init__(
        self,
        master,
        auth_service: AuthService,
        on_login_success: Callable[[User], None],
        on_go_register: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color=COLORS["background"])
        self._auth = auth_service
        self._on_login_success = on_login_success
        self._on_go_register = on_go_register

        card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card"],
            corner_radius=16,
            border_width=1,
            border_color=COLORS["border"],
            width=420,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            card,
            text="MEDICARE PHARMACY",
            font=("Plus Jakarta Sans", 22, "bold"),
            text_color=COLORS["primary"],
        ).pack(padx=32, pady=(28, 2))

        ctk.CTkLabel(
            card,
            text="Your Everyday Healthcare Partner",
            font=("DM Sans", 12),
            text_color=COLORS["text_secondary"],
        ).pack(padx=32, pady=(0, 18))

        self.email_entry = ctk.CTkEntry(
            card, placeholder_text="Email", width=340, height=40, corner_radius=10
        )
        self.email_entry.pack(padx=32, pady=6)

        self.password_entry = ctk.CTkEntry(
            card,
            placeholder_text="Password",
            show="*",
            width=340,
            height=40,
            corner_radius=10,
        )
        self.password_entry.pack(padx=32, pady=6)

        self.show_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            card,
            text="Tampilkan password",
            variable=self.show_var,
            command=self._toggle_pw,
            font=("DM Sans", 12),
            text_color=COLORS["text_secondary"],
            fg_color=COLORS["primary"],
        ).pack(anchor="w", padx=36, pady=(4, 8))

        self.error_label = ctk.CTkLabel(
            card,
            text="",
            font=("DM Sans", 11),
            text_color=COLORS["danger"],
            wraplength=330,
        )
        self.error_label.pack(padx=32, pady=(0, 6))

        ctk.CTkButton(
            card,
            text="Masuk",
            width=340,
            height=42,
            corner_radius=10,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=("DM Sans", 13, "bold"),
            command=self._handle_login,
        ).pack(padx=32, pady=6)

        ctk.CTkLabel(
            card,
            text="Demo Lokal: admin@medicare.local / Admin123!\nCustomer: customer@medicare.local / Customer123!",
            font=("DM Sans", 11),
            text_color=COLORS["text_secondary"],
            justify="center",
        ).pack(padx=32, pady=(10, 6))

        ctk.CTkButton(
            card,
            text="Belum punya akun? Daftar Customer",
            fg_color="transparent",
            text_color=COLORS["primary"],
            hover_color=COLORS["secondary"],
            font=("DM Sans", 12, "bold"),
            command=self._on_go_register,
        ).pack(padx=32, pady=(4, 24))

    def _toggle_pw(self) -> None:
        self.password_entry.configure(show="" if self.show_var.get() else "*")

    def _handle_login(self) -> None:
        self.error_label.configure(text="")
        try:
            user = self._auth.login(
                self.email_entry.get(), self.password_entry.get()
            )
            self._on_login_success(user)
        except Exception as exc:
            self.error_label.configure(text=str(exc))


class RegisterFrame(ctk.CTkFrame):
    """Form registrasi khusus Customer (role customer otomatis)."""

    def __init__(
        self,
        master,
        auth_service: AuthService,
        on_register_success: Callable[[User], None],
        on_go_login: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color=COLORS["background"])
        self._auth = auth_service
        self._on_register_success = on_register_success
        self._on_go_login = on_go_login

        card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card"],
            corner_radius=16,
            border_width=1,
            border_color=COLORS["border"],
            width=440,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            card,
            text="Registrasi Customer",
            font=("Plus Jakarta Sans", 20, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(padx=32, pady=(24, 4))

        ctk.CTkLabel(
            card,
            text="Akun baru otomatis terdaftar sebagai Customer",
            font=("DM Sans", 12),
            text_color=COLORS["text_secondary"],
        ).pack(padx=32, pady=(0, 14))

        self.name_entry = ctk.CTkEntry(
            card, placeholder_text="Nama Lengkap", width=340, height=38
        )
        self.name_entry.pack(padx=32, pady=5)

        self.email_entry = ctk.CTkEntry(
            card, placeholder_text="Email", width=340, height=38
        )
        self.email_entry.pack(padx=32, pady=5)

        self.phone_entry = ctk.CTkEntry(
            card, placeholder_text="Nomor Telepon", width=340, height=38
        )
        self.phone_entry.pack(padx=32, pady=5)

        self.pw_entry = ctk.CTkEntry(
            card, placeholder_text="Password (min. 6 karakter)", show="*", width=340, height=38
        )
        self.pw_entry.pack(padx=32, pady=5)

        self.confirm_entry = ctk.CTkEntry(
            card, placeholder_text="Konfirmasi Password", show="*", width=340, height=38
        )
        self.confirm_entry.pack(padx=32, pady=5)

        self.error_label = ctk.CTkLabel(
            card,
            text="",
            font=("DM Sans", 11),
            text_color=COLORS["danger"],
            wraplength=330,
        )
        self.error_label.pack(padx=32, pady=(4, 4))

        ctk.CTkButton(
            card,
            text="Daftar Sekarang",
            width=340,
            height=40,
            corner_radius=10,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=("DM Sans", 13, "bold"),
            command=self._handle_register,
        ).pack(padx=32, pady=6)

        ctk.CTkButton(
            card,
            text="Sudah punya akun? Kembali ke Login",
            fg_color="transparent",
            text_color=COLORS["primary"],
            hover_color=COLORS["secondary"],
            font=("DM Sans", 12),
            command=self._on_go_login,
        ).pack(padx=32, pady=(2, 22))

    def _handle_register(self) -> None:
        self.error_label.configure(text="")
        if self.pw_entry.get() != self.confirm_entry.get():
            self.error_label.configure(text="Konfirmasi password tidak cocok.")
            return
        try:
            customer = self._auth.register_customer(
                full_name=self.name_entry.get(),
                email=self.email_entry.get(),
                phone=self.phone_entry.get(),
                password=self.pw_entry.get(),
            )
            self._on_register_success(customer)
        except Exception as exc:
            self.error_label.configure(text=str(exc))
