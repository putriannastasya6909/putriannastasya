from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from pathlib import Path

from .widgets import (BG, WHITE, NAVY, TEAL, MUTED, TEXT, BORDER, RED, card,
                      heading, field, create_tree, format_rupiah)
from services.cashier_service import CashierService
from services.receipt_service import ReceiptService
from services.barcode_service import BarcodeService
from services.excel_service import ExcelService

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = ImageTk = None


class BasePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        self.db = app.db
        self.base_dir = app.base_dir
        self.profile = self.db.get_setting("business_type", "UMKM")

    def page_heading(self, title, subtitle=None):
        heading(self, title, subtitle)


class DashboardPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.page_heading("Dashboard", "Ringkasan aktivitas toko dan kondisi persediaan.")
        summary = self.db.summary()
        stats = [
            ("Penjualan hari ini", format_rupiah(summary["today_revenue"]), "Total transaksi hari ini"),
            ("Transaksi hari ini", str(summary["today_sales"]), "Jumlah struk hari ini"),
            ("Produk aktif", str(summary["products"]), "Produk yang dapat dijual"),
            ("Stok menipis", str(summary["low_stock"]), "Produk dengan stok 5 atau kurang"),
        ]
        cards = tk.Frame(self, bg=BG)
        cards.pack(fill="x", pady=(0, 14))
        for i, (title, value, desc) in enumerate(stats):
            wrap, inner = card(cards, 14)
            wrap.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 7, 7 if i < 3 else 0))
            cards.grid_columnconfigure(i, weight=1)
            tk.Label(inner, text=title, bg=WHITE, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w")
            tk.Label(inner, text=value, bg=WHITE, fg=NAVY, font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=(7, 2))
            tk.Label(inner, text=desc, bg=WHITE, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w")

        if self.profile == "UMKM":
            chart_wrap, chart_inner = card(self, 14)
            chart_wrap.pack(fill="both", expand=True, pady=(0, 12))
            tk.Label(chart_inner, text="Grafik penjualan harian", bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 12, "bold")).pack(anchor="w")
            self._draw_chart(chart_inner)
        else:
            receipt_wrap, receipt_inner = card(self, 14)
            receipt_wrap.pack(fill="both", expand=True, pady=(0, 12))
            tk.Label(receipt_inner, text="Mode Supermarket / Swalayan", bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 13, "bold")).pack(anchor="w")
            tk.Label(receipt_inner,
                     text="Mode ini tidak menampilkan grafik penjualan. Fokus utama tersedia pada proses kasir, riwayat transaksi, dan struk pembayaran.",
                     bg=WHITE, fg=MUTED, wraplength=770, justify="left", font=("Segoe UI", 10)).pack(anchor="w", pady=(8, 14))
            ttk.Button(receipt_inner, text="Buka Halaman Kasir", style="Accent.TButton",
                       command=lambda: self.app.show_page("Kasir")).pack(anchor="w")

        recent_wrap, recent_inner = card(self, 12)
        recent_wrap.pack(fill="both", expand=True)
        tk.Label(recent_inner, text="Transaksi terbaru", bg=WHITE, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))
        container, tree = create_tree(recent_inner, ("invoice", "date", "cashier", "total"),
                                      ("No. Transaksi", "Tanggal", "Kasir", "Total"),
                                      (210, 180, 130, 140), height=4)
        container.pack(fill="both", expand=True)
        for sale in self.db.list_sales(limit=5):
            tree.insert("", "end", values=(sale["invoice_no"], sale["sale_date"][:19].replace("T", " "), sale["cashier_name"], format_rupiah(sale["total"])))

    def _draw_chart(self, parent):
        try:
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            rows = self.db.daily_sales(7)
            if not rows:
                tk.Label(parent, text="Belum ada transaksi penjualan. Grafik akan terisi setelah transaksi pertama.",
                         bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(24, 34))
                return
            labels = [r["day"][5:] for r in rows]
            values = [r["revenue"] for r in rows]
            fig = Figure(figsize=(7.6, 2.25), dpi=90, facecolor=WHITE)
            ax = fig.add_subplot(111)
            ax.set_facecolor(WHITE)
            ax.bar(labels, values, color="#0F766E", width=0.35)
            ax.set_xlim(-0.65, len(labels) - 0.35)
            ax.set_ylabel("Penjualan (Rp)", fontsize=8, color=MUTED)
            ax.tick_params(axis="both", labelsize=8, colors=MUTED)
            ax.spines[["top", "right", "left"]].set_visible(False)
            ax.spines["bottom"].set_color(BORDER)
            ax.grid(axis="y", alpha=0.15)
            ax.set_axisbelow(True)
            fig.tight_layout(pad=1.2)
            canvas = FigureCanvasTkAgg(fig, master=parent)
            canvas.draw()
            canvas_widget = canvas.get_tk_widget()
            canvas_widget.configure(highlightthickness=0, bd=0)
            canvas_widget.pack(fill="both", expand=True, pady=(6, 0))
        except Exception as exc:
            tk.Label(parent, text=f"Grafik belum dapat ditampilkan: {exc}", bg=WHITE, fg=MUTED).pack(anchor="w", pady=10)


class ProductsPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.selected_id = None
        self.barcode_photo = None
        self.sku = tk.StringVar()
        self.barcode = tk.StringVar()
        self.name = tk.StringVar()
        self.category = tk.StringVar(value="Umum")
        self.unit = tk.StringVar(value="pcs")
        self.price = tk.StringVar()
        self.stock = tk.StringVar()
        self.search = tk.StringVar()
        self.page_heading("Manajemen Produk", "Input dan kelola barang secara langsung. Tidak perlu mengunggah file produk.")
        self._build()
        self.refresh()

    def _build(self):
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", pady=(0, 12))
        form_wrap, form = card(top, 14)
        form_wrap.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(form, text="Form produk", bg=WHITE, fg=TEXT, font=("Segoe UI", 12, "bold")).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 12))
        entries = [
            ("SKU / Kode", self.sku), ("Barcode", self.barcode),
            ("Nama produk", self.name), ("Kategori", self.category),
            ("Satuan", self.unit), ("Harga (Rp)", self.price), ("Stok", self.stock),
        ]
        for idx, (label, var) in enumerate(entries):
            r, c = 1 + (idx // 2) * 2, (idx % 2) * 2
            tk.Label(form, text=label, bg=WHITE, fg=MUTED, font=("Segoe UI", 8, "bold")).grid(row=r, column=c, sticky="w", padx=(0, 8), pady=(0, 3))
            ttk.Entry(form, textvariable=var, width=23).grid(row=r+1, column=c, sticky="ew", padx=(0, 12), pady=(0, 9))
        for col in (0, 2):
            form.grid_columnconfigure(col, weight=1)
        buttons = tk.Frame(form, bg=WHITE)
        buttons.grid(row=9, column=0, columnspan=4, sticky="w", pady=(2, 0))
        ttk.Button(buttons, text="Simpan Produk", style="Accent.TButton", command=self.save).pack(side="left", padx=(0, 6))
        ttk.Button(buttons, text="Bersihkan", style="Secondary.TButton", command=self.clear_form).pack(side="left", padx=6)
        ttk.Button(buttons, text="Hapus", style="Danger.TButton", command=self.delete).pack(side="left", padx=6)
        ttk.Button(buttons, text="SKU Otomatis", style="Small.TButton", command=self.generate_sku).pack(side="left", padx=6)

        barcode_wrap, barcode_inner = card(top, 14)
        barcode_wrap.pack(side="right", fill="y")
        tk.Label(barcode_inner, text="Barcode produk", bg=WHITE, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.barcode_preview = tk.Label(barcode_inner, text="Pilih produk\nuntuk melihat barcode", bg=WHITE, fg=MUTED,
                                        width=29, height=7, justify="center")
        self.barcode_preview.pack(pady=10)
        ttk.Button(barcode_inner, text="Simpan PNG Barcode", style="Secondary.TButton", command=self.save_barcode).pack(fill="x")

        list_wrap, list_inner = card(self, 12)
        list_wrap.pack(fill="both", expand=True)
        bar = tk.Frame(list_inner, bg=WHITE)
        bar.pack(fill="x", pady=(0, 9))
        tk.Label(bar, text="Daftar produk", bg=WHITE, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(side="left")
        search = ttk.Entry(bar, textvariable=self.search, width=28)
        search.pack(side="right")
        tk.Label(bar, text="Cari produk", bg=WHITE, fg=MUTED, font=("Segoe UI", 8)).pack(side="right", padx=7)
        self.search.trace_add("write", lambda *_: self.refresh())
        container, self.tree = create_tree(list_inner,
            ("sku", "barcode", "name", "category", "price", "stock"),
            ("SKU", "Barcode", "Nama Produk", "Kategori", "Harga", "Stok"),
            (90, 110, 230, 120, 115, 65), height=9)
        container.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def generate_sku(self):
        products = self.db.list_products(include_inactive=True)
        existing = {p["sku"] for p in products}
        number = 1
        while f"BRG{number:03d}" in existing:
            number += 1
        sku = f"BRG{number:03d}"
        self.sku.set(sku)
        if not self.barcode.get().strip():
            self.barcode.set(sku)

    def refresh(self):
        if not hasattr(self, "tree"):
            return
        for item in self.tree.get_children():
            self.tree.delete(item)
        for product in self.db.list_products(self.search.get()):
            self.tree.insert("", "end", iid=str(product["id"]), values=(
                product["sku"], product["barcode"], product["name"], product["category"],
                format_rupiah(product["price"]), product["stock"]))

    def on_select(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        self.selected_id = int(selection[0])
        product = self.db.get_product(self.selected_id)
        if not product:
            return
        for var, key in [(self.sku, "sku"), (self.barcode, "barcode"), (self.name, "name"),
                         (self.category, "category"), (self.unit, "unit"), (self.price, "price"), (self.stock, "stock")]:
            var.set(str(product[key]))
        self.show_barcode(product["barcode"])

    def show_barcode(self, value):
        try:
            path = BarcodeService.create_png(value, self.base_dir / "assets" / "barcodes" / "preview.png")
            if Image and ImageTk:
                img = Image.open(path)
                img.thumbnail((280, 105))
                self.barcode_photo = ImageTk.PhotoImage(img)
                self.barcode_preview.configure(image=self.barcode_photo, text="")
        except Exception as exc:
            self.barcode_preview.configure(image="", text=str(exc)[:42])

    def save_barcode(self):
        value = self.barcode.get().strip() or self.sku.get().strip()
        if not value:
            messagebox.showwarning("Barcode", "Pilih atau isi barcode terlebih dahulu.", parent=self)
            return
        path = filedialog.asksaveasfilename(parent=self, title="Simpan barcode", defaultextension=".png",
                                            initialfile=f"barcode_{value}.png", filetypes=[("PNG", "*.png")])
        if path:
            try:
                BarcodeService.create_png(value, path)
                messagebox.showinfo("Barcode", f"Barcode disimpan di:\n{path}", parent=self)
            except Exception as exc:
                messagebox.showerror("Barcode", str(exc), parent=self)

    def save(self):
        sku = self.sku.get().strip().upper()
        barcode = self.barcode.get().strip().upper() or sku
        try:
            BarcodeService.normalize(barcode)
            product = {"sku": sku, "barcode": barcode, "name": self.name.get(), "category": self.category.get(),
                       "unit": self.unit.get(), "price": int(self.price.get()), "stock": int(self.stock.get())}
            self.selected_id = self.db.save_product(product, self.selected_id)
            self.refresh()
            self.show_barcode(barcode)
            messagebox.showinfo("Produk", "Data produk berhasil disimpan.", parent=self)
        except ValueError as exc:
            messagebox.showwarning("Periksa input", str(exc), parent=self)
        except Exception as exc:
            messagebox.showerror("Gagal menyimpan", f"Periksa SKU/barcode agar tidak duplikat.\n{exc}", parent=self)

    def delete(self):
        if not self.selected_id:
            messagebox.showwarning("Produk", "Pilih produk yang ingin dihapus.", parent=self)
            return
        if messagebox.askyesno("Konfirmasi", "Nonaktifkan produk yang dipilih? Riwayat transaksi tetap disimpan.", parent=self):
            self.db.delete_product(self.selected_id)
            self.clear_form()
            self.refresh()

    def clear_form(self):
        self.selected_id = None
        for var in (self.sku, self.barcode, self.name, self.price, self.stock):
            var.set("")
        self.category.set("Umum")
        self.unit.set("pcs")
        self.barcode_preview.configure(image="", text="Pilih produk\nuntuk melihat barcode")
        self.barcode_photo = None
        for item in self.tree.selection():
            self.tree.selection_remove(item)


class CashierPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.service = CashierService(self.db)
        self.search = tk.StringVar()
        self.scan_code = tk.StringVar()
        self.qty = tk.StringVar(value="1")
        self.discount = tk.StringVar(value="0")
        self.paid = tk.StringVar()
        self.subtotal_text = tk.StringVar(value=format_rupiah(0))
        self.total_text = tk.StringVar(value=format_rupiah(0))
        self.change_text = tk.StringVar(value=format_rupiah(0))
        self.page_heading("Kasir", "Pilih barang atau pindai barcode, lalu selesaikan pembayaran.")
        self._build()
        self.refresh_products()
        self.refresh_cart()

    def _build(self):
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)
        left_wrap, left = card(body, 12)
        left_wrap.pack(side="left", fill="both", expand=True, padx=(0, 9))
        right_wrap, right = card(body, 12)
        right_wrap.pack(side="right", fill="both", expand=True, padx=(9, 0))

        tk.Label(left, text="Pilih produk", bg=WHITE, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(anchor="w")
        scan_line = tk.Frame(left, bg=WHITE)
        scan_line.pack(fill="x", pady=(9, 7))
        scan_entry = ttk.Entry(scan_line, textvariable=self.scan_code)
        scan_entry.pack(side="left", fill="x", expand=True)
        scan_entry.insert(0, "")
        scan_entry.bind("<Return>", lambda _e: self.add_by_code())
        ttk.Button(scan_line, text="Pindai / Tambah", style="Accent.TButton", command=self.add_by_code).pack(side="left", padx=(7, 0))
        tk.Label(left, text="Masukkan SKU/barcode lalu tekan Enter (scanner USB biasanya mengirim Enter).",
                 bg=WHITE, fg=MUTED, font=("Segoe UI", 8), wraplength=360, justify="left").pack(anchor="w", pady=(0, 10))
        tk.Label(left, text="Cari nama / kategori produk", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 4))
        search_line = tk.Frame(left, bg=WHITE)
        search_line.pack(fill="x", pady=(0, 8))
        ttk.Entry(search_line, textvariable=self.search).pack(side="left", fill="x", expand=True)
        self.search.trace_add("write", lambda *_: self.refresh_products())
        qty_line = tk.Frame(left, bg=WHITE)
        qty_line.pack(fill="x", pady=(0, 8))
        tk.Label(qty_line, text="Jumlah", bg=WHITE, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left")
        ttk.Entry(qty_line, textvariable=self.qty, width=7).pack(side="left", padx=8)
        ttk.Button(qty_line, text="Tambah pilihan", style="Secondary.TButton", command=self.add_selected).pack(side="left")
        p_container, self.products_tree = create_tree(left, ("sku", "name", "price", "stock"),
            ("SKU", "Nama Produk", "Harga", "Stok"), (72, 175, 105, 48), height=12)
        p_container.pack(fill="both", expand=True)
        self.products_tree.bind("<Double-1>", lambda _e: self.add_selected())
        scan_entry.focus_set()

        tk.Label(right, text="Keranjang belanja", bg=WHITE, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(anchor="w")
        c_container, self.cart_tree = create_tree(right, ("name", "qty", "price", "subtotal"),
            ("Produk", "Qty", "Harga", "Subtotal"), (175, 45, 95, 105), height=13)
        c_container.pack(fill="both", expand=True, pady=(9, 8))
        controls = tk.Frame(right, bg=WHITE)
        controls.pack(fill="x", pady=(0, 7))
        ttk.Button(controls, text="Ubah Qty", style="Secondary.TButton", command=self.edit_qty).pack(side="left")
        ttk.Button(controls, text="Hapus Item", style="Danger.TButton", command=self.remove_item).pack(side="left", padx=6)
        ttk.Button(controls, text="Kosongkan", style="Secondary.TButton", command=self.clear_cart).pack(side="left")

        tk.Frame(right, bg=BORDER, height=1).pack(fill="x", pady=7)
        totals = tk.Frame(right, bg=WHITE)
        totals.pack(fill="x")
        self._total_row(totals, "Subtotal", self.subtotal_text, 0)
        tk.Label(totals, text="Diskon (Rp)", bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).grid(row=1, column=0, sticky="w", pady=4)
        discount_entry = ttk.Entry(totals, textvariable=self.discount, width=17)
        discount_entry.grid(row=1, column=1, sticky="e", pady=4)
        discount_entry.bind("<KeyRelease>", lambda _e: self.update_totals())
        self._total_row(totals, "Total bayar", self.total_text, 2, bold=True)
        tk.Label(totals, text="Uang dibayar (Rp)", bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).grid(row=3, column=0, sticky="w", pady=4)
        paid_entry = ttk.Entry(totals, textvariable=self.paid, width=17)
        paid_entry.grid(row=3, column=1, sticky="e", pady=4)
        paid_entry.bind("<KeyRelease>", lambda _e: self.update_totals())
        self._total_row(totals, "Kembalian", self.change_text, 4, bold=True)
        totals.grid_columnconfigure(0, weight=1)
        ttk.Button(right, text="PROSES PEMBAYARAN & CETAK STRUK", style="Accent.TButton",
                   command=self.checkout).pack(fill="x", pady=(12, 0))

    def _total_row(self, parent, title, variable, row, bold=False):
        font = ("Segoe UI", 10, "bold" if bold else "normal")
        tk.Label(parent, text=title, bg=WHITE, fg=TEXT, font=font).grid(row=row, column=0, sticky="w", pady=4)
        tk.Label(parent, textvariable=variable, bg=WHITE, fg=TEAL if bold else TEXT,
                 font=("Segoe UI", 11 if bold else 9, "bold")).grid(row=row, column=1, sticky="e", pady=4)

    def refresh_products(self):
        if not hasattr(self, "products_tree"):
            return
        for iid in self.products_tree.get_children():
            self.products_tree.delete(iid)
        for p in self.db.list_products(self.search.get()):
            self.products_tree.insert("", "end", iid=str(p["id"]), values=(p["sku"], p["name"], format_rupiah(p["price"]), p["stock"]))

    def add_by_code(self):
        code = self.scan_code.get().strip()
        if not code:
            return
        product = self.db.get_product_by_code(code)
        if not product:
            messagebox.showwarning("Produk tidak ditemukan", f"SKU/barcode '{code}' tidak ditemukan.", parent=self)
            self.scan_code.set("")
            return
        self._add_product(product)
        self.scan_code.set("")

    def add_selected(self):
        selection = self.products_tree.selection()
        if not selection:
            messagebox.showwarning("Pilih produk", "Pilih produk dari daftar atau pindai barcode.", parent=self)
            return
        product = self.db.get_product(int(selection[0]))
        if product:
            self._add_product(product)

    def _add_product(self, product):
        try:
            qty = int(self.qty.get() or "1")
            self.service.add_product(product, qty)
            self.refresh_cart()
            self.update_totals()
        except ValueError as exc:
            messagebox.showwarning("Tidak dapat menambahkan", str(exc), parent=self)

    def refresh_cart(self):
        if not hasattr(self, "cart_tree"):
            return
        for iid in self.cart_tree.get_children():
            self.cart_tree.delete(iid)
        for item in self.service.items:
            self.cart_tree.insert("", "end", iid=str(item["product_id"]), values=(
                item["name"], item["qty"], format_rupiah(item["unit_price"]),
                format_rupiah(item["qty"] * item["unit_price"])))
        self.update_totals()

    def update_totals(self):
        subtotal = self.service.subtotal
        try:
            discount = max(0, int(self.discount.get() or "0"))
            paid = max(0, int(self.paid.get() or "0"))
        except ValueError:
            discount, paid = 0, 0
        total = max(0, subtotal - min(discount, subtotal))
        self.subtotal_text.set(format_rupiah(subtotal))
        self.total_text.set(format_rupiah(total))
        self.change_text.set(format_rupiah(max(0, paid - total)))

    def remove_item(self):
        selection = self.cart_tree.selection()
        if not selection:
            messagebox.showwarning("Keranjang", "Pilih item yang ingin dihapus.", parent=self)
            return
        self.service.remove_product(int(selection[0]))
        self.refresh_cart()

    def edit_qty(self):
        selection = self.cart_tree.selection()
        if not selection:
            messagebox.showwarning("Keranjang", "Pilih item yang ingin diubah.", parent=self)
            return
        product_id = int(selection[0])
        item = next(x for x in self.service.items if x["product_id"] == product_id)
        qty = simpledialog.askinteger("Ubah jumlah", f"Jumlah {item['name']}:", initialvalue=item["qty"], minvalue=1, parent=self)
        if qty is not None:
            try:
                self.service.set_quantity(product_id, qty)
                self.refresh_cart()
            except ValueError as exc:
                messagebox.showwarning("Jumlah tidak valid", str(exc), parent=self)

    def clear_cart(self):
        if self.service.items and not messagebox.askyesno("Kosongkan keranjang", "Hapus semua barang dari keranjang?", parent=self):
            return
        self.service.clear()
        self.discount.set("0")
        self.paid.set("")
        self.refresh_cart()

    def checkout(self):
        if not self.service.items:
            messagebox.showwarning("Keranjang kosong", "Tambahkan barang sebelum memproses pembayaran.", parent=self)
            return
        try:
            discount = int(self.discount.get() or "0")
            paid = int(self.paid.get() or "0")
            sale = self.db.checkout(self.service.items, self.app.current_user, discount, paid)
            store_name = self.db.get_setting("store_name", "TOKO ANDA")
            text = ReceiptService.build_text(sale, store_name, self.profile)
            path = ReceiptService.save(text, sale["invoice_no"], self.base_dir / "receipts")
            self.service.clear()
            self.discount.set("0")
            self.paid.set("")
            self.refresh_cart()
            self.refresh_products()
            self.show_receipt(text, path)
        except ValueError as exc:
            messagebox.showwarning("Pembayaran belum dapat diproses", str(exc), parent=self)
        except Exception as exc:
            messagebox.showerror("Transaksi gagal", f"Terjadi kesalahan saat menyimpan transaksi.\n{exc}", parent=self)

    def show_receipt(self, text, path):
        win = tk.Toplevel(self)
        win.title("Struk Pembayaran")
        win.geometry("520x650")
        win.configure(bg=BG)
        tk.Label(win, text="Transaksi berhasil", bg=BG, fg=TEAL, font=("Segoe UI", 15, "bold")).pack(pady=(14, 7))
        box = tk.Frame(win, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        box.pack(fill="both", expand=True, padx=18, pady=8)
        text_widget = tk.Text(box, font=("Consolas", 9), wrap="none", bg=WHITE, fg=TEXT, bd=0, padx=14, pady=14)
        text_widget.pack(fill="both", expand=True)
        text_widget.insert("1.0", text)
        text_widget.configure(state="disabled")
        actions = tk.Frame(win, bg=BG)
        actions.pack(fill="x", padx=18, pady=(0, 15))
        ttk.Button(actions, text="Simpan Struk", style="Secondary.TButton", command=lambda: self._save_receipt_as(text)).pack(side="left")
        ttk.Button(actions, text="Cetak", style="Accent.TButton", command=lambda: self._print_file(path)).pack(side="left", padx=8)
        ttk.Button(actions, text="Buka File", style="Secondary.TButton", command=lambda: self._open_file(path)).pack(side="left", padx=8)
        ttk.Button(actions, text="Tutup", style="Secondary.TButton", command=win.destroy).pack(side="right")

    def _save_receipt_as(self, text):
        path = filedialog.asksaveasfilename(parent=self, title="Simpan struk", defaultextension=".txt",
                                            filetypes=[("Text file", "*.txt")], initialfile="struk_kasir.txt")
        if path:
            Path(path).write_text(text, encoding="utf-8")
            messagebox.showinfo("Struk", "Struk berhasil disimpan.", parent=self)

    @staticmethod
    def _print_file(path):
        try:
            if sys.platform.startswith("win"):
                os.startfile(str(path), "print")
            elif shutil.which("lp"):
                subprocess.Popen(["lp", str(path)])
            else:
                CashierPage._open_file(path)
                messagebox.showinfo("Cetak struk", "File struk dibuka. Gunakan perintah Print/Cetak pada aplikasi yang terbuka.")
        except Exception as exc:
            messagebox.showerror("Cetak struk", f"Tidak dapat mengirim struk ke printer.\n{exc}")

    @staticmethod
    def _open_file(path):
        try:
            if sys.platform.startswith("win"):
                os.startfile(str(path))
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
        except Exception as exc:
            messagebox.showerror("Buka struk", f"Tidak dapat membuka file otomatis.\n{exc}")


class TransactionsPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.page_heading("Riwayat Transaksi", "Lihat transaksi tersimpan dan buka kembali struk pembayaran.")
        wrap, inner = card(self, 14)
        wrap.pack(fill="both", expand=True)
        bar = tk.Frame(inner, bg=WHITE)
        bar.pack(fill="x", pady=(0, 10))
        tk.Label(bar, text="Daftar transaksi", bg=WHITE, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(side="left")
        ttk.Button(bar, text="Lihat Struk", style="Accent.TButton", command=self.view_receipt).pack(side="right")
        if self.profile == "UMKM":
            ttk.Button(bar, text="Ekspor Excel", style="Secondary.TButton", command=self.export_excel).pack(side="right", padx=7)
        container, self.tree = create_tree(inner,
            ("invoice", "date", "cashier", "items", "subtotal", "discount", "total", "paid", "change"),
            ("No. Transaksi", "Tanggal", "Kasir", "Qty", "Subtotal", "Diskon", "Total", "Dibayar", "Kembalian"),
            (180, 145, 90, 45, 95, 85, 95, 95, 95), height=16)
        container.pack(fill="both", expand=True)
        self.refresh()
        self.tree.bind("<Double-1>", lambda _e: self.view_receipt())

    def refresh(self):
        for iid in self.tree.get_children():
            self.tree.delete(iid)
        for s in self.db.list_sales(limit=1000):
            self.tree.insert("", "end", iid=str(s["id"]), values=(s["invoice_no"], s["sale_date"][:19].replace("T", " "),
                s["cashier_name"], s["item_count"], format_rupiah(s["subtotal"]), format_rupiah(s["discount"]),
                format_rupiah(s["total"]), format_rupiah(s["paid"]), format_rupiah(s["change_amount"])))

    def view_receipt(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Riwayat", "Pilih transaksi terlebih dahulu.", parent=self)
            return
        sale = self.db.get_sale(int(selection[0]))
        if not sale:
            return
        text = ReceiptService.build_text(sale, self.db.get_setting("store_name", "TOKO ANDA"), self.profile)
        win = tk.Toplevel(self)
        win.title(f"Struk {sale['invoice_no']}")
        win.geometry("500x610")
        txt = tk.Text(win, font=("Consolas", 9), wrap="none", padx=14, pady=14)
        txt.pack(fill="both", expand=True, padx=12, pady=12)
        txt.insert("1.0", text)
        txt.configure(state="disabled")
        ttk.Button(win, text="Simpan Struk", style="Accent.TButton",
                   command=lambda: self.save_receipt(text)).pack(pady=(0, 12))

    def save_receipt(self, text):
        path = filedialog.asksaveasfilename(parent=self, title="Simpan struk", defaultextension=".txt",
                                            filetypes=[("Text file", "*.txt")], initialfile="struk_transaksi.txt")
        if path:
            Path(path).write_text(text, encoding="utf-8")
            messagebox.showinfo("Struk", "Struk berhasil disimpan.", parent=self)

    def export_excel(self):
        path = filedialog.asksaveasfilename(parent=self, title="Ekspor laporan Excel", defaultextension=".xlsx",
                                            initialfile="laporan_penjualan.xlsx", filetypes=[("Excel Workbook", "*.xlsx")])
        if not path:
            return
        try:
            ExcelService.export_sales(self.db, path)
            messagebox.showinfo("Ekspor berhasil", f"Laporan Excel disimpan di:\n{path}", parent=self)
        except Exception as exc:
            messagebox.showerror("Ekspor gagal", str(exc), parent=self)


class SettingsPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.store_name = tk.StringVar(value=self.db.get_setting("store_name", "TOKO ANDA"))
        self.logo_path = self.db.get_setting("logo_path", "")
        self.new_password = tk.StringVar()
        self.page_heading("Pengaturan", "Atur identitas toko, logo, dan keamanan akun.")
        self._build()

    def _build(self):
        wrap, inner = card(self, 18)
        wrap.pack(anchor="nw", fill="x", padx=(0, 300))
        tk.Label(inner, text="Identitas toko", bg=WHITE, fg=TEXT, font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 12))
        tk.Label(inner, text="Nama toko / usaha", bg=WHITE, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        ttk.Entry(inner, textvariable=self.store_name, width=48).pack(anchor="w", fill="x", pady=(5, 12))
        tk.Label(inner, text=f"Profil aplikasi: {self.profile}", bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 10))
        logo_line = tk.Frame(inner, bg=WHITE)
        logo_line.pack(fill="x", pady=(0, 14))
        self.logo_label = tk.Label(logo_line, text="Logo belum dipilih", bg="#F6F8FB", fg=MUTED, width=24, height=5)
        self.logo_label.pack(side="left", padx=(0, 12))
        ttk.Button(logo_line, text="Pilih Logo", style="Secondary.TButton", command=self.choose_logo).pack(side="left")
        ttk.Button(inner, text="Simpan Identitas", style="Accent.TButton", command=self.save_profile).pack(anchor="w")

        pass_wrap, pass_inner = card(self, 18)
        pass_wrap.pack(anchor="nw", fill="x", padx=(0, 300), pady=14)
        tk.Label(pass_inner, text="Ubah kata sandi", bg=WHITE, fg=TEXT, font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 10))
        tk.Label(pass_inner, text="Kata sandi baru (minimal 6 karakter)", bg=WHITE, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        ttk.Entry(pass_inner, textvariable=self.new_password, show="•", width=35).pack(anchor="w", pady=(5, 12))
        ttk.Button(pass_inner, text="Ganti Kata Sandi", style="Secondary.TButton", command=self.change_password).pack(anchor="w")
        self._show_logo_preview()

    def choose_logo(self):
        path = filedialog.askopenfilename(parent=self, title="Pilih logo toko", filetypes=[("Gambar", "*.png *.jpg *.jpeg *.gif")])
        if not path:
            return
        suffix = Path(path).suffix.lower()
        destination = self.base_dir / "assets" / f"store_logo{suffix}"
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
        self.logo_path = str(destination)
        self._show_logo_preview()

    def _show_logo_preview(self):
        if not hasattr(self, "logo_label") or not self.logo_path or not Image:
            return
        try:
            img = Image.open(self.logo_path).convert("RGBA")
            img.thumbnail((150, 90))
            self.logo_photo = ImageTk.PhotoImage(img)
            self.logo_label.configure(image=self.logo_photo, text="")
        except Exception:
            self.logo_label.configure(image="", text="Logo tidak dapat dibuka")

    def save_profile(self):
        if not self.store_name.get().strip():
            messagebox.showwarning("Pengaturan", "Nama toko harus diisi.", parent=self)
            return
        self.db.update_store_profile(self.store_name.get(), self.logo_path)
        self.app.refresh_header()
        messagebox.showinfo("Pengaturan", "Identitas toko berhasil diperbarui.", parent=self)

    def change_password(self):
        try:
            self.db.change_password(self.app.current_user["id"], self.new_password.get())
            self.new_password.set("")
            messagebox.showinfo("Keamanan", "Kata sandi berhasil diubah.", parent=self)
        except ValueError as exc:
            messagebox.showwarning("Keamanan", str(exc), parent=self)
