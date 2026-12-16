from __future__ import annotations

from datetime import datetime
import random
from typing import Dict, List, Optional

from database.database_manager import DatabaseManager
from models.order import (
    CourierShipping,
    Order,
    OrderItem,
    ShippingMethod,
    StorePickup,
)
from services.cart_service import CartService


class OrderService:
    """Layanan pemrosesan checkout, transaksi atomik SQLite, riwayat pesanan, dan laporan penjualan."""

    PAYMENT_METHODS = [
        "Transfer Bank (Virtual Account)",
        "QRIS Simulasi",
        "Kartu Debit / Kredit Simulasi",
        "Bayar di Kasir Toko (COD / Pickup)",
    ]

    def __init__(self, db_manager: DatabaseManager, cart_service: CartService) -> None:
        self._db = db_manager
        self._cart_service = cart_service

    @staticmethod
    def resolve_shipping_strategy(method_code: str) -> ShippingMethod:
        if method_code == "pickup":
            return StorePickup()
        return CourierShipping()

    def checkout(
        self,
        user_id: int,
        customer_name: str,
        shipping_address: str,
        shipping_method_code: str,
        payment_method: str,
    ) -> Order:
        cleaned_name = customer_name.strip()
        cleaned_addr = shipping_address.strip()
        if len(cleaned_name) < 2:
            raise ValueError("Nama penerima wajib diisi.")

        strategy = self.resolve_shipping_strategy(shipping_method_code)
        if strategy.code == "delivery" and len(cleaned_addr) < 8:
            raise ValueError("Alamat pengiriman lengkap wajib diisi untuk pengiriman kurir.")

        if strategy.code == "pickup" and not cleaned_addr:
            cleaned_addr = "Ambil langsung di Toko Pusat Bookstore"

        cart = self._cart_service.get_cart(user_id)
        if cart.is_empty:
            raise ValueError("Keranjang belanja masih kosong.")

        subtotal = cart.subtotal
        discount_total = cart.total_discount
        shipping_cost = strategy.calculate_cost(subtotal)
        grand_total = subtotal + shipping_cost
        initial_status = strategy.initial_order_status()
        order_code = f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}-{random.randint(100, 999)}"

        with self._db.get_connection() as conn:
            # Verifikasi stok terbaru secara atomik dalam transaksi database
            for item in cart.items:
                row = conn.execute(
                    "SELECT id, name, stock, is_active FROM products WHERE id = ?",
                    (item.product.id,),
                ).fetchone()
                if not row or not row["is_active"]:
                    raise ValueError(f"Produk '{item.product.name}' sudah tidak tersedia.")
                if int(row["stock"]) < item.quantity:
                    raise ValueError(
                        f"Stok '{row['name']}' tidak mencukupi (tersisa {row['stock']} unit)."
                    )

            cursor = conn.execute(
                """
                INSERT INTO orders (
                    order_code, user_id, customer_name, shipping_address,
                    shipping_method, payment_method, subtotal, discount_total,
                    shipping_cost, grand_total, status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order_code,
                    user_id,
                    cleaned_name,
                    cleaned_addr,
                    strategy.label,
                    payment_method,
                    subtotal,
                    discount_total,
                    shipping_cost,
                    grand_total,
                    initial_status,
                ),
            )
            order_id = cursor.lastrowid

            for item in cart.items:
                conn.execute(
                    """
                    INSERT INTO order_items (
                        order_id, product_id, product_name, unit_price,
                        discount_percent, quantity, subtotal
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        order_id,
                        item.product.id,
                        item.product.name,
                        item.unit_final_price,
                        item.product.discount_percent,
                        item.quantity,
                        item.subtotal,
                    ),
                )
                conn.execute(
                    """
                    UPDATE products
                    SET stock = stock - ?, sold_count = sold_count + ?
                    WHERE id = ?
                    """,
                    (item.quantity, item.quantity, item.product.id),
                )

            conn.execute("DELETE FROM cart_items WHERE user_id = ?", (user_id,))

        created_order = self.get_order_by_id(order_id)
        if not created_order:
            raise RuntimeError("Gagal memuat pesanan setelah checkout.")
        return created_order

    def _hydrate_orders(self, order_rows, conn) -> List[Order]:
        orders: List[Order] = []
        for row in order_rows:
            item_rows = conn.execute(
                "SELECT * FROM order_items WHERE order_id = ? ORDER BY id ASC",
                (row["id"],),
            ).fetchall()
            items = [
                OrderItem(
                    item_id=ir["id"],
                    order_id=ir["order_id"],
                    product_id=ir["product_id"],
                    product_name=ir["product_name"],
                    unit_price=ir["unit_price"],
                    discount_percent=ir["discount_percent"],
                    quantity=ir["quantity"],
                    subtotal=ir["subtotal"],
                )
                for ir in item_rows
            ]
            orders.append(
                Order(
                    order_id=row["id"],
                    order_code=row["order_code"],
                    user_id=row["user_id"],
                    customer_name=row["customer_name"],
                    shipping_address=row["shipping_address"],
                    shipping_method=row["shipping_method"],
                    payment_method=row["payment_method"],
                    subtotal=row["subtotal"],
                    discount_total=row["discount_total"],
                    shipping_cost=row["shipping_cost"],
                    grand_total=row["grand_total"],
                    status=row["status"],
                    created_at=row["created_at"],
                    items=items,
                )
            )
        return orders

    def get_order_by_id(self, order_id: int) -> Optional[Order]:
        with self._db.get_connection() as conn:
            row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
            if not row:
                return None
            return self._hydrate_orders([row], conn)[0]

    def get_orders_for_user(self, user_id: int) -> List[Order]:
        with self._db.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC",
                (user_id,),
            ).fetchall()
            return self._hydrate_orders(rows, conn)

    def get_all_orders(self, status_filter: str = "") -> List[Order]:
        with self._db.get_connection() as conn:
            if status_filter and status_filter != "Semua":
                rows = conn.execute(
                    "SELECT * FROM orders WHERE status = ? ORDER BY id DESC",
                    (status_filter,),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
            return self._hydrate_orders(rows, conn)

    def update_order_status(self, order_id: int, new_status: str) -> Order:
        if new_status not in Order.VALID_STATUSES:
            raise ValueError(f"Status pesanan tidak valid: {new_status}")
        with self._db.get_connection() as conn:
            conn.execute(
                "UPDATE orders SET status = ? WHERE id = ?",
                (new_status, order_id),
            )
        updated = self.get_order_by_id(order_id)
        if not updated:
            raise ValueError("Pesanan tidak ditemukan.")
        return updated

    def get_sales_summary(self) -> Dict[str, object]:
        with self._db.get_connection() as conn:
            total_products = int(
                conn.execute("SELECT COUNT(*) FROM products WHERE is_active = 1").fetchone()[0]
            )
            total_categories = int(
                conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
            )
            total_customers = int(
                conn.execute("SELECT COUNT(*) FROM users WHERE role = 'customer'").fetchone()[0]
            )
            total_orders = int(conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0])
            total_revenue = int(
                conn.execute(
                    "SELECT COALESCE(SUM(grand_total), 0) FROM orders WHERE status != 'Dibatalkan'"
                ).fetchone()[0]
            )
            low_stock_count = int(
                conn.execute(
                    "SELECT COUNT(*) FROM products WHERE is_active = 1 AND stock <= 5"
                ).fetchone()[0]
            )

            top_products = conn.execute(
                """
                SELECT p.name, c.name AS category_name, p.sold_count, p.stock, p.price
                FROM products p
                JOIN categories c ON p.category_id = c.id
                WHERE p.is_active = 1
                ORDER BY p.sold_count DESC
                LIMIT 5
                """
            ).fetchall()

            status_breakdown = conn.execute(
                """
                SELECT status, COUNT(*) AS count, COALESCE(SUM(grand_total), 0) AS revenue
                FROM orders
                GROUP BY status
                ORDER BY count DESC
                """
            ).fetchall()

        return {
            "total_products": total_products,
            "total_categories": total_categories,
            "total_customers": total_customers,
            "total_orders": total_orders,
            "total_revenue": total_revenue,
            "low_stock_count": low_stock_count,
            "top_products": [dict(r) for r in top_products],
            "status_breakdown": [dict(r) for r in status_breakdown],
        }
