from datetime import datetime
from typing import List
from models import Cart, Order, OrderItem
from .base_service import BaseService


class OrderService(BaseService):
    """Menangani checkout simulasi, pengurangan stok atomik, dan manajemen pesanan."""

    VALID_STATUSES = [
        "Menunggu Konfirmasi",
        "Sedang Diproses",
        "Dalam Pengiriman",
        "Selesai",
        "Dibatalkan",
    ]

    def checkout_simulation(
        self,
        cart: Cart,
        customer_name: str,
        shipping_address: str,
        payment_method: str,
    ) -> Order:
        if not cart.items:
            raise ValueError("Keranjang belanja masih kosong.")
        if len(shipping_address.strip()) < 5:
            raise ValueError("Alamat pengiriman minimal 5 karakter.")

        now = datetime.now().isoformat(timespec="seconds")
        order_number = f"MCP-PY-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        subtotal = cart.get_original_subtotal()
        discount_total = cart.get_discount_total()
        shipping_fee = cart.get_shipping_fee()
        total_amount = cart.get_grand_total()

        with self._db.get_connection() as conn:
            # Verify stock inside transaction
            for item in cart.items:
                row = conn.execute(
                    "SELECT stock, name FROM products WHERE id = ?",
                    (item.product.id,),
                ).fetchone()
                if not row or row["stock"] < item.quantity:
                    raise ValueError(f"Stok '{item.product.name}' tidak mencukupi.")

            cur = conn.execute(
                """
                INSERT INTO orders
                (order_number, user_id, shipping_address, payment_method, subtotal, discount_total, shipping_fee, total_amount, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Menunggu Konfirmasi', ?)
                """,
                (
                    order_number,
                    cart.user_id,
                    shipping_address.strip(),
                    payment_method,
                    subtotal,
                    discount_total,
                    shipping_fee,
                    total_amount,
                    now,
                ),
            )
            order_id = int(cur.lastrowid)

            order_items: List[OrderItem] = []
            for item in cart.items:
                line_sub = item.get_subtotal()
                conn.execute(
                    """
                    INSERT INTO order_items (order_id, product_id, product_name, unit_price, quantity, subtotal)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        order_id,
                        item.product.id,
                        item.product.name,
                        item.product.get_final_price(),
                        item.quantity,
                        line_sub,
                    ),
                )
                order_items.append(
                    OrderItem(
                        product_id=item.product.id,
                        product_name=item.product.name,
                        unit_price=item.product.get_final_price(),
                        quantity=item.quantity,
                        subtotal=line_sub,
                    )
                )

                # Deduct stock and record stock movement
                prev_row = conn.execute(
                    "SELECT stock FROM products WHERE id = ?", (item.product.id,)
                ).fetchone()
                prev_stock = int(prev_row["stock"])
                new_stock = prev_stock - item.quantity
                conn.execute(
                    "UPDATE products SET stock = ? WHERE id = ?",
                    (new_stock, item.product.id),
                )
                conn.execute(
                    """
                    INSERT INTO stock_movements
                    (product_id, movement_type, quantity, previous_stock, new_stock, reason, actor_name, created_at)
                    VALUES (?, 'OUT', ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item.product.id,
                        item.quantity,
                        prev_stock,
                        new_stock,
                        f"Checkout Simulasi {order_number}",
                        customer_name,
                        now,
                    ),
                )

            conn.execute("DELETE FROM cart_items WHERE user_id = ?", (cart.user_id,))

        return Order(
            order_id=order_id,
            order_number=order_number,
            user_id=cart.user_id,
            customer_name=customer_name,
            shipping_address=shipping_address.strip(),
            payment_method=payment_method,
            subtotal=subtotal,
            discount_total=discount_total,
            shipping_fee=shipping_fee,
            total_amount=total_amount,
            status="Menunggu Konfirmasi",
            created_at=now,
            items=order_items,
        )

    def list_orders(self, user_id: int | None = None) -> List[Order]:
        query = """
            SELECT o.*, u.full_name AS customer_name
            FROM orders o
            JOIN users u ON o.user_id = u.id
        """
        params: tuple = ()
        if user_id is not None:
            query += " WHERE o.user_id = ?"
            params = (user_id,)
        query += " ORDER BY o.id DESC"

        with self._db.get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            orders: List[Order] = []
            for r in rows:
                item_rows = conn.execute(
                    "SELECT * FROM order_items WHERE order_id = ?", (r["id"],)
                ).fetchall()
                items = [
                    OrderItem(
                        product_id=ir["product_id"],
                        product_name=ir["product_name"],
                        unit_price=ir["unit_price"],
                        quantity=ir["quantity"],
                        subtotal=ir["subtotal"],
                    )
                    for ir in item_rows
                ]
                orders.append(
                    Order(
                        order_id=r["id"],
                        order_number=r["order_number"],
                        user_id=r["user_id"],
                        customer_name=r["customer_name"],
                        shipping_address=r["shipping_address"],
                        payment_method=r["payment_method"],
                        subtotal=r["subtotal"],
                        discount_total=r["discount_total"],
                        shipping_fee=r["shipping_fee"],
                        total_amount=r["total_amount"],
                        status=r["status"],
                        created_at=r["created_at"],
                        items=items,
                    )
                )
        return orders

    def update_status(self, order_id: int, new_status: str) -> None:
        if new_status not in self.VALID_STATUSES:
            raise ValueError("Status pesanan tidak valid.")
        with self._db.get_connection() as conn:
            conn.execute(
                "UPDATE orders SET status = ? WHERE id = ?",
                (new_status, order_id),
            )
