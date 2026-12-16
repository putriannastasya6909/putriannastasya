from typing import List
from .product import Product


class CartItem:
    """Item tunggal pada keranjang belanja customer."""

    def __init__(self, product: Product, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Jumlah item minimal 1.")
        self._product = product
        self._quantity = int(quantity)

    @property
    def product(self) -> Product:
        return self._product

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        if value <= 0:
            raise ValueError("Jumlah item minimal 1.")
        if value > self._product.stock:
            raise ValueError(f"Stok tersedia hanya {self._product.stock} unit.")
        self._quantity = int(value)

    def get_subtotal(self) -> float:
        return self._product.get_final_price() * self._quantity


class Cart:
    """Keranjang belanja customer yang mengelola daftar CartItem."""

    def __init__(self, user_id: int) -> None:
        self._user_id = user_id
        self._items: List[CartItem] = []

    @property
    def user_id(self) -> int:
        return self._user_id

    @property
    def items(self) -> List[CartItem]:
        return list(self._items)

    def set_items(self, items: List[CartItem]) -> None:
        self._items = items

    def get_total_quantity(self) -> int:
        return sum(item.quantity for item in self._items)

    def get_original_subtotal(self) -> float:
        return sum(item.product.price * item.quantity for item in self._items)

    def get_net_subtotal(self) -> float:
        return sum(item.get_subtotal() for item in self._items)

    def get_discount_total(self) -> float:
        return self.get_original_subtotal() - self.get_net_subtotal()

    def get_shipping_fee(self) -> float:
        net = self.get_net_subtotal()
        if net <= 0:
            return 0.0
        return 0.0 if net >= 150000 else 12000.0

    def get_grand_total(self) -> float:
        return self.get_net_subtotal() + self.get_shipping_fee()
