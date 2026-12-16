# BOOKSTORE MANAGEMENT SYSTEM (Python OOP + CustomTkinter + SQLite + Pillow)

Aplikasi desktop manajemen toko buku dan ritel alat tulis yang terinspirasi dari pengalaman belanja **Gramedia.com**, dibangun menggunakan arsitektur **Object-Oriented Programming (OOP)** modular dengan Python, CustomTkinter, Pillow, dan database lokal SQLite.

---

## 1. Struktur Proyek Modular

```text
BOOKSTORE/
├── main.py                      # Entry point aplikasi desktop
├── requirements.txt             # Dependensi Python (customtkinter, Pillow)
├── README.md                    # Dokumentasi proyek & panduan instalasi
├── database/
│   ├── database_manager.py      # Manajemen koneksi, skema SQLite, & data awal
│   └── bookstore.db             # Database SQLite (otomatis dibuat saat run)
├── models/                      # Lapisan Entitas OOP (ABC, Inheritance, Encapsulation, Polymorphism)
│   ├── user.py                  # BaseEntity, User, Admin, Customer
│   ├── category.py              # Category
│   ├── product.py               # Product (Buku & Non-Buku)
│   ├── cart.py                  # Cart & CartItem
│   └── order.py                 # Order, OrderItem, ShippingMethod, CourierShipping, StorePickup
├── services/                    # Lapisan Logika Bisnis & Akses Data
│   ├── auth_service.py          # Login, registrasi, profil, daftar pelanggan
│   ├── product_service.py       # CRUD produk/kategori, pencarian, filter, sortir
│   ├── cart_service.py          # Keranjang permanen SQLite & validasi stok
│   ├── order_service.py         # Checkout atomik, status pesanan, laporan penjualan
│   └── image_manager.py         # Upload gambar lokal, resize proporsional Pillow, placeholder
├── gui/                         # Lapisan Antarmuka CustomTkinter (1366x768)
│   ├── theme.py                 # Palet Navy / Putih / Abu Terang / Oranye Hangat
│   ├── main_window.py           # Controller jendela utama & routing hak akses
│   ├── login.py                 # LoginFrame + tombol isi akun demo cepat
│   ├── register.py              # RegisterFrame
│   ├── customer_dashboard.py    # Beranda, Katalog, Detail, Riwayat Pesanan, Profil
│   ├── product_card.py          # Komponen kartu produk responsif
│   ├── product_detail.py        # Detail produk + spesifikasi buku (ISBN, Penerbit, dll.)
│   ├── cart.py                  # Halaman keranjang belanja
│   ├── checkout.py              # Halaman checkout simulasi + bukti transaksi
│   ├── admin_dashboard.py       # Sidebar admin, ringkasan KPI, kategori, stok, pelanggan, laporan
│   ├── product_management.py    # Tabel produk, tambah/edit produk, upload & preview gambar
│   └── order_management.py      # Manajemen transaksi & pembaruan status pesanan
├── assets/
│   ├── banners/                 # Banner promosi beranda
│   ├── icons/                   # Ikon aplikasi
│   └── products/                # 16+ gambar produk katalog lokal
└── tests/
    └── test_bookstore.py        # Pengujian otomatis fungsi utama (unittest)
```

---

## 2. Akun Demo Pengujian

| Peran | Email | Kata Sandi |
| :--- | :--- | :--- |
| **Administrator** | `admin@bookstore.id` | `admin123` |
| **Pelanggan Demo 1** | `budi@pelanggan.id` | `pelanggan123` |
| **Pelanggan Demo 2** | `siti@pelanggan.id` | `pelanggan123` |

---

## 3. Cara Instalasi & Menjalankan di Windows / Desktop Lokal

1. Pastikan **Python 3.10+** sudah terpasang di sistem Anda.
2. Masuk ke folder `BOOKSTORE`:
   ```bash
   cd BOOKSTORE
   ```
3. Pasang pustaka yang dibutuhkan:
   ```bash
   pip install -r requirements.txt
   ```
4. Jalankan aplikasi GUI desktop:
   ```bash
   python main.py
   ```
   > Saat pertama kali dijalankan, `DatabaseManager` otomatis membuat `database/bookstore.db` beserta 9 kategori, 16 produk contoh bergambar lokal, akun demo, dan riwayat pesanan awal.

5. Untuk menjalankan pengujian otomatis backend & database:
   ```bash
   python -m unittest tests/test_bookstore.py -v
   ```

---

## 4. Penerapan Konsep OOP

- **Abstraction**: `BaseEntity(ABC)`, `User(ABC)`, dan `ShippingMethod(ABC)` mendefinisikan kontrak method abstrak (`to_dict`, `get_role_permissions`, `calculate_cost`).
- **Inheritance**: `Admin(User)` dan `Customer(User)` mewarisi atribut dasar, hashing kata sandi, dan validasi email dari `User`. `CourierShipping` dan `StorePickup` mewarisi `ShippingMethod`.
- **Encapsulation**: Atribut entitas (`_price`, `_stock`, `_discount_percent`, `_email`, `_password_hash`) diproteksi dan divalidasi melalui Python `@property` getter/setter.
- **Polymorphism**: `user.get_role_permissions()`, `user.get_dashboard_title()`, `user.can_manage_store()`, serta strategi `ShippingMethod.calculate_cost()` dan `initial_order_status()` berperilaku dinamis sesuai tipe objeknya.
