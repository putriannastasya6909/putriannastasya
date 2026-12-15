import tkinter as tk
from tkinter import messagebox
from .widgets import BG, WHITE, NAVY, TEAL, MUTED, TEXT, BORDER


class SetupFrame(tk.Frame):
    def __init__(self, parent, db, on_complete):
        super().__init__(parent, bg=BG)
        self.db = db
        self.on_complete = on_complete
        self.store_name = tk.StringVar(value="TOKO SAYA")
        self.business_type = tk.StringVar(value="UMKM")
        self._build()

    def _build(self):
        outer = tk.Frame(self, bg=BG)
        outer.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(outer, text="KASIRKU", bg=BG, fg=NAVY, font=("Segoe UI", 29, "bold")).pack()
        tk.Label(outer, text="Setup awal aplikasi kasir desktop", bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(pady=(3, 18))
        panel = tk.Frame(outer, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        panel.pack(ipadx=22, ipady=22, fill="x")
        body = tk.Frame(panel, bg=WHITE)
        body.pack(padx=28, pady=26, fill="x")
        tk.Label(body, text="Nama toko / usaha", bg=WHITE, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Entry(body, textvariable=self.store_name, font=("Segoe UI", 11), relief="solid", bd=1).pack(fill="x", pady=(6, 18), ipady=7)
        tk.Label(body, text="Pilih profil usaha", bg=WHITE, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        for value, title, desc in [
            ("UMKM", "UMKM / Toko kecil", "Dengan grafik penjualan dan ekspor laporan Excel."),
            ("SUPERMARKET", "Supermarket / Swalayan", "Tanpa grafik penjualan; fokus pada transaksi dan struk."),
        ]:
            line = tk.Frame(body, bg="#F7FAFC", highlightbackground=BORDER, highlightthickness=1)
            line.pack(fill="x", pady=6)
            rb = tk.Radiobutton(line, text=title, variable=self.business_type, value=value, bg="#F7FAFC", fg=TEXT,
                                activebackground="#F7FAFC", font=("Segoe UI", 10, "bold"), anchor="w")
            rb.pack(anchor="w", padx=10, pady=(8, 0))
            tk.Label(line, text=desc, bg="#F7FAFC", fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", padx=34, pady=(0, 8))
        tk.Button(body, text="Simpan Pengaturan", command=self._save, bg=TEAL, fg=WHITE,
                  activebackground="#0B5F59", activeforeground=WHITE, bd=0,
                  font=("Segoe UI", 10, "bold"), cursor="hand2").pack(fill="x", pady=(16, 0), ipady=10)
        tk.Label(outer, text="Akun demo pertama: admin  |  kata sandi: admin123", bg=BG, fg=MUTED,
                 font=("Segoe UI", 8)).pack(pady=12)

    def _save(self):
        name = self.store_name.get().strip()
        if not name:
            messagebox.showwarning("Validasi", "Nama toko harus diisi.", parent=self)
            return
        self.db.save_initial_settings(name, self.business_type.get())
        self.on_complete()


class LoginFrame(tk.Frame):
    def __init__(self, parent, db, on_success):
        super().__init__(parent, bg=BG)
        self.db = db
        self.on_success = on_success
        self.username = tk.StringVar(value="admin")
        self.password = tk.StringVar(value="admin123")
        self._build()

    def _build(self):
        outer = tk.Frame(self, bg=BG)
        outer.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(outer, text="KASIRKU", bg=BG, fg=NAVY, font=("Segoe UI", 31, "bold")).pack()
        tk.Label(outer, text=self.db.get_setting("store_name", "Toko Anda"), bg=BG, fg=MUTED,
                 font=("Segoe UI", 11)).pack(pady=(0, 20))
        panel = tk.Frame(outer, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        panel.pack(fill="x")
        body = tk.Frame(panel, bg=WHITE)
        body.pack(padx=34, pady=30, fill="x")
        tk.Label(body, text="Masuk ke aplikasi", bg=WHITE, fg=TEXT, font=("Segoe UI", 17, "bold")).pack(anchor="w")
        tk.Label(body, text="Gunakan akun kasir untuk melanjutkan.", bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 18))
        tk.Label(body, text="Username", bg=WHITE, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        user_entry = tk.Entry(body, textvariable=self.username, font=("Segoe UI", 11), relief="solid", bd=1)
        user_entry.pack(fill="x", pady=(5, 14), ipady=7)
        tk.Label(body, text="Kata sandi", bg=WHITE, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        pass_entry = tk.Entry(body, textvariable=self.password, show="•", font=("Segoe UI", 11), relief="solid", bd=1)
        pass_entry.pack(fill="x", pady=(5, 18), ipady=7)
        tk.Button(body, text="LOGIN", command=self._login, bg=TEAL, fg=WHITE, activebackground="#0B5F59",
                  activeforeground=WHITE, bd=0, font=("Segoe UI", 10, "bold"), cursor="hand2").pack(fill="x", ipady=10)
        pass_entry.bind("<Return>", lambda _e: self._login())
        user_entry.focus_set()
        tk.Label(outer, text="Akun awal demo: admin / admin123", bg=BG, fg=MUTED, font=("Segoe UI", 8)).pack(pady=13)

    def _login(self):
        user = self.db.authenticate(self.username.get(), self.password.get())
        if not user:
            messagebox.showerror("Login gagal", "Username atau kata sandi tidak sesuai.", parent=self)
            return
        self.on_success(user)
