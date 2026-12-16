from typing import List


class OrderItem:
    """Item rincian pada suatu pesanan simulasi."""

    def __init__(
        self,
        product_id: int,
        product_name: str,
        unit_price: float,
        quantity: int,
        subtotal: float,
    ) -> None:
        self.product_id = product_id
        self.product_name = product_name
        self.unit_price = unit_price
        self.quantity = quantity
        self.subtotal = subtotal


class Order:
    """Entitas transaksi pesanan simulasi."""

    def __init__(
        self,
        order_id: int,
        order_number: str,
        user_id: int,
        customer_name: str,
        shipping_address: str,
        payment_method: str,
        subtotal: float,
        discount_total: float,
        shipping_fee: float,
        total_amount: float,
        status: str,
        created_at: str,
        items: List[OrderItem] | None = None,
    ) -> None:
        self.id = order_id
        self.order_number = order_number
        self.user_id = user_id
        self.customer_name = customer_name
        self.shipping_address = shipping_address
        self.payment_method = payment_method
        self.subtotal = subtotal
        self.discount_total = discount_total
        self.shipping_fee = shipping_fee
        self.total_amount = total_amount
        self.status = status
        self.created_at = created_at
        self.items: List[OrderItem] = items or []


class StockMovement:
    """Entitas log pergerakan stok masuk dan keluar."""

    def __init__(
        self,
        movement_id: int,
        product_id: int,
        product_name: str,
        movement_type: str,
        quantity: int,
        previous_stock: int,
        new_stock: int,
        reason: str,
        actor_name: str,
        created_at: str,
    ) -> None:
        self.id = movement_id
        self.product_id = product_id
        self.product_name = product_name
        self.movement_type = movement_type
        self.quantity = quantity
        self.previous_stock = previous_stock
        self.new_stock = new_stock
        self.reason = reason
        self.actor_name = actor_name
        self.created_at = created_at
