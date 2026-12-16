import hashlib
import os
import sqlite3
from pathlib import Path
from typing import Optional


class DatabaseManager:
    """Mengelola koneksi SQLite lokal, skema relasional, dan inisialisasi data demo."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        base_dir = Path(__file__).resolve().parent.parent
        default_db = base_dir / "database" / "medicare_pharmacy.db"
        self._db_path = str(db_path or default_db)
        Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        self.initialize_schema()
        self.seed_initial_data()

    @property
    def db_path(self) -> str:
        return self._db_path

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    @staticmethod
    def hash_password(password: str, salt: Optional[bytes] = None) -> str:
        salt_bytes = salt or os.urandom(16)
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt_bytes, 120_000
        )
        return f"{salt_bytes.hex()}:{digest.hex()}"

    @staticmethod
    def verify_password(password: str, stored_hash: str) -> bool:
        try:
            salt_hex, digest_hex = stored_hash.split(":", 1)
            salt_bytes = bytes.fromhex(salt_hex)
            expected = hashlib.pbkdf2_hmac(
                "sha256", password.encode("utf-8"), salt_bytes, 120_000
            ).hex()
            return hashlib.sha256(expected.encode()).hexdigest() == hashlib.sha256(
                digest_hex.encode()
            ).hexdigest()
        except ValueError:
            return False

    def initialize_schema(self) -> None:
        with self.get_connection() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    phone TEXT DEFAULT '',
                    address TEXT DEFAULT '',
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('admin', 'customer')),
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    description TEXT DEFAULT ''
                );

                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    category_id INTEGER NOT NULL,
                    description TEXT DEFAULT '',
                    price REAL NOT NULL CHECK(price >= 0),
                    discount_percent REAL NOT NULL DEFAULT 0,
                    stock INTEGER NOT NULL DEFAULT 0 CHECK(stock >= 0),
                    min_stock INTEGER NOT NULL DEFAULT 5,
                    expiry_date TEXT DEFAULT '',
                    image_path TEXT NOT NULL,
                    requires_staff_review INTEGER NOT NULL DEFAULT 0,
                    status TEXT NOT NULL DEFAULT 'active',
                    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT
                );

                CREATE TABLE IF NOT EXISTS cart_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    UNIQUE(user_id, product_id),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_number TEXT NOT NULL UNIQUE,
                    user_id INTEGER NOT NULL,
                    shipping_address TEXT NOT NULL,
                    payment_method TEXT NOT NULL,
                    subtotal REAL NOT NULL,
                    discount_total REAL NOT NULL,
                    shipping_fee REAL NOT NULL,
                    total_amount REAL NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS order_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER NOT NULL,
                    product_id INTEGER NOT NULL,
                    product_name TEXT NOT NULL,
                    unit_price REAL NOT NULL,
                    quantity INTEGER NOT NULL,
                    subtotal REAL NOT NULL,
                    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                    FOREIGN KEY (product_id) REFERENCES products(id)
                );

                CREATE TABLE IF NOT EXISTS stock_movements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    movement_type TEXT NOT NULL CHECK(movement_type IN ('IN', 'OUT')),
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    previous_stock INTEGER NOT NULL,
                    new_stock INTEGER NOT NULL,
                    reason TEXT NOT NULL,
                    actor_name TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
                );
                """
            )

    def seed_initial_data(self) -> None:
        with self.get_connection() as conn:
            user_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            if user_count == 0:
                now = "2026-01-10T08:00:00"
                conn.execute(
                    """
                    INSERT INTO users (full_name, email, phone, address, password_hash, role, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        "Administrator Apotek",
                        "admin@medicare.local",
                        "081100001111",
                        "Kantor Operasional MEDICARE PHARMACY",
                        self.hash_password("Admin123!"),
                        "admin",
                        now,
                    ),
                )
                conn.execute(
                    """
                    INSERT INTO users (full_name, email, phone, address, password_hash, role, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        "Nadia Customer Demo",
                        "customer@medicare.local",
                        "081234567890",
                        "Jl. Kesehatan Kampus No. 15",
                        self.hash_password("Customer123!"),
                        "customer",
                        now,
                    ),
                )

            cat_count = conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
            if cat_count == 0:
                categories = [
                    ("Obat Bebas (data demonstrasi)", "Item demonstrasi obat bebas."),
                    ("Vitamin dan Suplemen (data demonstrasi)", "Suplemen nutrisi harian demo."),
                    ("Alat Kesehatan", "Perangkat pemantau kesehatan rumah tangga."),
                    ("Perawatan Tubuh", "Produk kebersihan harian."),
                    ("Perawatan Kulit", "Pelembap dan pelindung kulit."),
                    ("Kebutuhan Ibu dan Anak", "Perawatan harian ibu dan bayi."),
                    ("Pertolongan Pertama", "Perlengkapan P3K dan kasa steril."),
                ]
                conn.executemany(
                    "INSERT INTO categories (name, description) VALUES (?, ?)",
                    categories,
                )

            prod_count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
            if prod_count == 0:
                cat_rows = conn.execute("SELECT id, name FROM categories").fetchall()
                cat_map = {r["name"]: r["id"] for r in cat_rows}
                products = [
                    (
                        "MEDICARE Paracetamol 500mg Tablet (Demo)",
                        cat_map["Obat Bebas (data demonstrasi)"],
                        "Produk demonstrasi kategori obat bebas 10 tablet.",
                        18500, 10, 85, 20, "2028-04-30",
                        "assets/images/prod_paracetamol.png", 0,
                    ),
                    (
                        "MEDICARE Antasida Kunyah Mint (Demo)",
                        cat_map["Obat Bebas (data demonstrasi)"],
                        "Produk demonstrasi kemasan netral MEDICARE.",
                        24000, 0, 42, 15, "2027-11-15",
                        "assets/images/prod_antasida.png", 0,
                    ),
                    (
                        "MEDICARE Sirup Herbal Khusus (Demo Pemeriksaan)",
                        cat_map["Obat Bebas (data demonstrasi)"],
                        "Item demonstrasi yang memerlukan pemeriksaan petugas.",
                        54000, 5, 14, 15, "2027-06-20",
                        "assets/images/prod_cough_syrup.png", 1,
                    ),
                    (
                        "MEDICARE Vitamin C 1000mg Immune Support",
                        cat_map["Vitamin dan Suplemen (data demonstrasi)"],
                        "Botol suplemen demonstrasi isi 180 tablet.",
                        165000, 15, 64, 12, "2028-09-01",
                        "assets/images/prod_vitamin_c_bottle.jpg", 0,
                    ),
                    (
                        "MEDICARE Vitamin D3 1000 IU + Zinc",
                        cat_map["Vitamin dan Suplemen (data demonstrasi)"],
                        "Suplemen demonstrasi softgel 60 butir.",
                        118000, 10, 38, 10, "2028-02-28",
                        "assets/images/prod_vitamin_d3.png", 0,
                    ),
                    (
                        "MEDICARE Digital Clinical Thermometer",
                        cat_map["Alat Kesehatan"],
                        "Termometer digital klinis presisi layar LCD.",
                        89000, 12, 50, 10, "2030-12-31",
                        "assets/images/prod_digital_thermometer.jpg", 0,
                    ),
                    (
                        "MEDICARE Fingertip Pulse Oximeter OLED",
                        cat_map["Alat Kesehatan"],
                        "Alat pemantau saturasi oksigen portabel.",
                        215000, 15, 22, 8, "2030-12-31",
                        "assets/images/prod_oximeter.png", 1,
                    ),
                    (
                        "MEDICARE Masker Medis 3-Ply (Box 50 pcs)",
                        cat_map["Alat Kesehatan"],
                        "Box dispenser masker medis 3 lapis higienis.",
                        42000, 0, 120, 25, "2029-08-15",
                        "assets/images/prod_surgical_masks.jpg", 0,
                    ),
                    (
                        "MEDICARE Antiseptic Hand Sanitizer Gel 250ml",
                        cat_map["Perawatan Tubuh"],
                        "Gel pembersih tangan cepat kering 250ml.",
                        36000, 10, 74, 20, "2028-07-01",
                        "assets/images/prod_sanitizer.png", 0,
                    ),
                    (
                        "MEDICARE Gentle Barrier Moisturizing Lotion",
                        cat_map["Perawatan Kulit"],
                        "Losion pelembap barrier kulit sensitif 150ml.",
                        145000, 18, 46, 12, "2028-10-12",
                        "assets/images/prod_skincare_lotion.jpg", 0,
                    ),
                    (
                        "MEDICARE Baby Mild Shampoo & Wash 300ml",
                        cat_map["Kebutuhan Ibu dan Anak"],
                        "Formula lembut untuk perawatan mandi bayi.",
                        74000, 5, 35, 10, "2028-05-18",
                        "assets/images/prod_baby_wash.png", 0,
                    ),
                    (
                        "MEDICARE Compact First Aid Kit Box",
                        cat_map["Pertolongan Pertama"],
                        "Kotak P3K kompak untuk rumah dan perjalanan.",
                        175000, 15, 33, 8, "2029-12-31",
                        "assets/images/prod_first_aid_kit.jpg", 0,
                    ),
                ]
                conn.executemany(
                    """
                    INSERT INTO products
                    (name, category_id, description, price, discount_percent, stock, min_stock, expiry_date, image_path, requires_staff_review)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    products,
                )
