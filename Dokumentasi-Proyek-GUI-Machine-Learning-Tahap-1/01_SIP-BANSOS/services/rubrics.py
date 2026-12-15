"""Rubrik demonstrasi untuk kategori pada dataset dummy.

Rubrik ini BUKAN standar resmi pemerintah. Sesuaikan dan verifikasi dengan
pedoman program bantuan yang benar sebelum memakai data nyata.
"""
DEFAULT_CATEGORY_SCORES = {
    "pekerjaan": {
        "Tidak bekerja": 5, "Buruh harian": 4, "Pekerja informal": 3,
        "Wiraswasta kecil": 3, "Karyawan tetap": 2, "ASN": 1,
    },
    "status_perkawinan": {
        "Orang tua tunggal": 5, "Cerai hidup": 4, "Cerai mati": 4,
        "Menikah": 2, "Belum menikah": 2,
    },
    "kondisi_rumah": {
        "Tidak layak": 5, "Semi permanen": 4, "Sederhana": 3,
        "Layak": 2, "Permanen": 1,
    },
    "pendidikan": {
        "Tidak sekolah": 1, "SD": 1, "SMP": 2, "SMA/SMK": 3,
        "Diploma": 4, "Sarjana": 5,
    },
    "aset": {
        "Tidak ada": 1, "Sangat sedikit": 2, "Sedikit": 3,
        "Sedang": 4, "Banyak": 5,
    },
    "disabilitas": {
        "Tidak": 0, "Ya": 1, "Ringan": 1, "Sedang": 1, "Berat": 1,
    },
}
