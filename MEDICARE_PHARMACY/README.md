# MEDICARE PHARMACY — Python OOP Desktop Edition

**"Your Everyday Healthcare Partner"**

Implementasi aplikasi desktop **MEDICARE PHARMACY** menggunakan **Python**, **CustomTkinter**, **SQLite**, dan **Pillow** dengan arsitektur **Object-Oriented Programming (OOP)**.

> **Catatan Pemisahan Sistem:** Versi desktop Python ini menggunakan database **SQLite lokal** (`database/medicare_pharmacy.db`), terpisah secara independen dari versi web yang menggunakan Firebase. Tidak ada sinkronisasi data otomatis antara versi web dan desktop.
> **Batasan Simulasi:** Seluruh produk, stok, dan transaksi pada aplikasi ini merupakan simulasi akademik tanpa layanan medis atau pembayaran nyata.

## Konsep OOP yang Diterapkan
1. **Abstraction**: `User(ABC)` dan `BaseService(ABC)` mendefinisikan kontrak method abstrak.
2. **Inheritance**: `Admin` dan `Customer` mewarisi `User`; seluruh service mewarisi `BaseService`.
3. **Polymorphism**: Implementasi `get_role_label()`, `get_permissions()`, dan `can_access_admin()` berbeda pada `Admin` dan `Customer`.
4. **Encapsulation**: Atribut sensitif (`_password_hash`, `_stock`, `_price`) dilindungi dengan properti (`@property`) dan validasi setter.

## Struktur Folder
- `main.py` — Entry point aplikasi desktop
- `database/db_manager.py` — Manajemen koneksi SQLite, skema relasional, dan seed data awal
- `models/` — Entitas domain OOP (`User`, `Admin`, `Customer`, `Product`, `Category`, `Cart`, `CartItem`, `Order`, `OrderItem`, `StockMovement`)
- `services/` — Lapisan logika bisnis (`AuthService`, `ProductService`, `CartService`, `OrderService`, `StockService`, `ReportService`, `ImageManager`)
- `gui/` — Antarmuka CustomTkinter (`MainWindow`, `LoginFrame`, `RegisterFrame`, `AdminDashboard`, `CustomerDashboard`, `ProductFrame`, `ProductDetailFrame`, `CartFrame`, `CheckoutFrame`, `OrderFrame`, `StockFrame`)
- `assets/images/` — Gambar produk demonstrasi

## Cara Instalasi & Menjalankan (Windows / macOS / Linux)
```bash
cd MEDICARE_PHARMACY_PYTHON
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
python main.py
```

## Akun Demo Bawaan (Database SQLite Lokal)
- **Admin Demo**: `admin@medicare.local` / `Admin123!` (dibuat saat inisialisasi SQLite lokal untuk pengujian dosen/mahasiswa)
- **Customer Demo**: `customer@medicare.local` / `Customer123!` (atau daftar akun Customer baru melalui tab Registrasi)
