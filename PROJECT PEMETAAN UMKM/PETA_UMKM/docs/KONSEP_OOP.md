# Penerapan Konsep OOP pada PETA UMKM

## Pemisahan tanggung jawab

- `DatabaseManager`: mengatur koneksi SQLite, skema tabel, foreign key, dan transaksi.
- `AuthService`: memvalidasi login admin dan memeriksa hash password.
- `CategoryService`: mengambil, menambahkan, dan menonaktifkan kategori.
- `UMKMService`: validasi koordinat, pencarian/filter, CRUD, favorit, dan pencatatan audit.
- `ReportService`: menghitung ringkasan direktori dan mengekspor data.
- `PetaUMKMApp`: mengatur jendela, navigasi, halaman, dialog, dan interaksi antarkomponen GUI.
- Model `UMKM`, `Category`, dan `User` merepresentasikan entitas bisnis.

## Empat konsep OOP

1. **Encapsulation** — logika validasi, query, transaksi, dan perubahan data ditempatkan pada service/database manager. GUI mengaksesnya melalui method, bukan mengubah tabel secara langsung.
2. **Abstraction** — halaman GUI tidak perlu mengetahui detail SQL. Misalnya, UI memanggil `umkm.create(data)` dan service mengelola validasi serta transaksi.
3. **Inheritance** — kelas jendela utama `PetaUMKMApp` mewarisi `customtkinter.CTk`, sedangkan dialog dan komponen mewarisi kelas widget CustomTkinter.
4. **Polymorphism** — komponen widget yang berbeda (tombol, entry, option menu, text box, tabel) memberikan perilaku interaksi yang berbeda melalui antarmuka event/callback yang digunakan oleh GUI. Ini adalah penggunaan polymorphism dari framework, bukan hierarki model buatan yang dipaksakan.

## Catatan akademik

Jika dosen meminta contoh inheritance/polymorphism yang lebih eksplisit pada class domain, proyek dapat dikembangkan dengan interface repository atau kelas abstrak `BaseService`. Untuk prototipe ini, desain berfokus pada pemisahan tanggung jawab yang sederhana dan relevan.
