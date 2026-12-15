# MEDICARE CLINIC — Rancangan Sistem Informasi Klinik Desktop

**Status: tahap perencanaan.** Folder ini mendokumentasikan ide dan ruang lingkup proyek klinik yang telah dibahas. Source code GUI belum dibuat, sehingga folder ini belum dapat dijalankan.

## Tujuan

Merancang aplikasi desktop untuk membantu administrasi klinik pratama, mulai dari pendaftaran, antrean, pencatatan pemeriksaan, farmasi, pembayaran, hingga laporan.

## Modul yang direncanakan

1. Login dan pengaturan hak akses (admin, petugas pendaftaran, dokter, apoteker, kasir).
2. Dashboard operasional.
3. Data pasien (tambah, ubah, pencarian, riwayat kunjungan).
4. Pendaftaran dan antrean.
5. Pemeriksaan dan rekam medis.
6. Data obat dan pengelolaan resep.
7. Pembayaran dan bukti transaksi.
8. Laporan kunjungan, transaksi, dan stok obat.

## Rencana teknologi

- Python dengan pendekatan Object-Oriented Programming.
- CustomTkinter untuk GUI desktop.
- SQLite untuk penyimpanan lokal.
- Pandas dan Matplotlib untuk laporan dan visualisasi.
- OpenPyXL dan ReportLab untuk ekspor dokumen.

## Alur utama

Pendaftaran pasien → antrean → pemeriksaan → resep/farmasi → pembayaran → riwayat dan laporan.

## Catatan

Proyek ini masih berupa rancangan. Gunakan data pasien fiktif untuk demonstrasi. Modul rekam medis harus menerapkan pembatasan akses; aplikasi administrasi tidak dimaksudkan untuk mendiagnosis pasien secara otomatis.

Tambahkan source code, `requirements.txt`, pengujian, dan screenshot aplikasi setelah implementasi dimulai.
