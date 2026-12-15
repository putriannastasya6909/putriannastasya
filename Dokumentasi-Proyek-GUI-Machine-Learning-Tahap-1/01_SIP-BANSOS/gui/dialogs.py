import tkinter as tk
from tkinter import ttk, messagebox
from models.criteria import CRITERIA, OPTIONAL_ALIASES
from services.preprocessing import suggest_column_mapping
from services.saw import category_values


class ImportMappingDialog(tk.Toplevel):
    def __init__(self, parent, dataframe, filename, on_import):
        super().__init__(parent)
        self.title("Pemetaan Kolom Data")
        self.geometry("760x760")
        self.minsize(680, 620)
        self.configure(bg="#F4F7FB")
        self.transient(parent)
        self.grab_set()
        self.dataframe = dataframe
        self.filename = filename
        self.on_import = on_import
        self.variables = {}
        suggested = suggest_column_mapping(dataframe.columns)
        options = ["(Tidak digunakan)"] + [str(c) for c in dataframe.columns]

        outer = tk.Frame(self, bg="#F4F7FB", padx=24, pady=20)
        outer.pack(fill="both", expand=True)
        tk.Label(outer, text="Pemetaan Kolom", bg="#F4F7FB", fg="#142B4A",
                 font=("Segoe UI", 19, "bold")).pack(anchor="w")
        tk.Label(outer, text=f"File: {filename}\nCocokkan kolom pada file dengan 10 kriteria tetap aplikasi. Nama kolom file tidak akan mengubah tampilan aplikasi.",
                 bg="#F4F7FB", fg="#64748B", justify="left", wraplength=700,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(6, 16))

        panel = tk.Frame(outer, bg="white", padx=16, pady=12, highlightbackground="#E2E8F0", highlightthickness=1)
        panel.pack(fill="both", expand=True)
        canvas = tk.Canvas(panel, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(panel, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg="white")
        content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        tk.Label(content, text="Kolom aplikasi", bg="white", fg="#142B4A", font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", padx=6, pady=8)
        tk.Label(content, text="Kolom pada file", bg="white", fg="#142B4A", font=("Segoe UI", 9, "bold")).grid(row=0, column=1, sticky="w", padx=6, pady=8)

        rows = [("id", "ID alternatif (opsional)")] + [(c.key, c.label) for c in CRITERIA] + [("nama", "Nama calon penerima (opsional)")]
        for i, (key, label) in enumerate(rows, start=1):
            tk.Label(content, text=label, bg="white", fg="#334155", font=("Segoe UI", 9)).grid(row=i, column=0, sticky="w", padx=6, pady=6)
            default = suggested.get(key)
            variable = tk.StringVar(value=default if default else "(Tidak digunakan)")
            self.variables[key] = variable
            cb = ttk.Combobox(content, textvariable=variable, values=options, state="readonly", width=44)
            cb.grid(row=i, column=1, sticky="ew", padx=6, pady=5)
        content.grid_columnconfigure(1, weight=1)

        footer = tk.Frame(outer, bg="#F4F7FB")
        footer.pack(fill="x", pady=(14, 0))
        ttk.Button(footer, text="Batal", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(footer, text="Gunakan Data Ini", style="Primary.TButton", command=self._submit).pack(side="right")

    def _submit(self):
        mapping = {key: (None if var.get() == "(Tidak digunakan)" else var.get()) for key, var in self.variables.items()}
        missing = [c.label for c in CRITERIA if not mapping.get(c.key)]
        if missing:
            messagebox.showerror("Pemetaan belum lengkap", "Kolom berikut wajib dipetakan:\n- " + "\n- ".join(missing), parent=self)
            return
        if len([mapping[k] for k in mapping if mapping[k]]) != len(set(mapping[k] for k in mapping if mapping[k])):
            messagebox.showerror("Kolom ganda", "Satu kolom file tidak boleh dipakai untuk lebih dari satu field aplikasi.", parent=self)
            return
        self.on_import(self.dataframe, mapping, self.filename)
        self.destroy()


class CategoryScoreDialog(tk.Toplevel):
    CATEGORICAL = [c for c in CRITERIA if not c.numeric]

    def __init__(self, parent, state, on_save):
        super().__init__(parent)
        self.title("Pengaturan Skor Kategori")
        self.geometry("650x680")
        self.minsize(550, 520)
        self.configure(bg="#F4F7FB")
        self.transient(parent)
        self.grab_set()
        self.state = state
        self.on_save = on_save
        self.entries = {}
        outer = tk.Frame(self, bg="#F4F7FB", padx=22, pady=18)
        outer.pack(fill="both", expand=True)
        tk.Label(outer, text="Konversi Nilai Kategori", bg="#F4F7FB", fg="#142B4A", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(outer, text="Setiap kategori teks perlu diterjemahkan ke skor numerik agar dapat dihitung oleh SAW. Benefit: skor lebih tinggi lebih diprioritaskan. Cost: skor lebih rendah lebih diprioritaskan. Skor harus mengikuti pedoman penilaian yang disetujui.", 
                 bg="#F4F7FB", fg="#64748B", wraplength=600, justify="left").pack(anchor="w", pady=(5, 12))
        selector = tk.Frame(outer, bg="white", padx=12, pady=12)
        selector.pack(fill="x")
        self.criterion_var = tk.StringVar(value=self.CATEGORICAL[0].key)
        labels = {c.key: c.label for c in self.CATEGORICAL}
        ttk.Label(selector, text="Pilih kriteria:").pack(side="left")
        combo = ttk.Combobox(selector, textvariable=self.criterion_var, values=list(labels), state="readonly", width=25)
        combo.pack(side="left", padx=10)
        combo.bind("<<ComboboxSelected>>", lambda e: self._render_rows())
        self.criterion_labels = labels

        self.rows_panel = tk.Frame(outer, bg="white", padx=14, pady=12, highlightbackground="#E2E8F0", highlightthickness=1)
        self.rows_panel.pack(fill="both", expand=True, pady=12)
        self.canvas = tk.Canvas(self.rows_panel, bg="white", highlightthickness=0)
        self.scroll = ttk.Scrollbar(self.rows_panel, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg="white")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scroll.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scroll.pack(side="right", fill="y")
        self._render_rows()

        bottom = tk.Frame(outer, bg="#F4F7FB")
        bottom.pack(fill="x")
        ttk.Button(bottom, text="Tutup", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(bottom, text="Simpan Skor", style="Primary.TButton", command=self._save).pack(side="right")

    def _render_rows(self):
        for child in self.inner.winfo_children():
            child.destroy()
        self.entries.clear()
        key = self.criterion_var.get()
        if self.state.alternatives.empty:
            tk.Label(self.inner, text="Belum ada data yang diimpor.", bg="white", fg="#64748B").pack(anchor="w")
            return
        values = category_values(self.state.alternatives, key)
        tk.Label(self.inner, text="Nilai dari data", bg="white", fg="#142B4A", font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", padx=6, pady=7)
        tk.Label(self.inner, text="Skor numerik", bg="white", fg="#142B4A", font=("Segoe UI", 9, "bold")).grid(row=0, column=1, sticky="w", padx=6, pady=7)
        current = self.state.category_scores.get(key, {})
        for i, value in enumerate(values, start=1):
            tk.Label(self.inner, text=value, bg="white", fg="#334155", wraplength=330, justify="left").grid(row=i, column=0, sticky="w", padx=6, pady=5)
            entry = ttk.Entry(self.inner, width=16)
            if value in current:
                entry.insert(0, str(current[value]))
            else:
                match = next((v for k, v in current.items() if str(k).casefold() == value.casefold()), None)
                if match is not None:
                    entry.insert(0, str(match))
            entry.grid(row=i, column=1, sticky="w", padx=6, pady=5)
            self.entries[value] = entry
        self.inner.grid_columnconfigure(0, weight=1)

    def _save(self):
        key = self.criterion_var.get()
        new_mapping = {}
        for value, entry in self.entries.items():
            raw = entry.get().strip()
            if not raw:
                continue
            try:
                new_mapping[value] = float(raw.replace(",", "."))
            except ValueError:
                messagebox.showerror("Skor tidak valid", f"Skor untuk '{value}' harus berupa angka.", parent=self)
                return
        existing = self.state.category_scores.get(key, {}).copy()
        existing.update(new_mapping)
        self.state.category_scores[key] = existing
        self.on_save()
        messagebox.showinfo("Tersimpan", "Pengaturan skor kategori berhasil disimpan.", parent=self)


class AlternativeDialog(tk.Toplevel):
    def __init__(self, parent, values=None, on_save=None):
        super().__init__(parent)
        from models.criteria import CRITERIA
        self.title("Data Alternatif")
        self.geometry("600x740")
        self.minsize(520, 600)
        self.configure(bg="#F4F7FB")
        self.transient(parent)
        self.grab_set()
        self.on_save = on_save
        self.entries = {}
        outer = tk.Frame(self, bg="#F4F7FB", padx=22, pady=18)
        outer.pack(fill="both", expand=True)
        tk.Label(outer, text="Data Calon Penerima", bg="#F4F7FB", fg="#142B4A", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        form = tk.Frame(outer, bg="white", padx=16, pady=12)
        form.pack(fill="both", expand=True, pady=12)
        fields = [("id", "ID alternatif")] + [(c.key, c.label) for c in CRITERIA] + [("nama", "Nama calon penerima")]
        for i, (key, label) in enumerate(fields):
            tk.Label(form, text=label, bg="white", fg="#334155").grid(row=i, column=0, sticky="w", padx=6, pady=5)
            entry = ttk.Entry(form)
            entry.grid(row=i, column=1, sticky="ew", padx=6, pady=5)
            if values is not None and key in values:
                entry.insert(0, str(values[key]))
            self.entries[key] = entry
        form.grid_columnconfigure(1, weight=1)
        bottom = tk.Frame(outer, bg="#F4F7FB")
        bottom.pack(fill="x")
        ttk.Button(bottom, text="Batal", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(bottom, text="Simpan", style="Primary.TButton", command=self._save).pack(side="right")

    def _save(self):
        result = {key: entry.get().strip() for key, entry in self.entries.items()}
        if not result["nama"]:
            messagebox.showerror("Data belum lengkap", "Nama calon penerima wajib diisi.", parent=self)
            return
        if not result["id"]:
            result["id"] = "ALT-MANUAL"
        self.on_save(result)
        self.destroy()
