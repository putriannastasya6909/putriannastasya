# SIP-BANSOS — Desktop SPK Penerima Bantuan Sosial

Aplikasi desktop Python untuk mengelola data alternatif, preprocessing, eksplorasi data, perhitungan SAW, dan hasil perangkingan.

> **Penting:** Dataset dan rubrik skor bawaan hanya untuk demonstrasi tugas. Bobot, skor kategori, dan kriteria harus ditinjau serta disesuaikan dengan pedoman program bantuan yang sah sebelum dipakai untuk data nyata. Hasil SAW adalah rekomendasi prioritas untuk diverifikasi manusia, bukan penetapan penerima secara otomatis.

## Fitur

- Dashboard ringkasan.
- Dataset contoh dimuat otomatis saat aplikasi dibuka.
- Impor CSV dan Excel (`.xlsx`, `.xls`) dengan dialog pemetaan kolom.
- Nama kolom dari file tidak menentukan struktur halaman aplikasi. Sistem memetakan kolom ke 10 kriteria tetap.
- CRUD data alternatif (tambah, ubah, hapus, lihat) serta ekspor CSV.
- Pengaturan bobot dan tipe Benefit/Cost.
- Pengaturan skor numerik untuk kategori teks yang ditemukan dalam dataset.
- Laporan nilai kosong dan kategori yang belum dipetakan.
- Statistik deskriptif dan visualisasi distribusi.
- Perhitungan SAW serta ekspor hasil ranking CSV.
- Data alternatif, pengaturan bobot, dan rubrik tersimpan pada database SQLite lokal.

## Kebutuhan

- Python 3.10 atau lebih baru.
- Windows, macOS, atau Linux dengan Tkinter tersedia.

## Instalasi (Windows)

1. Ekstrak folder proyek.
2. Buka PowerShell di folder `spk_bansos_app`.
3. Buat virtual environment (cukup sekali):

   ```powershell
   python -m venv .venv
   ```

4. Instal pustaka ke dalam virtual environment:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

5. Jalankan aplikasi:

   ```powershell
   .\.venv\Scripts\python.exe main.py
   ```

   Alternatifnya, klik dua kali `run_windows.bat`. File tersebut akan membuat `.venv` jika belum ada, memasang kebutuhan aplikasi, lalu menjalankan GUI.

   Jika `.venv` sudah pernah dibuat, lewati langkah 3. Tidak perlu membuatnya ulang setiap kali membuka aplikasi.

## Menjalankan di macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Jika Tkinter belum tersedia di Linux, pasang paket Tkinter dari repositori distribusi Linux yang digunakan.

## Cara mengganti data dummy dengan data asli

1. Buka **Data Alternatif** lalu pilih **Impor Data**.
2. Pilih file CSV atau Excel.
3. Pada jendela **Pemetaan Kolom**, cocokkan kolom file dengan field aplikasi. Nama header file boleh berbeda dari file dummy.
4. Buka **Preprocessing** untuk memeriksa nilai kosong dan kategori yang belum mendapat skor.
5. Buka **Kriteria & Bobot → Atur Skor Kategori** untuk memberi skor pada kategori baru. Untuk nilai numerik, sistem mengonversi ke angka secara otomatis.
6. Pastikan bobot dan tipe Benefit/Cost telah sesuai pedoman penilaian, lalu jalankan **Perhitungan SAW**.

Tidak perlu mengubah kode hanya karena nama header file berbeda, selama dataset menyediakan informasi yang dapat dipetakan ke 10 kriteria. Jika definisi kriteria atau kebijakan penilaian berubah, konfigurasi dan rubrik perlu ditinjau.

## Kriteria bawaan

1. Umur
2. Pekerjaan
3. Status perkawinan
4. Pendapatan
5. Desil
6. Kondisi rumah
7. Jumlah tanggungan
8. Pendidikan
9. Aset
10. Disabilitas

Bobot dan tipe Benefit/Cost yang disediakan merupakan nilai awal demonstrasi yang dapat diubah di aplikasi.

## Struktur proyek

```text
spk_bansos_app/
├── main.py
├── database/
│   └── database.py
├── models/
│   ├── app_state.py
│   ├── alternative.py
│   └── criteria.py
├── services/
│   ├── exploration.py
│   ├── preprocessing.py
│   ├── rubrics.py
│   └── saw.py
├── gui/
│   ├── app.py
│   ├── dialogs.py
│   └── widgets.py
├── data/
│   └── contoh_calon_penerima.csv
├── tests/
│   └── test_saw.py
└── requirements.txt
```

## Uji logika SAW

Dari folder proyek jalankan:

```bash
python tests/test_saw.py
```

## Catatan teknis

- Data alternatif, konfigurasi bobot, dan rubrik disimpan pada SQLite lokal sehingga tetap tersedia saat aplikasi dibuka kembali. File database berada di `data/spk_bansos.db`.
- Aplikasi menerima CSV dan Excel. Untuk data dengan banyak sheet, versi awal ini membaca sheet pertama.
- Baris yang tidak memiliki nilai valid pada seluruh 10 kriteria tidak ikut dihitung dan ditampilkan sebagai jumlah data yang perlu dilengkapi.
- Untuk kriteria Cost dengan nilai nol, sistem memperlakukan nilai nol sebagai nilai biaya paling rendah dalam normalisasi SAW. Pastikan interpretasi datanya memang sesuai.
- Aplikasi ini merupakan prototipe akademik, bukan sistem resmi penyaluran bantuan sosial.
