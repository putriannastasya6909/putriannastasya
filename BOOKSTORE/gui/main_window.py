from __future__ import annotations

from typing import Optional
import customtkinter as ctk

from database.database_manager import DatabaseManager
from models.user import Admin, User
from services.auth_service import AuthService
from services.cart_service import CartService
from services.image_manager import ImageManager
from services.order_service import OrderService
from services.product_service import ProductService

from gui.admin_dashboard import AdminDashboard
from gui.customer_dashboard import CustomerDashboard
from gui.login import LoginFrame
from gui.register import RegisterFrame
from gui.theme import BG_PAGE


class MainWindow(ctk.CTk):
    """Jendela utama aplikasi BOOKSTORE MANAGEMENT SYSTEM yang mengoordinasikan seluruh frame & layanan."""

    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.title("BOOKSTORE MANAGEMENT SYSTEM")
        self.geometry("1366x768")
        self.minsize(1100, 680)
        self.configure(fg_color=BG_PAGE)

        # Inisialisasi lapisan database dan layanan OOP
        self.db_manager = DatabaseManager()
        self.image_manager = ImageManager()
        self.auth_service = AuthService(self.db_manager)
        self.product_service = ProductService(self.db_manager)
        self.cart_service = CartService(self.db_manager, self.product_service)
        self.order_service = OrderService(self.db_manager, self.cart_service)

        self._active_frame: Optional[ctk.CTkFrame] = None
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.show_storefront()

    def _switch_frame(self, new_frame: ctk.CTkFrame) -> None:
        if self._active_frame is not None:
            self._active_frame.destroy()
        self._active_frame = new_frame
        self._active_frame.grid(row=0, column=0, sticky="nsew")

    def show_storefront(self) -> None:
        self._switch_frame(CustomerDashboard(self, self))

    def show_login(self) -> None:
        self._switch_frame(LoginFrame(self, self))

    def show_register(self) -> None:
        self._switch_frame(RegisterFrame(self, self))

    def show_admin_dashboard(self) -> None:
        self._switch_frame(AdminDashboard(self, self))

    def on_login_success(self, user: User) -> None:
        if isinstance(user, Admin) or user.can_manage_store():
            self.show_admin_dashboard()
        else:
            self.show_storefront()

    def logout(self) -> None:
        self.auth_service.logout()
        self.show_storefront()
