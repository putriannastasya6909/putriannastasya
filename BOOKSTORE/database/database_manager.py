from __future__ import annotations

from contextlib import contextmanager
import os
import sqlite3
from typing import Iterator, Optional
from models.user import User


class DatabaseManager:
    """Mengelola koneksi SQLite, skema relasional, transaksi, dan data awal toko buku."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self._db_path = db_path or os.path.join(base_dir, "database", "bookstore.db")
        os.makedirs(os.path.dirname(self._db_path), exist_ok=True)
        self.initialize_database()

    @property
    def db_path(self) -> str:
        return self._db_path

    @contextmanager
    def get_connection(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize_database(self) -> None:
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('admin', 'customer')),
                    phone TEXT DEFAULT '',
                    address TEXT DEFAULT '',
                    created_at TEXT DEFAULT (datetime('now', 'localtime'))
                );
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    description TEXT DEFAULT '',
                    is_book_category INTEGER NOT NULL DEFAULT 1
                );
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    category_id INTEGER NOT NULL,
                    author_or_brand TEXT NOT NULL,
                    description TEXT NOT NULL,
                    price INTEGER NOT NULL CHECK(price > 0),
                    discount_percent INTEGER NOT NULL DEFAULT 0 CHECK(discount_percent >= 0 AND discount_percent <= 90),
                    stock INTEGER NOT NULL DEFAULT 0 CHECK(stock >= 0),
                    rating REAL NOT NULL DEFAULT 4.8,
                    sold_count INTEGER NOT NULL DEFAULT 0,
                    image_path TEXT DEFAULT '',
                    is_book INTEGER NOT NULL DEFAULT 1,
                    isbn TEXT DEFAULT '',
                    publisher TEXT DEFAULT '',
                    pages INTEGER DEFAULT 0,
                    published_date TEXT DEFAULT '',
                    dimensions TEXT DEFAULT '',
                    weight_grams INTEGER DEFAULT 0,
                    book_format TEXT DEFAULT '',
                    is_featured INTEGER NOT NULL DEFAULT 0,
                    is_active INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT DEFAULT (datetime('now', 'localtime')),
                    FOREIGN KEY (category_id) REFERENCES categories(id) ON UPDATE CASCADE
                );
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS cart_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    added_at TEXT DEFAULT (datetime('now', 'localtime')),
                    UNIQUE(user_id, product_id),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
                );
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_code TEXT NOT NULL UNIQUE,
                    user_id INTEGER NOT NULL,
                    customer_name TEXT NOT NULL,
                    shipping_address TEXT NOT NULL,
                    shipping_method TEXT NOT NULL,
                    payment_method TEXT NOT NULL,
                    subtotal INTEGER NOT NULL,
                    discount_total INTEGER NOT NULL DEFAULT 0,
                    shipping_cost INTEGER NOT NULL DEFAULT 0,
                    grand_total INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Diproses',
                    created_at TEXT DEFAULT (datetime('now', 'localtime')),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE RESTRICT
                );
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS order_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER NOT NULL,
                    product_id INTEGER,
                    product_name TEXT NOT NULL,
                    unit_price INTEGER NOT NULL,
                    discount_percent INTEGER NOT NULL DEFAULT 0,
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    subtotal INTEGER NOT NULL,
                    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL
                );
                """
            )

        self._seed_initial_data()

    def _seed_initial_data(self) -> None:
        with self.get_connection() as conn:
            cursor = conn.cursor()

            user_count = cursor.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            if user_count == 0:
                admin_hash = User.hash_password("admin123")
                cust_hash = User.hash_password("pelanggan123")
                cursor.executemany(
                    """
                    INSERT INTO users (full_name, email, password_hash, role, phone, address)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            "Rizky Pratama (Admin)",
                            "admin@bookstore.id",
                            admin_hash,
                            "admin",
                            "0812-9000-1122",
                            "Kantor Pusat Bookstore, Jl. Literasi No. 10, Jakarta",
                        ),
                        (
                            "Budi Santoso",
                            "budi@pelanggan.id",
                            cust_hash,
                            "customer",
                            "0813-4567-8901",
                            "Jl. Melati Indah No. 24, Bandung 40132",
                        ),
                        (
                            "Siti Rahmawati",
                            "siti@pelanggan.id",
                            cust_hash,
                            "customer",
                            "0856-7788-9900",
                            "Jl. Diponegoro No. 88, Surabaya 60241",
                        ),
                    ],
                )

            cat_count = cursor.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
            if cat_count == 0:
                categories = [
                    ("Buku", "Buku umum, pengembangan diri, bisnis, dan referensi populer.", 1),
                    ("Novel dan Sastra", "Karya sastra klasik, novel fiksi modern, dan antologi cerita.", 1),
                    ("Komik dan Manga", "Komik lokal, manga terjemahan resmi, dan novel grafis.", 1),
                    ("Pendidikan", "Buku ajar universitas, pemrograman, sains, dan persiapan ujian.", 1),
                    ("Buku Anak", "Buku cerita bergambar, fabel edukatif, dan ensiklopedia anak.", 1),
                    ("English Books", "Koleksi buku impor berbahasa Inggris lintas genre.", 1),
                    ("Stationery", "Notebook, pena kaligrafi, spidol ilustrasi, dan alat tulis.", 0),
                    ("Tas dan Aksesori", "Tas buku kanvas, ransel kampus, dan pembatas buku kulit.", 0),
                    ("Mainan dan Hobi", "Permainan edukasi kayu, catur, dan perlengkapan kerajinan.", 0),
                ]
                cursor.executemany(
                    "INSERT INTO categories (name, description, is_book_category) VALUES (?, ?, ?)",
                    categories,
                )

            prod_count = cursor.execute("SELECT COUNT(*) FROM products").fetchone()[0]
            if prod_count == 0:
                cat_rows = cursor.execute("SELECT id, name FROM categories").fetchall()
                cat_map = {row["name"]: row["id"] for row in cat_rows}

                products = [
                    (
                        "Lautan Sunyi di Ujung Timur",
                        cat_map["Novel dan Sastra"],
                        "Eleanor Vance",
                        "Novel sastra kontemporer edisi sampul keras tentang perjalanan seorang arsiparis maritim mencari catatan kapal yang hilang di kepulauan timur.",
                        129000, 15, 28, 4.9, 184,
                        "assets/products/prod_01_novel_laut.jpg",
                        1, "978-602-06-7112-4", "Pustaka Nusantara", 384, "2025-11-12", "14 x 21 cm", 420, "Hardcover", 1,
                    ),
                    (
                        "Senja di Pelabuhan Lama",
                        cat_map["Novel dan Sastra"],
                        "Nadira Putri",
                        "Fiksi romansa sejarah berlatar kota pelabuhan tahun 1970-an yang mengisahkan pertemuan dua penulis muda dan surat-surat yang tak pernah terkirim.",
                        95000, 10, 35, 4.8, 142,
                        "assets/products/prod_02_fiksi_senja.png",
                        1, "978-602-06-6891-9", "Balai Aksara", 296, "2026-01-18", "13.5 x 20 cm", 310, "Softcover", 1,
                    ),
                    (
                        "Jejak Langit Nusantara",
                        cat_map["Novel dan Sastra"],
                        "Raka Pratama",
                        "Epik petualangan fiksi yang merangkai mitologi bahari Nusantara dengan drama keluarga modern lintas generasi.",
                        115000, 0, 19, 4.7, 96,
                        "assets/products/prod_03_novel_bumi.png",
                        1, "978-602-03-9941-2", "Lentera Cipta", 412, "2026-02-04", "14 x 21 cm", 440, "Softcover", 0,
                    ),
                    (
                        "Pendekar Pedang Besi Vol. 1",
                        cat_map["Komik dan Manga"],
                        "Oda Kenichi",
                        "Komik aksi petualangan edisi kolektor dengan ilustrasi tinta tajam mengisahkan perjalanan ksatria muda di negeri kabut.",
                        58000, 10, 44, 4.9, 265,
                        "assets/products/prod_04_komik_samurai.jpg",
                        1, "978-602-04-8812-1", "M&C Studio", 204, "2026-03-01", "12 x 18 cm", 190, "Softcover", 1,
                    ),
                    (
                        "Pemrograman Berorientasi Objek dengan Python",
                        cat_map["Pendidikan"],
                        "Dr. Elias Vance & Prof. Sarah Chen",
                        "Buku teks komprehensif membahas enkapsulasi, pewarisan, polimorfisme, abstraksi, arsitektur berlapis, dan studi kasus GUI desktop.",
                        185000, 15, 22, 5.0, 210,
                        "assets/products/prod_05_oop_python.jpg",
                        1, "978-623-00-5410-8", "Informatika Press", 520, "2026-01-05", "17 x 24 cm", 740, "Hardcover", 1,
                    ),
                    (
                        "Algoritma & Basis Data Modern",
                        cat_map["Pendidikan"],
                        "Dr. Hendra Wijaya",
                        "Panduan kuliah teknik informatika mencakup kompleksitas algoritma, indeks B-Tree, normalisasi relasional, dan optimasi kueri SQL.",
                        162000, 0, 17, 4.8, 118,
                        "assets/products/prod_06_pendidikan_data.png",
                        1, "978-623-00-5199-2", "Akademika Mandiri", 448, "2025-09-20", "16 x 23 cm", 620, "Softcover", 0,
                    ),
                    (
                        "Petualangan Kancil & Sahabat Hutan",
                        cat_map["Buku Anak"],
                        "Bunda Sari",
                        "Buku cerita bergambar penuh warna untuk anak usia 4-8 tahun dengan pesan moral kejujuran, kerja sama, dan kepedulian alam.",
                        68000, 20, 40, 4.9, 175,
                        "assets/products/prod_07_anak_petualang.png",
                        1, "978-602-08-3345-7", "Tunas Ceria", 64, "2026-02-14", "21 x 21 cm", 230, "Boardbook", 1,
                    ),
                    (
                        "Ensiklopedia Sains Pertama untuk Anak",
                        cat_map["Buku Anak"],
                        "Tim Edukasi Visual",
                        "Mengenalkan tata surya, dinosaurus, tumbuhan, dan eksperimen sederhana di rumah melalui ilustrasi interaktif ramah anak.",
                        145000, 10, 16, 4.8, 89,
                        "assets/products/prod_08_anak_sains.png",
                        1, "978-602-08-4120-9", "Bintang Ilmu", 128, "2025-12-03", "22 x 28 cm", 580, "Hardcover", 0,
                    ),
                    (
                        "Kebiasaan Kecil Berdampak Besar",
                        cat_map["Buku"],
                        "Aditya Mahesa",
                        "Buku pengembangan diri praktis tentang membangun rutinitas produktif, fokus mendalam, dan pengelolaan energi harian secara bertahap.",
                        108000, 15, 31, 4.9, 312,
                        "assets/products/prod_09_self_atomic.png",
                        1, "978-602-06-7001-1", "Karsa Pustaka", 310, "2025-10-10", "14 x 21 cm", 350, "Softcover", 1,
                    ),
                    (
                        "Clean Python Architecture & Design Patterns",
                        cat_map["English Books"],
                        "Marcus Ellis",
                        "Practical English engineering handbook exploring SOLID principles, repository patterns, dependency injection, and testable Python packages.",
                        265000, 10, 14, 4.9, 134,
                        "assets/products/prod_10_english_clean.png",
                        1, "978-1-80324-912-6", "Northgate Technical", 398, "2026-01-25", "18 x 23.5 cm", 640, "Softcover", 1,
                    ),
                    (
                        "Notebook Hardcover Linen A5 Navy",
                        cat_map["Stationery"],
                        "Kertas Karya",
                        "Buku catatan bersampul kain linen biru navy dengan 192 halaman kertas ivory 100gsm bebas tembus tinta, pita pembatas, dan karet pengunci.",
                        89000, 0, 50, 4.8, 224,
                        "assets/products/prod_11_notebook_linen.jpg",
                        0, "", "", 0, "", "14.8 x 21 cm", 290, "", 1,
                    ),
                    (
                        "Pena Kaligrafi Kuningan Klasik",
                        cat_map["Stationery"],
                        "Atelier Pena",
                        "Fountain pen berbahan kuningan solid dengan nib halus 0.5mm yang seimbang untuk menulis jurnal, catatan kuliah, maupun tanda tangan.",
                        175000, 12, 18, 4.9, 95,
                        "assets/products/prod_12_pena_kuningan.png",
                        0, "", "", 0, "", "14 x 1.2 cm", 65, "", 0,
                    ),
                    (
                        "Set Spidol Ilustrasi Dual-Tip 24 Warna",
                        cat_map["Stationery"],
                        "ChromaArt Studio",
                        "Paket alat tulis gambar berbasis alkohol dengan ujung kuas lentur dan ujung pahat presisi, cocok untuk sketsa desain dan komik.",
                        138000, 20, 27, 4.7, 152,
                        "assets/products/prod_13_marker_set.png",
                        0, "", "", 0, "", "18 x 16 x 6 cm", 420, "", 0,
                    ),
                    (
                        "Tas Kanvas Buku & Pembatas Kulit",
                        cat_map["Tas dan Aksesori"],
                        "Harper & Co. Goods",
                        "Tas tote berbahan kanvas tebal 16oz dengan saku khusus buku hardcover serta paket 3 pembatas buku kulit asli.",
                        215000, 10, 15, 4.9, 168,
                        "assets/products/prod_14_tote_kanvas.jpg",
                        0, "", "", 0, "", "38 x 30 x 14 cm", 510, "", 1,
                    ),
                    (
                        "Ransel Kampus Laptop 15 Inci Anti-Air",
                        cat_map["Tas dan Aksesori"],
                        "UrbanPack Studio",
                        "Tas ransel ergonomis dengan kompartemen empuk untuk laptop 15 inci, dua saku botol, dan lapisan luar tahan cipratan air.",
                        298000, 15, 12, 4.8, 110,
                        "assets/products/prod_15_ransel_kampus.png",
                        0, "", "", 0, "", "44 x 30 x 15 cm", 780, "", 0,
                    ),
                    (
                        "Set Catur Kayu Lipat & Kerajinan Edukasi",
                        cat_map["Mainan dan Hobi"],
                        "Kriya Nusantara",
                        "Papan catur kayu pinus lipat berfinishing halus lengkap dengan bidak pemberat dan kartu panduan strategi untuk melatih logika.",
                        159000, 0, 20, 4.8, 77,
                        "assets/products/prod_16_catur_kayu.png",
                        0, "", "", 0, "", "34 x 17 x 5 cm", 690, "", 0,
                    ),
                ]

                cursor.executemany(
                    """
                    INSERT INTO products (
                        name, category_id, author_or_brand, description, price,
                        discount_percent, stock, rating, sold_count, image_path,
                        is_book, isbn, publisher, pages, published_date,
                        dimensions, weight_grams, book_format, is_featured
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    products,
                )

            order_count = cursor.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
            if order_count == 0:
                budi_row = cursor.execute(
                    "SELECT id, full_name, address FROM users WHERE email = 'budi@pelanggan.id'"
                ).fetchone()
                siti_row = cursor.execute(
                    "SELECT id, full_name, address FROM users WHERE email = 'siti@pelanggan.id'"
                ).fetchone()
                p1 = cursor.execute(
                    "SELECT id, name, price, discount_percent FROM products WHERE name LIKE 'Pemrograman Berorientasi Objek%'"
                ).fetchone()
                p2 = cursor.execute(
                    "SELECT id, name, price, discount_percent FROM products WHERE name LIKE 'Notebook Hardcover%'"
                ).fetchone()
                p3 = cursor.execute(
                    "SELECT id, name, price, discount_percent FROM products WHERE name LIKE 'Lautan Sunyi%'"
                ).fetchone()

                if budi_row and p1 and p2:
                    p1_unit = int(round(p1["price"] * (100 - p1["discount_percent"]) / 100))
                    p2_unit = int(round(p2["price"] * (100 - p2["discount_percent"]) / 100))
                    subtotal = p1_unit + p2_unit
                    discount_total = (p1["price"] - p1_unit) + (p2["price"] - p2_unit)
                    cursor.execute(
                        """
                        INSERT INTO orders (
                            order_code, user_id, customer_name, shipping_address,
                            shipping_method, payment_method, subtotal, discount_total,
                            shipping_cost, grand_total, status, created_at
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now', '-3 days', 'localtime'))
                        """,
                        (
                            "ORD-20261212-001",
                            budi_row["id"],
                            budi_row["full_name"],
                            budi_row["address"],
                            "Pengiriman Kurir Reguler",
                            "Transfer Bank (Virtual Account)",
                            subtotal,
                            discount_total,
                            0,
                            subtotal,
                            "Selesai",
                        ),
                    )
                    oid1 = cursor.lastrowid
                    cursor.executemany(
                        """
                        INSERT INTO order_items (
                            order_id, product_id, product_name, unit_price,
                            discount_percent, quantity, subtotal
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        [
                            (oid1, p1["id"], p1["name"], p1_unit, p1["discount_percent"], 1, p1_unit),
                            (oid1, p2["id"], p2["name"], p2_unit, p2["discount_percent"], 1, p2_unit),
                        ],
                    )

                if siti_row and p3:
                    p3_unit = int(round(p3["price"] * (100 - p3["discount_percent"]) / 100))
                    subtotal2 = p3_unit * 2
                    discount_total2 = (p3["price"] - p3_unit) * 2
                    cursor.execute(
                        """
                        INSERT INTO orders (
                            order_code, user_id, customer_name, shipping_address,
                            shipping_method, payment_method, subtotal, discount_total,
                            shipping_cost, grand_total, status, created_at
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now', '-1 day', 'localtime'))
                        """,
                        (
                            "ORD-20261214-002",
                            siti_row["id"],
                            siti_row["full_name"],
                            siti_row["address"],
                            "Pengiriman Kurir Reguler",
                            "QRIS Simulasi",
                            subtotal2,
                            discount_total2,
                            0,
                            subtotal2,
                            "Dikirim",
                        ),
                    )
                    oid2 = cursor.lastrowid
                    cursor.execute(
                        """
                        INSERT INTO order_items (
                            order_id, product_id, product_name, unit_price,
                            discount_percent, quantity, subtotal
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (oid2, p3["id"], p3["name"], p3_unit, p3["discount_percent"], 2, subtotal2),
                    )
