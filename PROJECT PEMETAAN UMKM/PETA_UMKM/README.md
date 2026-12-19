# PETA UMKM — Desktop UMKM Mapping System

Aplikasi desktop berbasis **Python OOP**, **CustomTkinter**, dan **SQLite** untuk membantu pengguna menemukan UMKM berdasarkan kategori dan wilayah, melihat lokasinya pada peta, serta membantu admin mengelola direktori usaha lokal.

## 1. Fitur

### Mode Pengunjung (tanpa login)
- Jelajahi katalog UMKM.
- Cari berdasarkan nama usaha, produk/deskripsi, alamat, kecamatan, kota, atau kategori.
- Filter berdasarkan kategori dan wilayah.
- Urutkan berdasarkan nama, data terbaru, kategori, atau wilayah.
- Lihat detail alamat, jam operasional, rentang harga, kontak, dan koordinat.
- Simpan/hapus UMKM favorit (disimpan lokal pada perangkat).
- Buka lokasi melalui OpenStreetMap dan buka WhatsApp bila nomor tersedia.

### Mode Admin
- Login admin.
- Dashboard ringkasan jumlah UMKM, kategori, kecamatan, dan favorit.
- CRUD direktori UMKM (penghapusan menggunakan nonaktifkan/soft delete agar data audit tidak hilang).
- Tambah dan nonaktifkan kategori.
- Pilih titik koordinat melalui peta dengan klik kanan (membutuhkan `tkintermapview`) atau isi latitude/longitude manual.
- Unggah foto opsional; file disalin ke `assets/umkm/` dan ditampilkan pada dialog detail.
- Ekspor direktori aktif ke CSV yang bisa dibuka dengan Excel.
- Audit log untuk penambahan, perubahan, dan penonaktifan UMKM.

### Peta
Aplikasi menggunakan OpenStreetMap melalui `tkintermapview`. Database, proses CRUD, pencarian, dan favorit berjalan lokal. **Tile peta memerlukan koneksi internet** saat peta ditampilkan. Jika `tkintermapview` belum terpasang, aplikasi tetap dapat dibuka dan tombol OpenStreetMap akan membuka peta di browser.

## 2. Instalasi Windows

1. Ekstrak `PETA_UMKM_PROJECT.zip`.
2. Buka folder `PETA_UMKM` di Visual Studio Code.
3. Buka Terminal di folder proyek.
4. Jalankan perintah berikut:

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

Jika perintah `python` tidak dikenali, coba gunakan `py` untuk setiap perintah Python.

## 3. Akun Demo

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `umkm12345` |

Pengunjung tidak perlu login. Login admin melalui tombol **Masuk Admin** di kanan atas.

## 4. Data Demo dan Akurasi Lokasi

Database dibuat otomatis pada saat aplikasi pertama kali dijalankan. Terdapat kategori contoh dan 12 profil UMKM ilustratif di beberapa kecamatan Medan.

**Nama usaha, nomor kontak, serta koordinat contoh merupakan data fiktif/ilustratif untuk demonstrasi.** Jangan menganggap data demo sebagai rekomendasi bisnis atau titik usaha nyata. Sebelum aplikasi dipakai publik, ganti data tersebut dengan data UMKM yang telah diverifikasi dan dapatkan persetujuan pemilik usaha untuk publikasi informasi kontak/lokasi.

## 5. Struktur Folder

```text
PETA_UMKM/
├── main.py
├── requirements.txt
├── README.md
├── database/
│   ├── __init__.py
│   ├── db_manager.py
│   └── peta_umkm.db          # dibuat otomatis saat dijalankan
├── models/
│   └── entities.py
├── services/
│   ├── auth_service.py
│   ├── category_service.py
│   ├── umkm_service.py
│   └── report_service.py
├── gui/
│   └── app.py
├── utils/
│   └── security.py
├── docs/
│   ├── PENGEMBANGAN_WEB_MOBILE.md
│   └── KONSEP_OOP.md
└── tests/
    └── test_services.py
```

## 6. Database

Tabel utama:
- `users`: akun admin dan hash password PBKDF2.
- `categories`: kategori UMKM.
- `umkm`: profil usaha, wilayah, dan koordinat.
- `favorites`: daftar favorit lokal.
- `audit_logs`: jejak aksi CRUD oleh admin.

Foreign key aktif. Penghapusan UMKM dilakukan sebagai soft delete (`is_active=0`) agar data historis tidak langsung dihilangkan.

## 7. Alur Demo Presentasi

1. Jalankan `python main.py` sebagai pengunjung.
2. Cari `makanan`, pilih kategori **Makanan Siap Saji**, atau masukkan wilayah seperti **Medan Baru**.
3. Klik **Detail & lokasi** pada kartu UMKM.
4. Klik **Lihat di Peta** untuk membuka koordinat pada OpenStreetMap.
5. Kembali ke aplikasi, simpan satu UMKM ke favorit dan buka menu **UMKM Favorit**.
6. Tekan **Masuk Admin** menggunakan akun demo.
7. Buka **Kelola UMKM**, tambah data usaha, dan gunakan **Pilih Koordinat di Peta** untuk menentukan posisi.
8. Edit atau nonaktifkan data, kemudian buka dashboard dan ekspor CSV.

## 8. Catatan Pengembangan

Aplikasi ini merupakan prototipe desktop akademik yang dirancang agar dapat dikembangkan ke web/mobile. Rekomendasi arsitektur lanjutan dijelaskan dalam `docs/PENGEMBANGAN_WEB_MOBILE.md`.

## 9. Pengujian

Jalankan pengujian service tanpa membuka GUI:

```powershell
python -m unittest discover -s tests -v
```

GUI perlu diuji langsung pada komputer Windows setelah dependensi terpasang. Peta tile membutuhkan akses internet.
