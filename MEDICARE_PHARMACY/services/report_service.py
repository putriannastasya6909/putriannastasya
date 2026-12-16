import csv
from typing import Dict
from .base_service import BaseService


class ReportService(BaseService):
    """Menyusun statistik dashboard admin dan ekspor laporan CSV."""

    def get_dashboard_summary(self) -> Dict[str, float]:
        with self._db.get_connection() as conn:
            total_products = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
            total_customers = conn.execute(
                "SELECT COUNT(*) FROM users WHERE role = 'customer'"
            ).fetchone()[0]
            total_orders = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
            pending_orders = conn.execute(
                "SELECT COUNT(*) FROM orders WHERE status = 'Menunggu Konfirmasi'"
            ).fetchone()[0]
            low_stock = conn.execute(
                "SELECT COUNT(*) FROM products WHERE stock <= min_stock"
            ).fetchone()[0]
            total_sales = conn.execute(
                "SELECT COALESCE(SUM(total_amount), 0) FROM orders WHERE status != 'Dibatalkan'"
            ).fetchone()[0]

        return {
            "total_products": int(total_products),
            "total_customers": int(total_customers),
            "total_orders": int(total_orders),
            "pending_orders": int(pending_orders),
            "low_stock": int(low_stock),
            "total_sales": float(total_sales),
        }

    def export_orders_csv(self, output_path: str) -> int:
        with self._db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT o.order_number, o.created_at, u.full_name, o.total_amount, o.status
                FROM orders o
                JOIN users u ON o.user_id = u.id
                ORDER BY o.id DESC
                """
            ).fetchall()

        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(
                ["Nomor Pesanan", "Tanggal", "Customer", "Total Simulasi", "Status"]
            )
            for r in rows:
                writer.writerow(
                    [
                        r["order_number"],
                        r["created_at"],
                        r["full_name"],
                        r["total_amount"],
                        r["status"],
                    ]
                )
        return len(rows)
