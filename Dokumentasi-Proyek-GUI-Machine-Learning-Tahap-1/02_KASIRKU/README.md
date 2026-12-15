# KASIRKU — Aplikasi Kasir Desktop Python OOP

Aplikasi Point of Sale (POS) berbasis desktop untuk UMKM atau Supermarket/Swalayan. Dibangun dengan Python, Tkinter/ttk, SQLite, dan struktur berorientasi objek (OOP).

## Profil aplikasi

Saat pertama kali dibuka, pilih salah satu profil:

- **UMKM**: dashboard dengan grafik penjualan, input dan pengelolaan produk, transaksi, struk, barcode, login/logout, logo usaha, serta ekspor laporan Excel.
- **Supermarket/Swalayan**: dashboard ringkasan tanpa grafik penjualan; fokus pada input produk, transaksi kasir, barcode, dan struk yang mencantumkan barang, jumlah, subtotal, diskon, total, uang dibayar, serta kembalian. Menu ekspor Excel dan grafik tidak ditampilkan pada profil ini.

Profil dipilih sekali pada setup awal. Jika ingin mengganti profil untuk demonstrasi, tutup aplikasi lalu hapus/ubah file `data/kasir.db` setelah membuat salinan cadangan. Penghapusan database akan menghapus seluruh data transaksi dan produk lokal.

## Fitur

1. Login dan logout.
2. Setup nama toko dan pilihan profil usaha.
3. Upload logo toko melalui halaman Pengaturan.
4. Input, ubah, cari, dan nonaktifkan produk secara manual.
5. SKU dan barcode produk. Barcode Code 39 dapat disimpan sebagai PNG.
6. Kolom pemindaian barcode/SKU pada halaman kasir. Scanner USB yang bekerja seperti keyboard dapat digunakan; atur scanner untuk mengirim Enter setelah kode.
7. Keranjang transaksi: tambah barang, ubah jumlah, hapus item, dan kosongkan keranjang.
8. Validasi stok, penghitungan subtotal, diskon nominal, total, uang dibayar, dan kembalian.
9. Penyimpanan transaksi dan pengurangan stok secara otomatis setelah transaksi berhasil.
10. Pembuatan struk TXT yang dapat dibuka, disimpan, dan dikirim ke printer melalui sistem operasi.
11. Riwayat transaksi dan pembukaan ulang struk.
12. Profil UMKM: grafik penjualan dan ekspor Excel dengan sheet Transaksi, Detail Barang, dan Daftar Produk.

## Persyaratan

- Python 3.10 atau lebih baru.
- Tkinter (umumnya sudah termasuk pada distribusi Python Windows; di Linux mungkin perlu paket `python3-tk`).
- Library di `requirements.txt`: Pillow, Matplotlib, dan openpyxl.

## Menjalankan di Windows

1. Ekstrak folder proyek.
2. Jalankan `run_windows.bat`, atau buka terminal pada folder proyek dan jalankan:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Menjalankan di macOS / Linux

```bash
python3 -m pip install -r requirements.txt
python3 main.py
```

Jika Tkinter belum tersedia pada Linux, pasang paket Tkinter dari repositori distribusi Linux terlebih dahulu.

## Akun demo

- Username: `admin`
- Kata sandi awal: `admin123`

Ganti kata sandi melalui menu Pengaturan sebelum aplikasi dipakai dengan data operasional.

## Data awal dan input manual

Pada database yang baru dibuat, aplikasi menyediakan 10 produk contoh agar alur demonstrasi dapat langsung dicoba. Produk tersebut dapat diubah atau dinonaktifkan. Produk baru ditambahkan melalui halaman **Produk**; aplikasi tidak memerlukan upload dataset Excel/CSV. Transaksi dan stok tersimpan di SQLite pada `data/kasir.db`.

Folder utama:

```text
kasir_desktop/
├── main.py
├── database/
│   └── database.py
├── services/
│   ├── cashier_service.py
│   ├── barcode_service.py
│   ├── receipt_service.py
│   └── excel_service.py
├── gui/
│   ├── app.py
│   ├── auth_views.py
│   ├── pages.py
│   └── widgets.py
├── assets/
├── data/
├── receipts/
├── exports/
├── tests/
└── requirements.txt
```

## Pengujian logika transaksi

Dari folder proyek, jalankan:

```bash
python -m unittest discover -s tests -v
```

Pengujian mencakup kalkulasi keranjang, pembayaran, perubahan stok, penyimpanan transaksi, dan validasi barcode.

## Catatan penggunaan

- Nilai diskon yang dimasukkan adalah nominal rupiah, bukan persentase.
- Harga dan nilai pembayaran dimasukkan sebagai angka tanpa tanda titik atau `Rp`.
- Barcode bawaan menggunakan Code 39 dan mendukung huruf kapital, angka, spasi, serta karakter `- . $ / + %`.
- Struk TXT dibuat di folder `receipts`. Tombol Cetak menggunakan perintah cetak sistem operasi bila tersedia; jika tidak, file dibuka agar pengguna dapat memilih Print/Cetak.
- Aplikasi ini merupakan prototipe tugas kuliah/demo lokal, belum mencakup sinkronisasi multi-terminal, database server, pembayaran digital, pajak, atau pengamanan produksi.
