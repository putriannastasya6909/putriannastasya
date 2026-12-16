from .main_window import MainWindow
from .login_frame import LoginFrame, RegisterFrame
from .customer_dashboard import (
    CustomerDashboard,
    ProductFrame,
    ProductDetailFrame,
    CartFrame,
    CheckoutFrame,
    OrderFrame,
)
from .admin_dashboard import AdminDashboard, StockFrame

__all__ = [
    "MainWindow",
    "LoginFrame",
    "RegisterFrame",
    "CustomerDashboard",
    "ProductFrame",
    "ProductDetailFrame",
    "CartFrame",
    "CheckoutFrame",
    "OrderFrame",
    "AdminDashboard",
    "StockFrame",
]
