# Roadmap Pengembangan PETA UMKM ke Web dan Mobile

Desktop ini dapat diposisikan sebagai **prototype validasi kebutuhan dan alur bisnis**, bukan sebagai backend produksi yang langsung dipakai oleh web/mobile.

## Arsitektur target

```text
Web (React/Vue) ─┐
                 ├── REST API (FastAPI) ── Service Layer ── PostgreSQL/PostGIS
Mobile (Flutter) ┘             │                    │
                               ├── Authentication   ├── UMKM & Categories
                               ├── Search/Filter    ├── Coordinates / Geospatial
                               └── Admin CRUD       └── Audit Logs
```

## Tahapan pengembangan

### Tahap 1 — Validasi data
- Ganti data demo dengan data UMKM yang diverifikasi melalui survei, pendataan kelurahan/kecamatan, atau formulir pendaftaran.
- Minta persetujuan pemilik usaha sebelum menerbitkan lokasi, nomor telepon, foto, dan jam operasional.
- Standarkan nama kategori, alamat, kecamatan, kelurahan, dan format nomor telepon.
- Gunakan koordinat hasil geocoding atau penentuan titik GPS yang dicek ulang.

### Tahap 2 — Backend API
- Pindahkan logika bisnis dari SQLite desktop ke layanan FastAPI.
- Gunakan PostgreSQL + PostGIS untuk pencarian spasial, misalnya UMKM dalam radius tertentu atau batas administrasi.
- Buat endpoint publik untuk pencarian, kategori, detail, dan peta.
- Buat endpoint admin yang memerlukan autentikasi dan otorisasi.
- Tambahkan validasi, rate limiting, logging, backup, dan pengelolaan rahasia aplikasi.

### Tahap 3 — Web dan mobile
- Web publik: katalog, filter, peta, detail, kontak, dan pendaftaran UMKM.
- Dashboard admin web: verifikasi data, CRUD, statistik, moderasi, dan ekspor.
- Mobile: pencarian berbasis lokasi dengan izin eksplisit, petunjuk rute, favorit tersinkronisasi, serta notifikasi perubahan informasi usaha.
- Sediakan desain responsif dan aksesibilitas untuk pengguna baru.

### Tahap 4 — Fitur nilai tambah
- UMKM terverifikasi dan badge status verifikasi.
- Rekomendasi berdasarkan kategori, wilayah, dan preferensi yang dipilih pengguna (bukan profiling sensitif).
- Filter buka sekarang berdasarkan jam operasional yang diperbarui pemilik.
- Rute multi-stop untuk wisata belanja lokal.
- QR code profil UMKM.
- Form klaim/pembaruan profil oleh pemilik usaha.
- Statistik sebaran dan kesenjangan layanan per kelurahan/kecamatan.

## Perhatian

Peta dasar dari OpenStreetMap memiliki ketentuan penggunaan tile dan atribusi. Untuk trafik besar, gunakan penyedia tile yang sesuai atau host tile sendiri. Jangan mengandalkan server tile publik sebagai layanan tanpa batas. Data koordinat dan kontak UMKM harus akurat, aman, dan dipublikasikan dengan persetujuan pemilik.
