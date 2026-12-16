from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from models.user import BaseEntity


class ShippingMethod(ABC):
    """Strategi pengiriman polimorfik untuk perhitungan biaya dan status awal pesanan."""

    @property
    @abstractmethod
    def code(self) -> str:
        raise NotImplementedError

    @property
    @abstractmethod
    def label(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def calculate_cost(self, subtotal: int) -> int:
        raise NotImplementedError

    @abstractmethod
    def initial_order_status(self) -> str:
        raise NotImplementedError


class CourierShipping(ShippingMethod):
    """Pengiriman kurir reguler dengan gratis ongkir di atas Rp150.000."""

    FREE_THRESHOLD = 150000
    FLAT_FEE = 15000

    @property
    def code(self) -> str:
        return "delivery"

    @property
    def label(self) -> str:
        return "Pengiriman Kurir Reguler"

    def calculate_cost(self, subtotal: int) -> int:
        if subtotal <= 0:
            return 0
        return 0 if subtotal >= self.FREE_THRESHOLD else self.FLAT_FEE

    def initial_order_status(self) -> str:
        return "Diproses"


class StorePickup(ShippingMethod):
    """Pengambilan langsung di cabang toko tanpa biaya pengiriman."""

    @property
    def code(self) -> str:
        return "pickup"

    @property
    def label(self) -> str:
        return "Ambil di Toko (Store Pickup)"

    def calculate_cost(self, subtotal: int) -> int:
        return 0

    def initial_order_status(self) -> str:
        return "Siap Diambil"


class OrderItem(BaseEntity):
    """Detail item produk dalam pesanan (menyimpan snapshot nama & harga saat transaksi)."""

    def __init__(
        self,
        item_id: Optional[int],
        order_id: Optional[int],
        product_id: Optional[int],
        product_name: str,
        unit_price: int,
        discount_percent: int,
        quantity: int,
        subtotal: int,
    ) -> None:
        super().__init__(item_id)
        self._order_id: Optional[int] = order_id
        self._product_id: Optional[int] = product_id
        self._product_name: str = product_name
        self._unit_price: int = int(unit_price)
        self._discount_percent: int = int(discount_percent)
        self._quantity: int = int(quantity)
        self._subtotal: int = int(subtotal)

    @property
    def order_id(self) -> Optional[int]:
        return self._order_id

    @property
    def product_id(self) -> Optional[int]:
        return self._product_id

    @property
    def product_name(self) -> str:
        return self._product_name

    @property
    def unit_price(self) -> int:
        return self._unit_price

    @property
    def discount_percent(self) -> int:
        return self._discount_percent

    @property
    def quantity(self) -> int:
        return self._quantity

    @property
    def subtotal(self) -> int:
        return self._subtotal

    def to_dict(self) -> Dict[str, object]:
        return {
            "id": self._id,
            "order_id": self._order_id,
            "product_id": self._product_id,
            "product_name": self._product_name,
            "unit_price": self._unit_price,
            "discount_percent": self._discount_percent,
            "quantity": self._quantity,
            "subtotal": self._subtotal,
        }


class Order(BaseEntity):
    """Entitas pesanan pelanggan lengkap dengan ringkasan pembayaran dan daftar item."""

    VALID_STATUSES = [
        "Menunggu Pembayaran",
        "Diproses",
        "Dikirim",
        "Siap Diambil",
        "Selesai",
        "Dibatalkan",
    ]

    def __init__(
        self,
        order_id: Optional[int],
        order_code: str,
        user_id: int,
        customer_name: str,
        shipping_address: str,
        shipping_method: str,
        payment_method: str,
        subtotal: int,
        discount_total: int,
        shipping_cost: int,
        grand_total: int,
        status: str = "Diproses",
        created_at: Optional[str] = None,
        items: Optional[List[OrderItem]] = None,
    ) -> None:
        super().__init__(order_id)
        self._order_code: str = order_code
        self._user_id: int = int(user_id)
        self._customer_name: str = customer_name
        self._shipping_address: str = shipping_address
        self._shipping_method: str = shipping_method
        self._payment_method: str = payment_method
        self._subtotal: int = int(subtotal)
        self._discount_total: int = int(discount_total)
        self._shipping_cost: int = int(shipping_cost)
        self._grand_total: int = int(grand_total)
        self._status: str = status
        self._created_at: Optional[str] = created_at
        self._items: List[OrderItem] = items or []

    @property
    def order_code(self) -> str:
        return self._order_code

    @property
    def user_id(self) -> int:
        return self._user_id

    @property
    def customer_name(self) -> str:
        return self._customer_name

    @property
    def shipping_address(self) -> str:
        return self._shipping_address

    @property
    def shipping_method(self) -> str:
        return self._shipping_method

    @property
    def payment_method(self) -> str:
        return self._payment_method

    @property
    def subtotal(self) -> int:
        return self._subtotal

    @property
    def discount_total(self) -> int:
        return self._discount_total

    @property
    def shipping_cost(self) -> int:
        return self._shipping_cost

    @property
    def grand_total(self) -> int:
        return self._grand_total

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        if value not in self.VALID_STATUSES:
            raise ValueError(f"Status pesanan tidak valid: {value}")
        self._status = value

    @property
    def created_at(self) -> Optional[str]:
        return self._created_at

    @property
    def items(self) -> List[OrderItem]:
        return list(self._items)

    def to_dict(self) -> Dict[str, object]:
        return {
            "id": self._id,
            "order_code": self._order_code,
            "user_id": self._user_id,
            "customer_name": self._customer_name,
            "shipping_address": self._shipping_address,
            "shipping_method": self._shipping_method,
            "payment_method": self._payment_method,
            "subtotal": self._subtotal,
            "discount_total": self._discount_total,
            "shipping_cost": self._shipping_cost,
            "grand_total": self._grand_total,
            "status": self._status,
            "created_at": self._created_at,
            "items": [item.to_dict() for item in self._items],
        }
