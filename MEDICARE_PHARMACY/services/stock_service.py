from datetime import datetime
from typing import List
from models import StockMovement
from .base_service import BaseService


class StockService(BaseService):
    """Mengelola stok masuk/keluar dengan validasi pencegahan stok negatif."""

    def adjust_stock(
        self,
        product_id: int,
        movement_type: str,
        quantity: int,
        reason: str,
        actor_name: str,
    ) -> int:
        if movement_type not in ("IN", "OUT"):
            raise ValueError("Tipe pergerakan harus IN atau OUT.")
        if quantity <= 0:
            raise ValueError("Jumlah perubahan stok minimal 1.")

        now = datetime.now().isoformat(timespec="seconds")
        with self._db.get_connection() as conn:
            row = conn.execute(
                "SELECT stock FROM products WHERE id = ?", (product_id,)
            ).fetchone()
            if not row:
                raise ValueError("Produk tidak ditemukan.")

            prev_stock = int(row["stock"])
            if movement_type == "IN":
                new_stock = prev_stock + quantity
            else:
                if prev_stock - quantity < 0:
                    raise ValueError(
                        f"Stok tidak boleh negatif (tersedia: {prev_stock})."
                    )
                new_stock = prev_stock - quantity

            conn.execute(
                "UPDATE products SET stock = ? WHERE id = ?",
                (new_stock, product_id),
            )
            conn.execute(
                """
                INSERT INTO stock_movements
                (product_id, movement_type, quantity, previous_stock, new_stock, reason, actor_name, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    product_id,
                    movement_type,
                    quantity,
                    prev_stock,
                    new_stock,
                    reason.strip() or "Penyesuaian stok",
                    actor_name,
                    now,
                ),
            )
        return new_stock

    def list_movements(self, limit: int = 50) -> List[StockMovement]:
        with self._db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT sm.*, p.name AS product_name
                FROM stock_movements sm
                JOIN products p ON sm.product_id = p.id
                ORDER BY sm.id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            StockMovement(
                movement_id=r["id"],
                product_id=r["product_id"],
                product_name=r["product_name"],
                movement_type=r["movement_type"],
                quantity=r["quantity"],
                previous_stock=r["previous_stock"],
                new_stock=r["new_stock"],
                reason=r["reason"],
                actor_name=r["actor_name"],
                created_at=r["created_at"],
            )
            for r in rows
        ]
