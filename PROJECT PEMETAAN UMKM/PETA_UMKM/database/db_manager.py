from __future__ import annotations
import sqlite3
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime
from utils.security import hash_password

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "database" / "peta_umkm.db"

class DatabaseManager:
    def __init__(self, db_path: str | Path = DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self):
        conn = sqlite3.connect(self.db_path, timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    @contextmanager
    def transaction(self):
        conn = self.connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self):
        with self.connect() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    full_name TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'admin',
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    description TEXT DEFAULT '',
                    color TEXT DEFAULT '#2D8C75',
                    is_active INTEGER NOT NULL DEFAULT 1
                );
                CREATE TABLE IF NOT EXISTS umkm (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    category_id INTEGER NOT NULL,
                    description TEXT DEFAULT '',
                    address TEXT NOT NULL,
                    village TEXT DEFAULT '',
                    district TEXT NOT NULL,
                    city TEXT NOT NULL,
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    phone TEXT DEFAULT '',
                    opening_hours TEXT DEFAULT '',
                    price_range TEXT DEFAULT '',
                    image_path TEXT DEFAULT '',
                    is_active INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(category_id) REFERENCES categories(id) ON DELETE RESTRICT
                );
                CREATE INDEX IF NOT EXISTS idx_umkm_category ON umkm(category_id);
                CREATE INDEX IF NOT EXISTS idx_umkm_area ON umkm(city, district);
                CREATE TABLE IF NOT EXISTS favorites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    umkm_id INTEGER NOT NULL UNIQUE,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(umkm_id) REFERENCES umkm(id) ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    action TEXT NOT NULL,
                    entity TEXT NOT NULL,
                    entity_id INTEGER,
                    details TEXT DEFAULT '',
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE SET NULL
                );
            """)
            count = conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
            if count == 0:
                categories = [
                    ("Makanan Siap Saji", "Warung makan, nasi, lauk, dan makanan matang", "#E88B45"),
                    ("Sembako", "Beras, minyak, gula, telur, dan kebutuhan harian", "#3B82A0"),
                    ("Camilan & Kue", "Snack, jajanan pasar, roti, dan kue", "#C77DAD"),
                    ("Minuman", "Kopi, jus, minuman segar, dan minuman kemasan", "#6D8ED6"),
                    ("Sayur & Buah", "Sayuran, buah segar, dan bahan pangan", "#63A66B"),
                    ("Fashion", "Pakaian, hijab, dan aksesori", "#A184C7"),
                    ("Kerajinan", "Produk kerajinan dan suvenir lokal", "#B58B52"),
                    ("Jasa", "Laundry, jahit, servis, dan jasa rumahan", "#718096"),
                    ("Lainnya", "Produk atau layanan UMKM lainnya", "#7C8A91"),
                ]
                conn.executemany("INSERT INTO categories(name, description, color) VALUES(?,?,?)", categories)
            admin = conn.execute("SELECT id FROM users WHERE username='admin'").fetchone()
            if not admin:
                salt, digest = hash_password("umkm12345")
                conn.execute("INSERT INTO users(username,full_name,salt,password_hash,role) VALUES(?,?,?,?,?)",
                             ("admin", "Administrator PETA UMKM", salt, digest, "admin"))
            # Demo points are illustrative and must be replaced with verified business coordinates.
            if conn.execute("SELECT COUNT(*) FROM umkm").fetchone()[0] == 0:
                cat = {r["name"]: r["id"] for r in conn.execute("SELECT id,name FROM categories")}
                rows = [
                    ("Dapur Rasa Medan", "Makanan Siap Saji", "Masakan rumahan dan nasi lauk untuk makan siang.", "Jl. H. Misbah No. 18", "Hamdan", "Medan Maimun", "Medan", 3.5766, 98.6818, "081234560101", "08.00–20.00", "Rp10.000–Rp30.000"),
                    ("Warung Nasi Kak Ina", "Makanan Siap Saji", "Menu nasi, ayam penyet, dan lauk harian.", "Jl. Sisingamangaraja", "Teladan Barat", "Medan Kota", "Medan", 3.5635, 98.6957, "081234560102", "07.00–21.00", "Rp12.000–Rp28.000"),
                    ("Kedai Mie Pojok", "Makanan Siap Saji", "Mie dan makanan siap saji.", "Jl. Iskandar Muda", "Petisah Hulu", "Medan Baru", "Medan", 3.5845, 98.6653, "081234560103", "10.00–22.00", "Rp15.000–Rp35.000"),
                    ("Toko Berkah Jaya", "Sembako", "Kebutuhan pokok rumah tangga dan bahan dapur.", "Jl. Brigjen Katamso", "Kampung Baru", "Medan Maimun", "Medan", 3.5680, 98.6892, "081234560104", "07.00–20.00", "Harga bervariasi"),
                    ("Sembako Makmur", "Sembako", "Beras, minyak goreng, gula, telur, dan gas.", "Jl. Setia Budi", "Tanjung Rejo", "Medan Sunggal", "Medan", 3.5705, 98.6358, "081234560105", "06.30–21.00", "Harga bervariasi"),
                    ("Roti Manis Nusa", "Camilan & Kue", "Roti rumahan dan kue untuk pesanan.", "Jl. Gajah Mada", "Babura", "Medan Baru", "Medan", 3.5797, 98.6605, "081234560106", "07.00–19.00", "Rp5.000–Rp45.000"),
                    ("Kue Tradisional Bu Yanti", "Camilan & Kue", "Jajanan pasar dan kue tradisional.", "Jl. Sei Batang Hari", "Babura Sunggal", "Medan Sunggal", "Medan", 3.5908, 98.6484, "081234560107", "06.00–14.00", "Rp2.000–Rp25.000"),
                    ("Kopi Sudut Kota", "Minuman", "Kopi susu dan minuman racikan.", "Jl. Dr. Mansyur", "Padang Bulan", "Medan Baru", "Medan", 3.5631, 98.6558, "081234560108", "09.00–23.00", "Rp12.000–Rp28.000"),
                    ("Jus Segar Pelangi", "Minuman", "Jus buah segar tanpa campuran berlebihan.", "Jl. Karya Wisata", "Pangkalan Masyhur", "Medan Johor", "Medan", 3.5269, 98.6764, "081234560109", "09.00–20.00", "Rp8.000–Rp18.000"),
                    ("Kebun Buah Harian", "Sayur & Buah", "Buah musiman dan sayuran segar.", "Jl. Setia Budi", "Tanjung Sari", "Medan Selayang", "Medan", 3.5486, 98.6302, "081234560110", "06.00–18.00", "Harga bervariasi"),
                    ("Benang Kreatif", "Fashion", "Pakaian kasual dan aksesori buatan lokal.", "Jl. Gatot Subroto", "Sei Sikambing D", "Medan Petisah", "Medan", 3.5940, 98.6642, "081234560111", "10.00–20.00", "Rp25.000–Rp150.000"),
                    ("Anyam Sari", "Kerajinan", "Aksesori dan kerajinan tangan.", "Jl. Karya Jaya", "Gedung Johor", "Medan Johor", "Medan", 3.5355, 98.6813, "081234560112", "09.00–17.00", "Rp15.000–Rp100.000"),
                ]
                conn.executemany("""INSERT INTO umkm(name,category_id,description,address,village,district,city,latitude,longitude,phone,opening_hours,price_range)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""", [(n,cat[c],d,a,v,di,ci,la,lo,p,h,pr) for n,c,d,a,v,di,ci,la,lo,p,h,pr in rows])
