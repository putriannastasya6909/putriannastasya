from __future__ import annotations

import hashlib
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any


class DatabaseManager:
    """Lapisan penyimpanan SQLite untuk aplikasi kasir."""

    def __init__(self, base_dir: str | Path):
        self.base_dir = Path(base_dir)
        self.data_dir = self.base_dir / "data"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.data_dir / "kasir.db"
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    @contextmanager
    def session(self):
        """Buka koneksi SQLite, commit/rollback, lalu selalu tutup koneksi."""
        conn = self.connect()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self) -> None:
        with self.session() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL DEFAULT ''
                );
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'Kasir',
                    active INTEGER NOT NULL DEFAULT 1
                );
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sku TEXT NOT NULL UNIQUE,
                    barcode TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL DEFAULT 'Umum',
                    unit TEXT NOT NULL DEFAULT 'pcs',
                    price INTEGER NOT NULL CHECK(price >= 0),
                    stock INTEGER NOT NULL CHECK(stock >= 0),
                    active INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS sales (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    invoice_no TEXT NOT NULL UNIQUE,
                    sale_date TEXT NOT NULL,
                    cashier_id INTEGER,
                    cashier_name TEXT NOT NULL,
                    subtotal INTEGER NOT NULL,
                    discount INTEGER NOT NULL,
                    total INTEGER NOT NULL,
                    paid INTEGER NOT NULL,
                    change_amount INTEGER NOT NULL,
                    item_count INTEGER NOT NULL,
                    FOREIGN KEY(cashier_id) REFERENCES users(id) ON DELETE SET NULL
                );
                CREATE TABLE IF NOT EXISTS sale_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sale_id INTEGER NOT NULL,
                    product_id INTEGER,
                    sku TEXT NOT NULL,
                    product_name TEXT NOT NULL,
                    qty INTEGER NOT NULL,
                    unit_price INTEGER NOT NULL,
                    line_total INTEGER NOT NULL,
                    FOREIGN KEY(sale_id) REFERENCES sales(id) ON DELETE CASCADE,
                    FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE SET NULL
                );
                CREATE INDEX IF NOT EXISTS idx_sales_date ON sales(sale_date);
                CREATE INDEX IF NOT EXISTS idx_products_barcode ON products(barcode);
                """
            )
            self._seed_admin(conn)
            self._seed_products(conn)

    @staticmethod
    def _hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
        salt = salt or secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 180_000).hex()
        return digest, salt

    def _seed_admin(self, conn: sqlite3.Connection) -> None:
        exists = conn.execute("SELECT 1 FROM users LIMIT 1").fetchone()
        if not exists:
            digest, salt = self._hash_password("admin123")
            conn.execute(
                "INSERT INTO users(username,password_hash,salt,role) VALUES(?,?,?,?)",
                ("admin", digest, salt, "Administrator"),
            )

    def _seed_products(self, conn: sqlite3.Connection) -> None:
        exists = conn.execute("SELECT 1 FROM products LIMIT 1").fetchone()
        if exists:
            return
        examples = [
            ("BRG001", "BRG001", "Air Mineral 600 ml", "Minuman", "botol", 4000, 48),
            ("BRG002", "BRG002", "Mi Instan Goreng", "Makanan", "pcs", 3500, 60),
            ("BRG003", "BRG003", "Beras Premium 1 kg", "Sembako", "pack", 16500, 25),
            ("BRG004", "BRG004", "Gula Pasir 1 kg", "Sembako", "pack", 17000, 20),
            ("BRG005", "BRG005", "Minyak Goreng 1 L", "Sembako", "pouch", 18000, 24),
            ("BRG006", "BRG006", "Kopi Sachet", "Minuman", "pcs", 2000, 75),
            ("BRG007", "BRG007", "Susu UHT 250 ml", "Minuman", "kotak", 6500, 30),
            ("BRG008", "BRG008", "Sabun Mandi", "Perawatan", "pcs", 5000, 32),
            ("BRG009", "BRG009", "Roti Cokelat", "Makanan", "pcs", 7000, 18),
            ("BRG010", "BRG010", "Telur 1 kg", "Sembako", "kg", 29000, 15),
        ]
        now = datetime.now().isoformat(timespec="seconds")
        conn.executemany(
            """INSERT INTO products(sku,barcode,name,category,unit,price,stock,created_at)
               VALUES(?,?,?,?,?,?,?,?)""",
            [(*row, now) for row in examples],
        )

    # Settings
    def get_setting(self, key: str, default: str = "") -> str:
        with self.session() as conn:
            row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
            return str(row["value"]) if row else default

    def set_setting(self, key: str, value: str) -> None:
        with self.session() as conn:
            conn.execute(
                "INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, str(value)),
            )

    def save_initial_settings(self, store_name: str, business_type: str) -> None:
        self.set_setting("store_name", store_name.strip())
        self.set_setting("business_type", business_type)

    # Authentication
    def authenticate(self, username: str, password: str) -> dict[str, Any] | None:
        with self.session() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE username=? AND active=1", (username.strip(),)
            ).fetchone()
        if not row:
            return None
        digest, _ = self._hash_password(password, row["salt"])
        if secrets.compare_digest(digest, row["password_hash"]):
            return {"id": row["id"], "username": row["username"], "role": row["role"]}
        return None

    def change_password(self, user_id: int, new_password: str) -> None:
        if len(new_password) < 6:
            raise ValueError("Kata sandi minimal 6 karakter.")
        digest, salt = self._hash_password(new_password)
        with self.session() as conn:
            conn.execute("UPDATE users SET password_hash=?,salt=? WHERE id=?", (digest, salt, user_id))

    # Products
    def list_products(self, search: str = "", include_inactive: bool = False) -> list[dict[str, Any]]:
        sql = "SELECT * FROM products WHERE 1=1"
        params: list[Any] = []
        if not include_inactive:
            sql += " AND active=1"
        if search.strip():
            term = f"%{search.strip()}%"
            sql += " AND (sku LIKE ? OR barcode LIKE ? OR name LIKE ? OR category LIKE ?)"
            params.extend([term, term, term, term])
        sql += " ORDER BY name COLLATE NOCASE"
        with self.session() as conn:
            return [dict(r) for r in conn.execute(sql, params).fetchall()]

    def get_product_by_code(self, code: str) -> dict[str, Any] | None:
        with self.session() as conn:
            row = conn.execute(
                "SELECT * FROM products WHERE active=1 AND (barcode=? OR sku=?)", (code.strip(), code.strip())
            ).fetchone()
        return dict(row) if row else None

    def get_product(self, product_id: int) -> dict[str, Any] | None:
        with self.session() as conn:
            row = conn.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
        return dict(row) if row else None

    def save_product(self, product: dict[str, Any], product_id: int | None = None) -> int:
        required = ["sku", "barcode", "name", "category", "unit"]
        if any(not str(product.get(k, "")).strip() for k in required):
            raise ValueError("SKU, barcode, nama, kategori, dan satuan wajib diisi.")
        price, stock = int(product["price"]), int(product["stock"])
        if price < 0 or stock < 0:
            raise ValueError("Harga dan stok tidak boleh negatif.")
        values = (
            str(product["sku"]).strip().upper(), str(product["barcode"]).strip().upper(),
            str(product["name"]).strip(), str(product["category"]).strip(), str(product["unit"]).strip(), price, stock,
        )
        with self.session() as conn:
            if product_id:
                conn.execute(
                    """UPDATE products SET sku=?,barcode=?,name=?,category=?,unit=?,price=?,stock=? WHERE id=?""",
                    (*values, product_id),
                )
                return product_id
            cur = conn.execute(
                """INSERT INTO products(sku,barcode,name,category,unit,price,stock,created_at)
                   VALUES(?,?,?,?,?,?,?,?)""",
                (*values, datetime.now().isoformat(timespec="seconds")),
            )
            return int(cur.lastrowid)

    def delete_product(self, product_id: int) -> None:
        # Soft delete agar histori transaksi tetap utuh.
        with self.session() as conn:
            conn.execute("UPDATE products SET active=0 WHERE id=?", (product_id,))

    # Sales / checkout
    def checkout(
        self, items: list[dict[str, Any]], cashier: dict[str, Any], discount: int, paid: int
    ) -> dict[str, Any]:
        if not items:
            raise ValueError("Keranjang masih kosong.")
        if discount < 0 or paid < 0:
            raise ValueError("Diskon dan pembayaran tidak boleh negatif.")

        with self.session() as conn:
            conn.execute("BEGIN IMMEDIATE")
            subtotal = 0
            prepared: list[dict[str, Any]] = []
            for item in items:
                product = conn.execute(
                    "SELECT * FROM products WHERE id=? AND active=1", (int(item["product_id"]),)
                ).fetchone()
                if not product:
                    raise ValueError(f"Produk {item.get('name', '')} tidak ditemukan atau sudah nonaktif.")
                qty = int(item["qty"])
                if qty <= 0:
                    raise ValueError("Jumlah barang harus lebih dari nol.")
                if qty > product["stock"]:
                    raise ValueError(f"Stok {product['name']} tidak cukup. Sisa stok: {product['stock']}.")
                line_total = int(product["price"]) * qty
                subtotal += line_total
                prepared.append({
                    "product_id": product["id"], "sku": product["sku"], "name": product["name"],
                    "qty": qty, "unit_price": int(product["price"]), "line_total": line_total,
                })

            discount = min(int(discount), subtotal)
            total = subtotal - discount
            if paid < total:
                raise ValueError(f"Uang pembayaran kurang. Total yang harus dibayar: Rp{total:,}.")
            change = paid - total
            now = datetime.now()
            invoice = f"TRX-{now:%Y%m%d-%H%M%S}-{secrets.randbelow(900)+100}"
            item_count = sum(x["qty"] for x in prepared)
            cur = conn.execute(
                """INSERT INTO sales(invoice_no,sale_date,cashier_id,cashier_name,subtotal,discount,total,paid,change_amount,item_count)
                   VALUES(?,?,?,?,?,?,?,?,?,?)""",
                (invoice, now.isoformat(timespec="seconds"), cashier.get("id"), cashier.get("username", "Kasir"),
                 subtotal, discount, total, paid, change, item_count),
            )
            sale_id = int(cur.lastrowid)
            for item in prepared:
                conn.execute(
                    """INSERT INTO sale_items(sale_id,product_id,sku,product_name,qty,unit_price,line_total)
                       VALUES(?,?,?,?,?,?,?)""",
                    (sale_id, item["product_id"], item["sku"], item["name"], item["qty"], item["unit_price"], item["line_total"]),
                )
                conn.execute("UPDATE products SET stock=stock-? WHERE id=?", (item["qty"], item["product_id"]))

            result = {
                "id": sale_id, "invoice_no": invoice, "sale_date": now.isoformat(timespec="seconds"),
                "cashier_name": cashier.get("username", "Kasir"), "items": prepared,
                "subtotal": subtotal, "discount": discount, "total": total,
                "paid": paid, "change_amount": change, "item_count": item_count,
            }
            return result

    def list_sales(self, limit: int = 500) -> list[dict[str, Any]]:
        with self.session() as conn:
            rows = conn.execute("SELECT * FROM sales ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]

    def get_sale(self, sale_id: int) -> dict[str, Any] | None:
        with self.session() as conn:
            sale = conn.execute("SELECT * FROM sales WHERE id=?", (sale_id,)).fetchone()
            if not sale:
                return None
            items = conn.execute("SELECT * FROM sale_items WHERE sale_id=? ORDER BY id", (sale_id,)).fetchall()
        result = dict(sale)
        result["items"] = [dict(r) for r in items]
        return result

    def summary(self) -> dict[str, int]:
        with self.session() as conn:
            sales = conn.execute(
                "SELECT COUNT(*) AS n, COALESCE(SUM(total),0) AS revenue FROM sales WHERE date(sale_date)=date('now','localtime')"
            ).fetchone()
            products = conn.execute("SELECT COUNT(*) AS n FROM products WHERE active=1").fetchone()
            low = conn.execute("SELECT COUNT(*) AS n FROM products WHERE active=1 AND stock<=5").fetchone()
            all_sales = conn.execute("SELECT COUNT(*) AS n FROM sales").fetchone()
        return {"today_sales": int(sales["n"]), "today_revenue": int(sales["revenue"]),
                "products": int(products["n"]), "low_stock": int(low["n"]), "all_sales": int(all_sales["n"])}

    def daily_sales(self, days: int = 7) -> list[dict[str, Any]]:
        with self.session() as conn:
            rows = conn.execute(
                """SELECT date(sale_date) AS day, COALESCE(SUM(total),0) AS revenue
                   FROM sales WHERE date(sale_date)>=date('now','localtime',?)
                   GROUP BY date(sale_date) ORDER BY day""",
                (f"-{max(1, days)} days",),
            ).fetchall()
        return [dict(r) for r in rows]

    def update_store_profile(self, store_name: str, logo_path: str = "") -> None:
        self.set_setting("store_name", store_name.strip())
        if logo_path:
            self.set_setting("logo_path", logo_path)

    def backup_database(self, destination: str | Path) -> None:
        import shutil
        shutil.copy2(self.db_path, destination)
