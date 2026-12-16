from __future__ import annotations

from typing import Dict, List, Optional
from models.user import BaseEntity
from models.product import Product


class CartItem(BaseEntity):
    """Entitas item barang yang tersimpan di keranjang belanja pelanggan."""

    def __init__(
        self,
        item_id: Optional[int],
        user_id: int,
        product: Product,
        quantity: int = 1,
    ) -> None:
        super().__init__(item_id)
        self._user_id: int = int(user_id)
        self._product: Product = product
        self._quantity: int = 1
        self.quantity = quantity

    @property
    def user_id(self) -> int:
        return self._user_id

    @property
    def product(self) -> Product:
        return self._product

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        qty = int(value)
        if qty <= 0:
            raise ValueError("Jumlah barang minimal 1.")
        if qty > self._product.stock:
            raise ValueError(
                f"Stok '{self._product.name}' tersisa {self._product.stock} unit."
            )
        self._quantity = qty

    @property
    def unit_original_price(self) -> int:
        return self._product.price

    @property
    def unit_final_price(self) -> int:
        return self._product.discounted_price

    @property
    def subtotal(self) -> int:
        return self.unit_final_price * self._quantity

    @property
    def original_subtotal(self) -> int:
        return self.unit_original_price * self._quantity

    @property
    def discount_savings(self) -> int:
        return self.original_subtotal - self.subtotal

    def to_dict(self) -> Dict[str, object]:
        return {
            "id": self._id,
            "user_id": self._user_id,
            "product_id": self._product.id,
            "product_name": self._product.name,
            "quantity": self._quantity,
            "unit_price": self.unit_final_price,
            "subtotal": self.subtotal,
        }


class Cart:
    """Agregat keranjang belanja milik seorang pelanggan."""

    def __init__(self, user_id: int, items: Optional[List[CartItem]] = None) -> None:
        self._user_id: int = int(user_id)
        self._items: List[CartItem] = items or []

    @property
    def user_id(self) -> int:
        return self._user_id

    @property
    def items(self) -> List[CartItem]:
        return list(self._items)

    @property
    def total_items(self) -> int:
        return sum(item.quantity for item in self._items)

    @property
    def original_subtotal(self) -> int:
        return sum(item.original_subtotal for item in self._items)

    @property
    def total_discount(self) -> int:
        return sum(item.discount_savings for item in self._items)

    @property
    def subtotal(self) -> int:
        return sum(item.subtotal for item in self._items)

    @property
    def is_empty(self) -> bool:
        return len(self._items) == 0

    def find_item(self, product_id: int) -> Optional[CartItem]:
        for item in self._items:
            if item.product.id == product_id:
                return item
        return None
