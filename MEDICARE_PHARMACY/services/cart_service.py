from models import Cart, CartItem, Product
from .base_service import BaseService


class CartService(BaseService):
    """Menangani keranjang belanja persisten pada SQLite untuk tiap customer."""

    def load_cart(self, user_id: int) -> Cart:
        cart = Cart(user_id=user_id)
        with self._db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT ci.quantity, p.*, c.name AS category_name
                FROM cart_items ci
                JOIN products p ON ci.product_id = p.id
                JOIN categories c ON p.category_id = c.id
                WHERE ci.user_id = ?
                """,
                (user_id,),
            ).fetchall()

        items = []
        for r in rows:
            prod = Product(
                product_id=r["id"],
                name=r["name"],
                category_id=r["category_id"],
                category_name=r["category_name"],
                description=r["description"],
                price=r["price"],
                discount_percent=r["discount_percent"],
                stock=r["stock"],
                min_stock=r["min_stock"],
                expiry_date=r["expiry_date"],
                image_path=r["image_path"],
                requires_staff_review=bool(r["requires_staff_review"]),
                status=r["status"],
            )
            qty = min(int(r["quantity"]), max(1, prod.stock))
            items.append(CartItem(product=prod, quantity=qty))

        cart.set_items(items)
        return cart

    def add_item(self, user_id: int, product_id: int, quantity: int = 1) -> None:
        if quantity <= 0:
            raise ValueError("Jumlah minimal 1.")
        with self._db.get_connection() as conn:
            prod = conn.execute(
                "SELECT stock FROM products WHERE id = ?", (product_id,)
            ).fetchone()
            if not prod or prod["stock"] <= 0:
                raise ValueError("Stok produk sedang habis.")

            existing = conn.execute(
                "SELECT id, quantity FROM cart_items WHERE user_id = ? AND product_id = ?",
                (user_id, product_id),
            ).fetchone()
            new_qty = (existing["quantity"] if existing else 0) + quantity
            if new_qty > prod["stock"]:
                raise ValueError(f"Stok maksimal tersedia hanya {prod['stock']} unit.")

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

    def update_quantity(self, user_id: int, product_id: int, new_quantity: int) -> None:
        with self._db.get_connection() as conn:
            if new_quantity <= 0:
                conn.execute(
                    "DELETE FROM cart_items WHERE user_id = ? AND product_id = ?",
                    (user_id, product_id),
                )
                return
            prod = conn.execute(
                "SELECT stock FROM products WHERE id = ?", (product_id,)
            ).fetchone()
            if not prod or new_quantity > prod["stock"]:
                raise ValueError("Jumlah melebihi stok tersedia.")
            conn.execute(
                "UPDATE cart_items SET quantity = ? WHERE user_id = ? AND product_id = ?",
                (new_quantity, user_id, product_id),
            )

    def clear_cart(self, user_id: int) -> None:
        with self._db.get_connection() as conn:
            conn.execute("DELETE FROM cart_items WHERE user_id = ?", (user_id,))
