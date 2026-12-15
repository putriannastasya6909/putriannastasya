# Kumpulan Proyek Python OOP — Aplikasi Desktop GUI

Repository ini berisi kumpulan proyek tugas pemrograman Python berbasis Object-Oriented Programming (OOP) dengan antarmuka desktop (GUI).

## Daftar proyek

| No. | Proyek | Teknologi / konsep | Status |
|---:|---|---|---|
| 1 | [SIP-BANSOS](01_SIP-BANSOS/README.md) | Python, OOP, Tkinter/CustomTkinter, SQLite, SAW, Pandas, Matplotlib | Prototipe dapat dijalankan |
| 2 | [KASIRKU](02_KASIRKU/README.md) | Python, OOP, Tkinter/ttk, SQLite, POS, barcode, Excel | Prototipe dapat dijalankan |
| 3 | [MEDICARE CLINIC](03_MEDICARE-CLINIC/README.md) | Rancangan sistem administrasi klinik desktop | Tahap perencanaan; source code belum dibuat |

## 1. SIP-BANSOS

Sistem Pendukung Keputusan untuk membantu menyusun rekomendasi prioritas calon penerima bantuan sosial menggunakan metode Simple Additive Weighting (SAW). Fitur mencakup pengelolaan alternatif, pengaturan kriteria dan bobot, preprocessing, eksplorasi data, perhitungan SAW, serta hasil perangkingan.

### Preview tampilan

![Preview halaman Kriteria dan Bobot SIP-BANSOS](01_SIP-BANSOS/screenshots/preview_kriteria_bobot.png)

> Gambar di atas adalah preview tampilan perbaikan halaman Kriteria & Bobot, bukan tangkapan layar baru dari komputer pengguna. Tambahkan screenshot aktual hasil menjalankan aplikasi ke folder `01_SIP-BANSOS/screenshots/`.

Dataset dummy tambahan tersedia di `01_SIP-BANSOS/data/datasets/`:
- `dataset_bansos_dummy_baru_120.csv` — 120 baris data simulasi tanpa nilai kosong.
- `dataset_bansos_dummy_missing_120.csv` — 120 baris data simulasi dengan beberapa nilai kosong untuk uji preprocessing.

**Menjalankan (Windows):** buka terminal pada folder `01_SIP-BANSOS`, lalu jalankan:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## 2. KASIRKU

Aplikasi kasir desktop dengan dua profil: UMKM (grafik penjualan dan ekspor Excel) serta Supermarket/Swalayan (berfokus pada transaksi dan struk). Fitur mencakup login/logout, pengelolaan produk, barcode, keranjang, pembayaran, stok, dan riwayat transaksi.

### Preview tampilan

![Preview dashboard KASIRKU profil UMKM](02_KASIRKU/screenshots/preview_dashboard_umkm.png)

> Gambar ini merupakan preview dashboard untuk dokumentasi tampilan. Tambahkan screenshot aktual hasil menjalankan aplikasi ke folder `02_KASIRKU/screenshots/`.

**Menjalankan (Windows):** buka terminal pada folder `02_KASIRKU`, lalu jalankan:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Akun demo: `admin` / `admin123`.

## 3. MEDICARE CLINIC

Rancangan sistem informasi klinik desktop yang mencakup pendaftaran pasien, antrean, pemeriksaan, rekam medis, farmasi, pembayaran, dan laporan. Proyek ini masih berupa rancangan dan belum berisi aplikasi yang dapat dijalankan. Lihat [dokumen rancangan](03_MEDICARE-CLINIC/README.md).

## Referensi video

Tautan video YouTube yang disertakan:

[https://youtu.be/O6XOQc4n0k4](https://youtu.be/O6XOQc4n0k4)

> Tautan dicantumkan sesuai permintaan. Judul dan isi video belum diverifikasi dalam dokumentasi ini.

## Struktur repository

```text
Kumpulan_Proyek_Python_OOP/
├── README.md
├── .gitignore
├── 01_SIP-BANSOS/
├── 02_KASIRKU/
└── 03_MEDICARE-CLINIC/
```

## Catatan data dan keamanan

- Seluruh dataset contoh pada SIP-BANSOS bersifat fiktif untuk pengujian akademik.
- Jangan mengunggah data pribadi warga/pasien, kata sandi, token, file database operasional, atau informasi sensitif ke repository publik.
- File database lokal (`.db`, `.sqlite`) dan virtual environment (`.venv`) diabaikan oleh `.gitignore`.
- Preview gambar perlu dibedakan dari screenshot aktual aplikasi. Untuk laporan/demonstrasi, ambil screenshot langsung dari aplikasi yang berjalan.
