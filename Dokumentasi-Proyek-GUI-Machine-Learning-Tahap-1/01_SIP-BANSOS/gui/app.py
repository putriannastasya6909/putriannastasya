from __future__ import annotations
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import pandas as pd
import numpy as np

from gui.widgets import (BG, NAVY, BLUE, TEXT, MUTED, BORDER, WHITE,
                         setup_style, make_tree, page_header, card)
from gui.dialogs import ImportMappingDialog, CategoryScoreDialog, AlternativeDialog
from models.app_state import AppState
from models.criteria import CRITERIA, DEFAULT_WEIGHTS, DEFAULT_TYPES
from services.preprocessing import build_canonical_dataframe
from services.saw import run_saw, transform_to_scores
from services.exploration import build_eda_summary
from database.database import load_config, save_config, load_alternatives, save_alternatives

try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_AVAILABLE = True
except Exception:
    MATPLOTLIB_AVAILABLE = False

APP_DIR = Path(__file__).resolve().parent.parent


class SPKApp:
    NAV_ITEMS = [
        ("dashboard", "Dashboard", "⌂"),
        ("alternatives", "Data Alternatif", "▤"),
        ("criteria", "Kriteria & Bobot", "◈"),
        ("preprocessing", "Preprocessing", "⚙"),
        ("eda", "Eksplorasi Data", "▥"),
        ("calculation", "Perhitungan SAW", "∑"),
        ("results", "Hasil Ranking", "☷"),
    ]

    def __init__(self, root):
        self.root = root
        self.root.title("SIP-BANSOS | Sistem Pendukung Keputusan Bantuan Sosial")
        self.root.geometry("1400x900")
        self.root.minsize(1100, 720)
        self.root.configure(bg=BG)
        setup_style(root)
        self.state = AppState()
        self.state.restore_config(load_config())
        self.current_page = "dashboard"
        self.page_container = None
        self.nav_buttons = {}
        stored_df, stored_source = load_alternatives()
        if stored_df is not None and not stored_df.empty:
            self.state.alternatives = stored_df
            self.state.source_name = stored_source or "Data tersimpan"
        else:
            self._load_demo()
            self._persist_dataset()
        self._build_shell()
        self.show_page("dashboard")

    def _load_demo(self):
        demo_path = APP_DIR / "data" / "contoh_calon_penerima.csv"
        try:
            source = pd.read_csv(demo_path)
            mapping = {
                "id": "Kode Warga", "nama": "Nama Warga", "umur": "Usia",
                "pekerjaan": "Mata Pencaharian", "status_perkawinan": "Status Kawin",
                "pendapatan": "Penghasilan Bulanan", "desil": "Desil Kesejahteraan",
                "kondisi_rumah": "Keadaan Rumah", "jumlah_tanggungan": "Beban Keluarga",
                "pendidikan": "Pendidikan Terakhir", "aset": "Kepemilikan Aset", "disabilitas": "Difabel",
            }
            self.state.alternatives = build_canonical_dataframe(source, mapping)
            self.state.source_name = "contoh_calon_penerima.csv (data dummy)"
        except Exception as exc:
            self.state.last_error = str(exc)

    def _build_shell(self):
        shell = tk.Frame(self.root, bg=BG)
        shell.pack(fill="both", expand=True)
        sidebar = tk.Frame(shell, bg=NAVY, width=235)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        brand = tk.Frame(sidebar, bg=NAVY, padx=20, pady=22)
        brand.pack(fill="x")
        tk.Label(brand, text="SIP", bg=NAVY, fg="#93C5FD", font=("Segoe UI", 23, "bold")).pack(anchor="w")
        tk.Label(brand, text="BANTUAN SOSIAL", bg=NAVY, fg=WHITE, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(brand, text="Sistem Pendukung Keputusan", bg=NAVY, fg="#B7C7DB", font=("Segoe UI", 8)).pack(anchor="w", pady=(4, 0))
        tk.Frame(sidebar, bg="#294260", height=1).pack(fill="x", padx=16, pady=(2, 12))

        tk.Label(sidebar, text="MENU UTAMA", bg=NAVY, fg="#8EA4BF", font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=20, pady=(6, 8))
        for key, label, icon in self.NAV_ITEMS:
            btn = tk.Button(sidebar, text=f"  {icon}    {label}", anchor="w", relief="flat", bd=0,
                            bg=NAVY, fg="#D9E4F1", activebackground="#25466B", activeforeground=WHITE,
                            font=("Segoe UI", 9), padx=16, pady=12,
                            command=lambda k=key: self.show_page(k))
            btn.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[key] = btn
        spacer = tk.Frame(sidebar, bg=NAVY)
        spacer.pack(fill="both", expand=True)
        tk.Frame(sidebar, bg="#294260", height=1).pack(fill="x", padx=16, pady=10)
        tk.Label(sidebar, text="Mode demonstrasi\nData dummy dapat diganti kapan saja", bg=NAVY,
                 fg="#9FB1C8", font=("Segoe UI", 8), justify="left").pack(anchor="w", padx=20, pady=(0, 18))

        main = tk.Frame(shell, bg=BG)
        main.pack(side="left", fill="both", expand=True)
        topbar = tk.Frame(main, bg=WHITE, height=62, highlightbackground=BORDER, highlightthickness=1)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)
        tk.Label(topbar, text="Sistem Pendukung Keputusan Penerima Bantuan Sosial", bg=WHITE,
                 fg=NAVY, font=("Segoe UI", 10, "bold")).pack(side="left", padx=24)
        self.source_label = tk.Label(topbar, text="Data aktif: -", bg=WHITE, fg=MUTED, font=("Segoe UI", 8))
        self.source_label.pack(side="right", padx=20)
        content_wrap = tk.Frame(main, bg=BG, padx=26, pady=22)
        content_wrap.pack(fill="both", expand=True)
        self.page_container = content_wrap

    def show_page(self, page_key):
        self.current_page = page_key
        for key, btn in self.nav_buttons.items():
            active = key == page_key
            btn.configure(bg="#25466B" if active else NAVY,
                          fg=WHITE if active else "#D9E4F1",
                          font=("Segoe UI", 9, "bold" if active else "normal"))
        for child in self.page_container.winfo_children():
            child.destroy()
        self.source_label.configure(text=f"Data aktif: {self.state.source_name}")
        pages = {
            "dashboard": self._page_dashboard,
            "alternatives": self._page_alternatives,
            "criteria": self._page_criteria,
            "preprocessing": self._page_preprocessing,
            "eda": self._page_eda,
            "calculation": self._page_calculation,
            "results": self._page_results,
        }
        pages.get(page_key, self._page_dashboard)()

    def _header(self, title, subtitle):
        head = page_header(self.page_container, title, subtitle)
        head.pack(fill="x", pady=(0, 18))

    def _data_count(self):
        return len(self.state.alternatives)

    def _page_dashboard(self):
        self._header("Dashboard", "Ringkasan data calon penerima, status pengolahan, dan hasil rekomendasi prioritas.")
        row = tk.Frame(self.page_container, bg=BG)
        row.pack(fill="x", pady=(0, 16))
        usable = len(self.state.result) if not self.state.result.empty else 0
        total_criteria = len(CRITERIA)
        cards = [
            ("Total alternatif", self._data_count(), "Data calon penerima yang dimuat"),
            ("Kriteria penilaian", total_criteria, "Kriteria tetap dalam sistem"),
            ("Data terhitung", usable, "Baris lengkap pada hasil SAW"),
            ("Status bobot", "Aktif", "Bobot dapat diubah pada menu kriteria"),
        ]
        for i, (label, value, note) in enumerate(cards):
            card(row, label, value, note).grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            row.grid_columnconfigure(i, weight=1)

        middle = tk.Frame(self.page_container, bg=BG)
        middle.pack(fill="both", expand=True)
        left = tk.Frame(middle, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, padx=16, pady=14)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(left, text="Aktivitas pengolahan", bg=WHITE, fg=NAVY, font=("Segoe UI", 11, "bold")).pack(anchor="w")
        notes = [
            ("1", "Data alternatif", "Impor CSV atau Excel. Sistem akan meminta pemetaan kolom ke field tetap."),
            ("2", "Preprocessing", "Periksa nilai kosong dan kategori yang belum mempunyai skor."),
            ("3", "Analisis dan SAW", "Tinjau distribusi data, atur bobot, lalu jalankan perhitungan SAW."),
            ("4", "Hasil ranking", "Periksa urutan prioritas dan ekspor hasil untuk ditinjau."),
        ]
        for number, title, desc in notes:
            line = tk.Frame(left, bg=WHITE)
            line.pack(fill="x", pady=10)
            tk.Label(line, text=number, bg="#E8F0FE", fg=BLUE, font=("Segoe UI", 10, "bold"), width=3, height=2).pack(side="left", padx=(0, 10))
            body = tk.Frame(line, bg=WHITE)
            body.pack(side="left", fill="x", expand=True)
            tk.Label(body, text=title, bg=WHITE, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w")
            tk.Label(body, text=desc, bg=WHITE, fg=MUTED, font=("Segoe UI", 8), wraplength=500, justify="left").pack(anchor="w", pady=(2, 0))

        right = tk.Frame(middle, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, padx=16, pady=14, width=350)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        tk.Label(right, text="Aksi cepat", bg=WHITE, fg=NAVY, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 12))
        ttk.Button(right, text="＋  Impor data CSV / Excel", style="Primary.TButton", command=self.import_data).pack(fill="x", pady=5)
        ttk.Button(right, text="▤  Lihat data alternatif", style="Soft.TButton", command=lambda: self.show_page("alternatives")).pack(fill="x", pady=5)
        ttk.Button(right, text="∑  Jalankan perhitungan SAW", style="Soft.TButton", command=self.calculate_saw).pack(fill="x", pady=5)
        ttk.Button(right, text="☷  Lihat hasil ranking", style="Soft.TButton", command=lambda: self.show_page("results")).pack(fill="x", pady=5)
        tk.Frame(right, bg=BORDER, height=1).pack(fill="x", pady=16)
        tk.Label(right, text="Catatan penggunaan", bg=WHITE, fg=NAVY, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(right, text="Skor kategori pada dataset contoh adalah rubrik demonstrasi, bukan ketentuan resmi penerima bantuan. Periksa pedoman program dan verifikasi data sebelum mengambil keputusan.",
                 bg=WHITE, fg=MUTED, font=("Segoe UI", 8), wraplength=305, justify="left").pack(anchor="w", pady=(5, 0))

    def _page_alternatives(self):
        self._header("Data Alternatif", "Kelola data calon penerima. Struktur tabel aplikasi tetap sama meskipun header file sumber berbeda.")
        toolbar = tk.Frame(self.page_container, bg=BG)
        toolbar.pack(fill="x", pady=(0, 12))
        ttk.Button(toolbar, text="＋ Impor Data", style="Primary.TButton", command=self.import_data).pack(side="left", padx=(0, 7))
        ttk.Button(toolbar, text="Tambah Manual", style="Soft.TButton", command=self.add_alternative).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Ubah", style="Soft.TButton", command=self.edit_alternative).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Hapus", style="Danger.TButton", command=self.delete_alternative).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Muat Data Dummy", style="Soft.TButton", command=self.load_demo_data).pack(side="right", padx=6)
        ttk.Button(toolbar, text="Ekspor CSV", style="Soft.TButton", command=self.export_alternatives).pack(side="right")
        tk.Label(self.page_container, text=f"{self._data_count()} baris data  •  Sumber: {self.state.source_name}", bg=BG, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", pady=(0, 8))
        cols = ["id", "nama"] + [c.key for c in CRITERIA]
        heads = ["ID", "Nama"] + [c.label for c in CRITERIA]
        widths = [85, 160, 70, 125, 130, 110, 70, 120, 110, 100, 80, 90]
        table_frame, self.alt_tree = make_tree(self.page_container, cols, heads, widths, height=18)
        table_frame.pack(fill="both", expand=True)
        self._refresh_alternatives_tree()

    def _refresh_alternatives_tree(self):
        if not hasattr(self, "alt_tree"):
            return
        self.alt_tree.delete(*self.alt_tree.get_children())
        for _, row in self.state.alternatives.iterrows():
            values = [row.get("id", ""), row.get("nama", "")] + [row.get(c.key, "") for c in CRITERIA]
            self.alt_tree.insert("", "end", values=[self._display_value(v) for v in values])

    @staticmethod
    def _display_value(value):
        if pd.isna(value):
            return ""
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)

    def _selected_index(self):
        if not hasattr(self, "alt_tree"):
            return None
        selection = self.alt_tree.selection()
        if not selection:
            return None
        return self.alt_tree.index(selection[0])

    def add_alternative(self):
        def save(values):
            row = {key: values.get(key, "") for key in ["id", "nama"] + [c.key for c in CRITERIA]}
            self.state.alternatives = pd.concat([self.state.alternatives, pd.DataFrame([row])], ignore_index=True)
            self.state.result = pd.DataFrame()
            self._persist_dataset()
            self._persist_config()
            self.show_page("alternatives")
        AlternativeDialog(self.root, on_save=save)

    def edit_alternative(self):
        index = self._selected_index()
        if index is None:
            messagebox.showwarning("Pilih data", "Pilih satu baris data yang akan diubah.", parent=self.root)
            return
        values = self.state.alternatives.iloc[index].to_dict()
        def save(updated):
            for key, value in updated.items():
                self.state.alternatives.at[index, key] = value
            self.state.result = pd.DataFrame()
            self._persist_dataset()
            self.show_page("alternatives")
        AlternativeDialog(self.root, values=values, on_save=save)

    def delete_alternative(self):
        index = self._selected_index()
        if index is None:
            messagebox.showwarning("Pilih data", "Pilih satu baris data yang akan dihapus.", parent=self.root)
            return
        if messagebox.askyesno("Konfirmasi", "Hapus data alternatif yang dipilih?", parent=self.root):
            self.state.alternatives = self.state.alternatives.drop(self.state.alternatives.index[index]).reset_index(drop=True)
            self.state.result = pd.DataFrame()
            self._persist_dataset()
            self.show_page("alternatives")

    def export_alternatives(self):
        if self.state.alternatives.empty:
            messagebox.showwarning("Tidak ada data", "Belum ada data untuk diekspor.", parent=self.root)
            return
        path = filedialog.asksaveasfilename(parent=self.root, defaultextension=".csv", filetypes=[("CSV", "*.csv")], initialfile="data_alternatif.csv")
        if path:
            self.state.alternatives.to_csv(path, index=False, encoding="utf-8-sig")
            messagebox.showinfo("Berhasil", f"Data berhasil diekspor ke:\n{path}", parent=self.root)

    def _page_criteria(self):
        self._header(
            "Kriteria & Bobot",
            "Atur bobot dan tipe Benefit/Cost untuk 10 kriteria. Bobot akan dinormalisasi saat perhitungan apabila totalnya bukan 100."
        )

        panel = tk.Frame(
            self.page_container, bg=WHITE, padx=20, pady=18,
            highlightbackground=BORDER, highlightthickness=1
        )
        panel.pack(fill="both", expand=True)

        header = tk.Frame(panel, bg=WHITE)
        header.pack(fill="x", pady=(0, 14))
        tk.Label(
            header, text="Konfigurasi kriteria", bg=WHITE, fg=NAVY,
            font=("Segoe UI", 12, "bold")
        ).pack(side="left")
        ttk.Button(
            header, text="Atur Skor Kategori", style="Soft.TButton",
            command=self.open_category_scores
        ).pack(side="right")
        ttk.Button(
            header, text="Kembalikan Default",
            command=self.reset_criteria
        ).pack(side="right", padx=(0, 8))

        # Each row uses the same proportional column layout. This avoids the
        # previous grid where the first column expanded and centered its text.
        column_weights = (44, 18, 18, 20)
        table = tk.Frame(panel, bg=WHITE)
        table.pack(fill="x", expand=False)

        headings = ["Kriteria", "Bobot (%)", "Tipe", "Jenis data"]
        header_row = tk.Frame(table, bg="#EAF0F8")
        header_row.pack(fill="x", pady=(0, 3))
        for col, (title, weight) in enumerate(zip(headings, column_weights)):
            header_row.grid_columnconfigure(col, weight=weight, uniform="criteria_header")
            tk.Label(
                header_row, text=title, bg="#EAF0F8", fg=NAVY,
                font=("Segoe UI", 9, "bold"), padx=14, pady=12,
                anchor="w"
            ).grid(row=0, column=col, sticky="nsew", padx=(0, 1))

        self.weight_vars = {}
        self.type_vars = {}
        for row_index, criterion in enumerate(CRITERIA):
            row_bg = WHITE if row_index % 2 == 0 else "#F8FAFD"
            row = tk.Frame(table, bg=row_bg, highlightthickness=0)
            row.pack(fill="x")
            for col, weight in enumerate(column_weights):
                row.grid_columnconfigure(col, weight=weight, uniform="criteria_row")

            tk.Label(
                row, text=criterion.label, bg=row_bg, fg=TEXT,
                font=("Segoe UI", 9, "bold"), padx=14, pady=10,
                anchor="w"
            ).grid(row=0, column=0, sticky="nsew", padx=(0, 1))

            weight_var = tk.StringVar(
                value=str(self.state.weights.get(criterion.key, criterion.weight))
            )
            self.weight_vars[criterion.key] = weight_var
            weight_cell = tk.Frame(row, bg=row_bg, padx=12, pady=5)
            weight_cell.grid(row=0, column=1, sticky="nsew", padx=(0, 1))
            ttk.Entry(
                weight_cell, textvariable=weight_var, justify="center"
            ).pack(fill="x", expand=True)
            weight_var.trace_add("write", lambda *_: self._update_weight_total())

            type_var = tk.StringVar(
                value=self.state.types.get(criterion.key, criterion.kind)
            )
            self.type_vars[criterion.key] = type_var
            type_cell = tk.Frame(row, bg=row_bg, padx=12, pady=5)
            type_cell.grid(row=0, column=2, sticky="nsew", padx=(0, 1))
            ttk.Combobox(
                type_cell, textvariable=type_var,
                values=["benefit", "cost"], state="readonly"
            ).pack(fill="x", expand=True)

            tk.Label(
                row, text="Numerik" if criterion.numeric else "Kategori / teks",
                bg=row_bg, fg=MUTED, font=("Segoe UI", 9),
                padx=14, pady=10, anchor="w"
            ).grid(row=0, column=3, sticky="nsew")

            tk.Frame(table, bg=BORDER, height=1).pack(fill="x")

        footer = tk.Frame(panel, bg=WHITE)
        footer.pack(fill="x", pady=(14, 0))
        self.weight_total_label = tk.Label(
            footer, text="", bg=WHITE, fg=NAVY,
            font=("Segoe UI", 9, "bold")
        )
        self.weight_total_label.pack(side="left", padx=4)
        ttk.Button(
            footer, text="Simpan Konfigurasi", style="Primary.TButton",
            command=self.save_criteria
        ).pack(side="right")

        note = tk.Label(
            panel,
            text=("Catatan: skor kategori mengikuti data aktif. Skor demonstrasi harus "
                  "disesuaikan dengan pedoman yang sah sebelum analisis data nyata."),
            bg=WHITE, fg=MUTED, font=("Segoe UI", 8),
            wraplength=1050, justify="left", anchor="w"
        )
        note.pack(fill="x", pady=(12, 0))
        self._update_weight_total()

    def _update_weight_total(self):
        if not hasattr(self, "weight_vars"):
            return
        try:
            total = sum(float(v.get().replace(",", ".")) for v in self.weight_vars.values())
            self.weight_total_label.configure(text=f"Total bobot: {total:.2f}%")
        except ValueError:
            self.weight_total_label.configure(text="Total bobot: periksa nilai input")

    def save_criteria(self):
        try:
            weights = {key: float(var.get().replace(",", ".")) for key, var in self.weight_vars.items()}
        except ValueError:
            messagebox.showerror("Bobot tidak valid", "Semua bobot harus berupa angka.", parent=self.root)
            return
        if any(value < 0 for value in weights.values()) or sum(weights.values()) <= 0:
            messagebox.showerror("Bobot tidak valid", "Bobot tidak boleh negatif dan total harus lebih dari nol.", parent=self.root)
            return
        self.state.weights = weights
        self.state.types = {key: var.get() for key, var in self.type_vars.items()}
        self._persist_config()
        total = sum(weights.values())
        messagebox.showinfo("Tersimpan", f"Konfigurasi disimpan. Total bobot saat ini {total:.2f}% dan akan dinormalisasi saat dihitung.", parent=self.root)
        self.show_page("criteria")

    def reset_criteria(self):
        if messagebox.askyesno("Konfirmasi", "Kembalikan bobot dan tipe kriteria ke pengaturan awal?", parent=self.root):
            self.state.weights = DEFAULT_WEIGHTS.copy()
            self.state.types = DEFAULT_TYPES.copy()
            self._persist_config()
            self.show_page("criteria")

    def open_category_scores(self):
        if self.state.alternatives.empty:
            messagebox.showwarning("Belum ada data", "Impor data terlebih dahulu.", parent=self.root)
            return
        CategoryScoreDialog(self.root, self.state, self._persist_config)

    def _page_preprocessing(self):
        self._header("Data Preprocessing", "Periksa kelengkapan nilai dan skor kategori. Sistem tidak mengisi atau menebak nilai yang belum tersedia secara diam-diam.")
        toolbar = tk.Frame(self.page_container, bg=BG)
        toolbar.pack(fill="x", pady=(0, 12))
        ttk.Button(toolbar, text="Atur Skor Kategori", style="Primary.TButton", command=self.open_category_scores).pack(side="left")
        ttk.Button(toolbar, text="Impor Data Baru", style="Soft.TButton", command=self.import_data).pack(side="left", padx=8)
        scored = transform_to_scores(self.state.alternatives, self.state.category_scores) if not self.state.alternatives.empty else pd.DataFrame()
        rows = []
        for c in CRITERIA:
            if self.state.alternatives.empty:
                blank, unmapped = 0, 0
            else:
                raw = self.state.alternatives[c.key]
                blank_mask = raw.isna() | raw.astype(str).str.strip().eq("")
                blank = int(blank_mask.sum())
                unmapped = int((scored[c.key].isna() & ~blank_mask).sum())
            rows.append((c.label, blank, unmapped, len(self.state.alternatives)))
        cols = ["kriteria", "kosong", "belum", "total"]
        heads = ["Kriteria", "Nilai kosong", "Kategori belum dipetakan / tidak valid", "Total baris"]
        frame, tree = make_tree(self.page_container, cols, heads, [230, 130, 280, 110], height=14)
        frame.pack(fill="both", expand=True)
        for row in rows:
            tree.insert("", "end", values=row)
        note = tk.Label(self.page_container, text="Baris dengan nilai kosong atau kategori belum dipetakan tidak akan dimasukkan ke perhitungan SAW sampai data dilengkapi.",
                        bg=BG, fg=MUTED, font=("Segoe UI", 8), wraplength=900, justify="left")
        note.pack(anchor="w", pady=(12, 0))

    def _page_eda(self):
        self._header("Eksplorasi Data", "Statistik deskriptif dihitung dari nilai numerik hasil preprocessing, bukan langsung dari teks mentah.")
        if self.state.alternatives.empty:
            tk.Label(self.page_container, text="Belum ada data. Impor data pada menu Data Alternatif.", bg=BG, fg=MUTED).pack(anchor="w")
            return
        stats, scored = build_eda_summary(self.state.alternatives, self.state.category_scores)
        top = tk.Frame(self.page_container, bg=BG)
        top.pack(fill="both", expand=True)
        table_frame, tree = make_tree(top, ["kriteria", "terisi", "belum", "min", "mean", "max"],
                                      ["Kriteria", "Terisi", "Kosong / belum dipetakan", "Minimum", "Rata-rata", "Maksimum"],
                                      [200, 85, 190, 100, 110, 100], height=11)
        table_frame.pack(fill="x", expand=False)
        for _, row in stats.iterrows():
            vals = [row["Kriteria"], row["Terisi"], row["Kosong / belum dipetakan"]]
            vals += ["-" if pd.isna(row[k]) else f"{row[k]:.2f}" for k in ["Minimum", "Rata-rata", "Maksimum"]]
            tree.insert("", "end", values=vals)

        chart_panel = tk.Frame(top, bg=WHITE, padx=12, pady=10, highlightbackground=BORDER, highlightthickness=1)
        chart_panel.pack(fill="both", expand=True, pady=(12, 0))
        controls = tk.Frame(chart_panel, bg=WHITE)
        controls.pack(fill="x")
        tk.Label(controls, text="Lihat distribusi:", bg=WHITE, fg=NAVY, font=("Segoe UI", 9, "bold")).pack(side="left")
        chart_var = tk.StringVar(value=CRITERIA[0].label)
        ttk.Combobox(controls, textvariable=chart_var, values=[c.label for c in CRITERIA], state="readonly", width=24).pack(side="left", padx=8)
        chart_area = tk.Frame(chart_panel, bg=WHITE)
        chart_area.pack(fill="both", expand=True, pady=(8, 0))
        def draw_chart(*_):
            for child in chart_area.winfo_children():
                child.destroy()
            if not MATPLOTLIB_AVAILABLE:
                tk.Label(chart_area, text="Matplotlib belum terpasang. Jalankan pip install -r requirements.txt", bg=WHITE, fg=MUTED).pack(pady=24)
                return
            criterion = next(c for c in CRITERIA if c.label == chart_var.get())
            values = scored[criterion.key].dropna()
            fig = Figure(figsize=(7.3, 2.5), dpi=100, facecolor="white")
            ax = fig.add_subplot(111)
            ax.set_title(f"Distribusi skor: {criterion.label}", fontsize=10, loc="left", color="#142B4A")
            if values.empty:
                ax.text(0.5, 0.5, "Belum ada nilai yang dapat divisualisasikan", ha="center", va="center", transform=ax.transAxes)
                ax.set_axis_off()
            elif criterion.numeric:
                ax.hist(values, bins=min(10, max(4, values.nunique())), edgecolor="white")
                ax.set_xlabel("Nilai")
                ax.set_ylabel("Frekuensi")
                ax.grid(axis="y", alpha=0.2)
            else:
                raw_values = self.state.alternatives.loc[values.index, criterion.key].astype(str).value_counts().head(12)
                ax.bar(raw_values.index.astype(str), raw_values.values)
                ax.set_ylabel("Jumlah data")
                ax.tick_params(axis="x", labelrotation=25, labelsize=8)
                ax.grid(axis="y", alpha=0.2)
            fig.tight_layout()
            canvas = FigureCanvasTkAgg(fig, master=chart_area)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
        ttk.Button(controls, text="Tampilkan", style="Soft.TButton", command=draw_chart).pack(side="left")
        draw_chart()

    def _page_calculation(self):
        self._header("Perhitungan SAW", "Jalankan Simple Additive Weighting menggunakan 10 kriteria dan bobot aktif. Baris yang belum lengkap akan dikecualikan dan dilaporkan.")
        panel = tk.Frame(self.page_container, bg=WHITE, padx=22, pady=22, highlightbackground=BORDER, highlightthickness=1)
        panel.pack(fill="x")
        tk.Label(panel, text="Siap menjalankan perhitungan?", bg=WHITE, fg=NAVY, font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(panel, text="Sistem akan mengubah kategori menjadi skor numerik, melakukan normalisasi Benefit/Cost, mengalikan dengan bobot, kemudian menjumlahkan nilai preferensi setiap alternatif.",
                 bg=WHITE, fg=MUTED, font=("Segoe UI", 9), wraplength=900, justify="left").pack(anchor="w", pady=(7, 16))
        ttk.Button(panel, text="▶  Jalankan Perhitungan SAW", style="Primary.TButton", command=self.calculate_saw).pack(anchor="w")
        info = tk.Frame(self.page_container, bg=BG)
        info.pack(fill="x", pady=18)
        total_weight = sum(float(v) for v in self.state.weights.values())
        eligible = 0
        if not self.state.alternatives.empty:
            score = transform_to_scores(self.state.alternatives, self.state.category_scores)
            eligible = int(score[[c.key for c in CRITERIA]].notna().all(axis=1).sum())
        stats = [
            ("Alternatif dimuat", len(self.state.alternatives)),
            ("Alternatif dengan 10 nilai lengkap", eligible),
            ("Total bobot saat ini", f"{total_weight:.2f}%"),
        ]
        for i, (label, value) in enumerate(stats):
            card(info, label, value).grid(row=0, column=i, sticky="nsew", padx=(0, 10))
            info.grid_columnconfigure(i, weight=1)
        tk.Label(self.page_container, text="Rumus: Vᵢ = Σ (wⱼ × rᵢⱼ). Nilai Vᵢ yang lebih tinggi menunjukkan prioritas relatif lebih tinggi menurut kriteria dan bobot yang digunakan.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9), wraplength=900, justify="left").pack(anchor="w", pady=(5, 0))

    def calculate_saw(self):
        try:
            result, score_matrix = run_saw(self.state.alternatives, self.state.weights, self.state.types, self.state.category_scores)
        except Exception as exc:
            messagebox.showerror("Perhitungan belum dapat dilakukan", str(exc), parent=self.root)
            return
        self.state.result = result
        self.state.score_matrix = score_matrix
        excluded = len(self.state.alternatives) - len(result)
        messagebox.showinfo("Perhitungan selesai", f"SAW berhasil dihitung.\nData yang dihitung: {len(result)}\nData yang perlu dilengkapi / diperiksa: {excluded}\n\nHasil merupakan rekomendasi prioritas untuk diverifikasi, bukan keputusan otomatis penerima bantuan.", parent=self.root)
        self.show_page("results")

    def _page_results(self):
        self._header("Hasil Perangkingan SAW", "Urutan ini merupakan rekomendasi prioritas berdasarkan data, skor, bobot, dan tipe kriteria yang sedang aktif.")
        toolbar = tk.Frame(self.page_container, bg=BG)
        toolbar.pack(fill="x", pady=(0, 12))
        ttk.Button(toolbar, text="Hitung Ulang", style="Primary.TButton", command=self.calculate_saw).pack(side="left")
        ttk.Button(toolbar, text="Ekspor Hasil CSV", style="Soft.TButton", command=self.export_results).pack(side="left", padx=8)
        if self.state.result.empty:
            empty = tk.Frame(self.page_container, bg=WHITE, padx=24, pady=26, highlightbackground=BORDER, highlightthickness=1)
            empty.pack(fill="x")
            tk.Label(empty, text="Belum ada hasil perhitungan", bg=WHITE, fg=NAVY, font=("Segoe UI", 13, "bold")).pack(anchor="w")
            tk.Label(empty, text="Buka menu Perhitungan SAW lalu jalankan proses perhitungan untuk menghasilkan ranking.", bg=WHITE, fg=MUTED).pack(anchor="w", pady=(6, 0))
            return
        top = self.state.result.head(1).iloc[0]
        stats = tk.Frame(self.page_container, bg=BG)
        stats.pack(fill="x", pady=(0, 14))
        values = [("Jumlah terhitung", len(self.state.result)), ("Prioritas teratas", top["nama"]), ("Nilai tertinggi", f"{top['nilai_akhir']:.4f}")]
        for i, (label, value) in enumerate(values):
            card(stats, label, value).grid(row=0, column=i, sticky="nsew", padx=(0, 10))
            stats.grid_columnconfigure(i, weight=1)
        frame, tree = make_tree(self.page_container, ["peringkat", "id", "nama", "nilai_akhir", "status"],
                                ["Peringkat", "ID", "Nama Calon Penerima", "Nilai Preferensi", "Keterangan"],
                                [90, 120, 220, 140, 220], height=14)
        frame.pack(fill="both", expand=True)
        for _, row in self.state.result.iterrows():
            tree.insert("", "end", values=(row["peringkat"], row["id"], row["nama"], f"{row['nilai_akhir']:.6f}", row["status"]))
        excluded = max(0, len(self.state.alternatives) - len(self.state.result))
        tk.Label(self.page_container, text=f"{excluded} alternatif tidak dihitung karena terdapat nilai kosong, tidak valid, atau kategori yang belum dipetakan.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", pady=(10, 0))

    def export_results(self):
        if self.state.result.empty:
            messagebox.showwarning("Belum ada hasil", "Jalankan perhitungan SAW terlebih dahulu.", parent=self.root)
            return
        path = filedialog.asksaveasfilename(parent=self.root, defaultextension=".csv", filetypes=[("CSV", "*.csv")], initialfile="hasil_ranking_saw.csv")
        if path:
            self.state.result.to_csv(path, index=False, encoding="utf-8-sig")
            messagebox.showinfo("Berhasil", f"Hasil berhasil diekspor ke:\n{path}", parent=self.root)

    def import_data(self):
        path = filedialog.askopenfilename(parent=self.root, title="Pilih dataset calon penerima", filetypes=[("CSV dan Excel", "*.csv *.xlsx *.xls"), ("CSV", "*.csv"), ("Excel", "*.xlsx *.xls")])
        if not path:
            return
        try:
            if path.lower().endswith(".csv"):
                try:
                    source = pd.read_csv(path, encoding="utf-8-sig")
                except UnicodeDecodeError:
                    source = pd.read_csv(path, encoding="latin-1")
            else:
                source = pd.read_excel(path)
            if source.empty:
                raise ValueError("File tidak berisi baris data.")
            if len(source.columns) < len(CRITERIA):
                # Allow the mapping dialog to show, it will explain missing mappings.
                pass
            ImportMappingDialog(self.root, source, Path(path).name, self._complete_import)
        except Exception as exc:
            messagebox.showerror("Gagal membaca file", f"File tidak dapat dibaca.\n\nDetail: {exc}", parent=self.root)

    def _complete_import(self, source, mapping, filename):
        try:
            canonical = build_canonical_dataframe(source, mapping)
        except Exception as exc:
            messagebox.showerror("Impor gagal", str(exc), parent=self.root)
            return
        self.state.alternatives = canonical
        self.state.source_name = filename
        self.state.result = pd.DataFrame()
        self._persist_dataset()
        self.state.score_matrix = pd.DataFrame()
        self._persist_config()
        messagebox.showinfo("Data berhasil dimuat", f"{len(canonical)} baris berhasil diimpor.\n\nPeriksa menu Preprocessing untuk menemukan nilai kosong atau kategori yang perlu diberi skor.", parent=self.root)
        self.show_page("alternatives")

    def load_demo_data(self):
        if not messagebox.askyesno("Muat data dummy", "Ganti data aktif dengan dataset demonstrasi? Data aktif saat ini akan digantikan.", parent=self.root):
            return
        self._load_demo()
        self.state.result = pd.DataFrame()
        self._persist_dataset()
        self.show_page("alternatives")

    def _persist_dataset(self):
        try:
            save_alternatives(self.state.alternatives, self.state.source_name)
        except Exception as exc:
            self.state.last_error = str(exc)

    def _persist_config(self):
        try:
            save_config(self.state.serialize_config())
        except Exception as exc:
            self.state.last_error = str(exc)


def launch():
    root = tk.Tk()
    SPKApp(root)
    root.mainloop()
