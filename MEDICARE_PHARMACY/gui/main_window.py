import customtkinter as ctk
from database import DatabaseManager
from models import Admin, Customer, User
from services import (
    AuthService,
    CartService,
    ImageManager,
    OrderService,
    ProductService,
    ReportService,
    StockService,
)
from .admin_dashboard import AdminDashboard
from .customer_dashboard import CustomerDashboard
from .login_frame import LoginFrame, RegisterFrame


class MainWindow(ctk.CTk):
    """Jendela utama aplikasi desktop MEDICARE PHARMACY."""

    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("light")
        self.title("MEDICARE PHARMACY — Desktop OOP Edition")
        self.geometry("1160x740")
        self.minsize(960, 620)

        self.db_manager = DatabaseManager()
        self.auth_service = AuthService(self.db_manager)
        self.product_service = ProductService(self.db_manager)
        self.cart_service = CartService(self.db_manager)
        self.order_service = OrderService(self.db_manager)
        self.stock_service = StockService(self.db_manager)
        self.report_service = ReportService(self.db_manager)
        self.image_manager = ImageManager()

        self._current_frame = None
        self.show_login()

    def _swap_frame(self, new_frame: ctk.CTkFrame) -> None:
        if self._current_frame is not None:
            self._current_frame.destroy()
        self._current_frame = new_frame
        self._current_frame.pack(fill="both", expand=True)

    def show_login(self) -> None:
        frame = LoginFrame(
            self,
            auth_service=self.auth_service,
            on_login_success=self._handle_authenticated,
            on_go_register=self.show_register,
        )
        self._swap_frame(frame)

    def show_register(self) -> None:
        frame = RegisterFrame(
            self,
            auth_service=self.auth_service,
            on_register_success=self._handle_authenticated,
            on_go_login=self.show_login,
        )
        self._swap_frame(frame)

    def _handle_authenticated(self, user: User) -> None:
        if user.can_access_admin() and isinstance(user, Admin):
            frame = AdminDashboard(
                self,
                admin=user,
                auth_service=self.auth_service,
                product_service=self.product_service,
                order_service=self.order_service,
                stock_service=self.stock_service,
                report_service=self.report_service,
                image_manager=self.image_manager,
                on_logout=self.show_login,
            )
            self._swap_frame(frame)
        elif isinstance(user, Customer):
            frame = CustomerDashboard(
                self,
                customer=user,
                product_service=self.product_service,
                cart_service=self.cart_service,
                order_service=self.order_service,
                image_manager=self.image_manager,
                on_logout=self.show_login,
            )
            self._swap_frame(frame)
