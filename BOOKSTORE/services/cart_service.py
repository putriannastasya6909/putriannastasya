from __future__ import annotations

from typing import List
from database.database_manager import DatabaseManager
from models.cart import Cart, CartItem
from services.product_service import ProductService


class CartService:
    """Layanan pengelolaan keranjang belanja pelanggan yang tersimpan permanen di SQLite."""

    def __init__(self, db_manager: DatabaseManager, product_service: ProductService) -> None:
        self._db = db_manager
        self._product_service = product_service

    def get_cart(self, user_id: int) -> Cart:
        with self._db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT ci.id AS cart_item_id, ci.user_id, ci.product_id, ci.quantity
                FROM cart_items ci
                JOIN products p ON ci.product_id = p.id
                WHERE ci.user_id = ? AND p.is_active = 1
                ORDER BY ci.added_at DESC, ci.id DESC
                """,
                (user_id,),
            ).fetchall()

        items: List[CartItem] = []
        for row in rows:
            product = self._product_service.get_product_by_id(row["product_id"])
            if not product or product.stock <= 0:
                continue
            valid_qty = min(int(row["quantity"]), product.stock)
            if valid_qty != row["quantity"]:
                with self._db.get_connection() as conn:
                    conn.execute(
                        "UPDATE cart_items SET quantity = ? WHERE id = ?",
                        (valid_qty, row["cart_item_id"]),
                    )
            items.append(
                CartItem(
                    item_id=row["cart_item_id"],
                    user_id=user_id,
                    product=product,
                    quantity=valid_qty,
                )
            )
        return Cart(user_id=user_id, items=items)

    def add_to_cart(self, user_id: int, product_id: int, quantity: int = 1) -> Cart:
        qty = int(quantity)
        if qty <= 0:
            raise ValueError("Jumlah pembelian minimal 1.")

        product = self._product_service.get_product_by_id(product_id)
        if not product or not product.is_active:
            raise ValueError("Produk tidak tersedia.")
        if product.stock <= 0:
            raise ValueError(f"Stok '{product.name}' sedang habis.")

        with self._db.get_connection() as conn:
            existing = conn.execute(
                "SELECT id, quantity FROM cart_items WHERE user_id = ? AND product_id = ?",
                (user_id, product_id),
            ).fetchone()

            new_qty = qty + (int(existing["quantity"]) if existing else 0)
            if new_qty > product.stock:
                raise ValueError(
                    f"Tidak dapat menambah melebihi stok tersedia ({product.stock} unit)."
                )

            if existing:
                conn.execute(
                    "UPDATE cart_items SET quantity = ? WHERE id = ?",
                    (new_qty, existing["id"]),
                )
            else:
                conn.execute(
                    "INSERT INTO cart_items (user_id, product_id, quantity) VALUES (?, ?, ?)",
                    (user_id, product_id, new_qty),
                )

        return self.get_cart(user_id)

    def update_quantity(self, user_id: int, product_id: int, new_quantity: int) -> Cart:
        qty = int(new_quantity)
        if qty <= 0:
            return self.remove_item(user_id, product_id)

        product = self._product_service.get_product_by_id(product_id)
        if not product or not product.is_active:
            raise ValueError("Produk tidak ditemukan.")
        if qty > product.stock:
            raise ValueError(f"Jumlah melebihi stok tersedia ({product.stock} unit).")

        with self._db.get_connection() as conn:
            conn.execute(
                "UPDATE cart_items SET quantity = ? WHERE user_id = ? AND product_id = ?",
                (qty, user_id, product_id),
            )
        return self.get_cart(user_id)

    def remove_item(self, user_id: int, product_id: int) -> Cart:
        with self._db.get_connection() as conn:
            conn.execute(
                "DELETE FROM cart_items WHERE user_id = ? AND product_id = ?",
                (user_id, product_id),
            )
        return self.get_cart(user_id)

    def clear_cart(self, user_id: int) -> None:
        with self._db.get_connection() as conn:
            conn.execute("DELETE FROM cart_items WHERE user_id = ?", (user_id,))
