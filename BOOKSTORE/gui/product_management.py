from __future__ import annotations

from tkinter import filedialog, messagebox
from typing import Callable, Optional
import customtkinter as ctk

from models.product import Product
from services.image_manager import ImageManager
from services.product_service import ProductService
from gui.theme import (
    AMBER,
    AMBER_HOVER,
    BG_CARD,
    BG_MUTED,
    BG_PAGE,
    BORDER_COLOR,
    DANGER_RED,
    FONT_FAMILY,
    NAVY,
    NAVY_DARK,
    SUCCESS_GREEN,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    format_rupiah,
)


class ProductManagementFrame(ctk.CTkFrame):
    """Halaman administrator untuk mengelola produk lengkap dengan upload & preview gambar lokal."""

    def __init__(
        self,
        master,
        product_service: ProductService,
        image_manager: ImageManager,
        on_data_changed: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color=BG_PAGE)
        self._product_service = product_service
        self._image_manager = image_manager
        self._on_data_changed = on_data_changed
        self._build_ui()
        self.refresh_table()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Header & Tombol Tambah
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))
        ctk.CTkLabel(
            top,
            text="Kelola Produk Toko",
            font=(FONT_FAMILY, 22, "bold"),
            text_color=TEXT_PRIMARY,
        ).pack(side="left")

        ctk.CTkButton(
            top,
            text="+ Tambah Produk Baru",
            height=38,
            fg_color=AMBER,
            hover_color=AMBER_HOVER,
            font=(FONT_FAMILY, 12, "bold"),
            command=lambda: self._open_product_modal(None),
        ).pack(side="right")

        # Bar Pencarian & Filter Kategori
        filter_bar = ctk.CTkFrame(
            self,
            fg_color=BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        filter_bar.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 12))

        self._search_entry = ctk.CTkEntry(
            filter_bar,
            placeholder_text="Cari nama produk, penulis/merek, atau ISBN...",
            width=340,
            height=34,
        )
        self._search_entry.pack(side="left", padx=(14, 8), pady=10)
        self._search_entry.bind("<Return>", lambda _e: self.refresh_table())

        categories = self._product_service.get_all_categories()
        self._cat_map = {"Semua Kategori": None}
        for c in categories:
            self._cat_map[c.name] = c.id

        self._cat_var = ctk.StringVar(value="Semua Kategori")
        ctk.CTkOptionMenu(
            filter_bar,
            values=list(self._cat_map.keys()),
            variable=self._cat_var,
            width=190,
            height=34,
            fg_color=BG_MUTED,
            text_color=TEXT_PRIMARY,
            button_color=NAVY,
            command=lambda _v: self.refresh_table(),
        ).pack(side="left", padx=6, pady=10)

        ctk.CTkButton(
            filter_bar,
            text="Cari Produk",
            width=100,
            height=34,
            fg_color=NAVY,
            hover_color=NAVY_DARK,
            font=(FONT_FAMILY, 12, "bold"),
            command=self.refresh_table,
        ).pack(side="left", padx=6, pady=10)

        # Wadah Tabel
        table_card = ctk.CTkFrame(
            self,
            fg_color=BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        table_card.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 20))
        table_card.grid_rowconfigure(1, weight=1)
        table_card.grid_columnconfigure(0, weight=1)

        # Header Kolom Tabel
        cols_bar = ctk.CTkFrame(table_card, fg_color=NAVY, corner_radius=8)
        cols_bar.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 4))
        headers = [
            ("ID", 52),
            ("Gambar", 70),
            ("Nama Produk", 260),
            ("Kategori", 145),
            ("Harga", 130),
            ("Stok", 70),
            ("Status", 110),
            ("Aksi", 150),
        ]
        for idx, (lbl, width) in enumerate(headers):
            ctk.CTkLabel(
                cols_bar,
                text=lbl,
                width=width,
                font=(FONT_FAMILY, 11, "bold"),
                text_color="#FFFFFF",
                anchor="w",
            ).grid(row=0, column=idx, padx=6, pady=8, sticky="w")

        self._table_scroll = ctk.CTkScrollableFrame(table_card, fg_color="transparent")
        self._table_scroll.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 10))
        self._table_scroll.grid_columnconfigure(0, weight=1)

    def refresh_table(self) -> None:
        for w in self._table_scroll.winfo_children():
            w.destroy()

        cat_id = self._cat_map.get(self._cat_var.get())
        products = self._product_service.list_products(
            search_query=self._search_entry.get(),
            category_id=cat_id,
            sort_by="terbaru",
        )

        if not products:
            ctk.CTkLabel(
                self._table_scroll,
                text="Tidak ada produk ditemukan.",
                font=(FONT_FAMILY, 13),
                text_color=TEXT_MUTED,
            ).pack(pady=40)
            return

        for idx, prod in enumerate(products):
            row = ctk.CTkFrame(
                self._table_scroll,
                fg_color=BG_PAGE if idx % 2 == 0 else BG_CARD,
                corner_radius=8,
            )
            row.grid(row=idx, column=0, sticky="ew", pady=3, padx=4)

            ctk.CTkLabel(row, text=f"#{prod.id}", width=52, anchor="w", font=(FONT_FAMILY, 11)).grid(
                row=0, column=0, padx=6, pady=8
            )

            thumb = self._image_manager.get_ctk_image(prod.image_path, size=(48, 56))
            ctk.CTkLabel(row, text="", image=thumb, width=70).grid(row=0, column=1, padx=6, pady=6)

            name_lbl = prod.name if len(prod.name) <= 34 else prod.name[:31] + "..."
            ctk.CTkLabel(
                row,
                text=f"{name_lbl}\n{prod.author_or_brand}",
                width=260,
                anchor="w",
                justify="left",
                font=(FONT_FAMILY, 11, "bold"),
                text_color=TEXT_PRIMARY,
            ).grid(row=0, column=2, padx=6, pady=6)

            ctk.CTkLabel(
                row, text=prod.category_name, width=145, anchor="w", font=(FONT_FAMILY, 11)
            ).grid(row=0, column=3, padx=6)

            price_str = format_rupiah(prod.discounted_price)
            if prod.discount_percent > 0:
                price_str += f" (-{prod.discount_percent}%)"
            ctk.CTkLabel(
                row,
                text=price_str,
                width=130,
                anchor="w",
                font=(FONT_FAMILY, 11, "bold"),
                text_color=NAVY,
            ).grid(row=0, column=4, padx=6)

            ctk.CTkLabel(
                row, text=str(prod.stock), width=70, anchor="w", font=(FONT_FAMILY, 11, "bold")
            ).grid(row=0, column=5, padx=6)

            st_color = SUCCESS_GREEN if prod.stock > 5 else (AMBER if prod.stock > 0 else DANGER_RED)
            ctk.CTkLabel(
                row,
                text=prod.stock_status_label,
                width=110,
                anchor="w",
                font=(FONT_FAMILY, 11, "bold"),
                text_color=st_color,
            ).grid(row=0, column=6, padx=6)

            act = ctk.CTkFrame(row, fg_color="transparent", width=150)
            act.grid(row=0, column=7, padx=6)
            ctk.CTkButton(
                act,
                text="Edit",
                width=62,
                height=28,
                fg_color=NAVY,
                hover_color=NAVY_DARK,
                font=(FONT_FAMILY, 11, "bold"),
                command=lambda p=prod: self._open_product_modal(p),
            ).pack(side="left", padx=(0, 6))

            ctk.CTkButton(
                act,
                text="Hapus",
                width=64,
                height=28,
                fg_color="#FEE2E2",
                hover_color="#FECACA",
                text_color=DANGER_RED,
                font=(FONT_FAMILY, 11, "bold"),
                command=lambda p=prod: self._delete_product(p),
            ).pack(side="left")

    def _delete_product(self, product: Product) -> None:
        confirm = messagebox.askyesno(
            "Konfirmasi Hapus Produk",
            f"Apakah Anda yakin ingin menghapus produk '{product.name}'?\n"
            "Riwayat transaksi yang sudah ada tetap terjaga.",
        )
        if not confirm:
            return
        self._product_service.delete_product(product.id)
        self.refresh_table()
        self._on_data_changed()
        messagebox.showinfo("Berhasil", f"Produk '{product.name}' berhasil dihapus.")

    def _open_product_modal(self, product: Optional[Product]) -> None:
        is_edit = product is not None
        modal = ctk.CTkToplevel(self)
        modal.title("Edit Produk" if is_edit else "Tambah Produk Baru")
        modal.geometry("760x680")
        modal.transient(self.winfo_toplevel())
        modal.grab_set()
        modal.configure(fg_color=BG_PAGE)

        scroll = ctk.CTkScrollableFrame(modal, fg_color=BG_CARD, corner_radius=12)
        scroll.pack(fill="both", expand=True, padx=18, pady=18)
        scroll.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            scroll,
            text="Edit Informasi Produk" if is_edit else "Tambah Produk Baru",
            font=(FONT_FAMILY, 18, "bold"),
            text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(14, 12))

        categories = self._product_service.get_all_categories()
        cat_name_to_obj = {c.name: c for c in categories}
        default_cat_name = product.category_name if is_edit and product.category_name in cat_name_to_obj else categories[0].name

        # Upload & Preview Gambar
        selected_source_file = {"path": ""}
        current_rel_image = {"path": product.image_path if is_edit else ""}

        img_panel = ctk.CTkFrame(scroll, fg_color=BG_MUTED, corner_radius=10)
        img_panel.grid(row=1, column=0, columnspan=2, sticky="ew", padx=16, pady=(0, 14))

        preview_label = ctk.CTkLabel(
            img_panel,
            text="",
            image=self._image_manager.get_ctk_image(current_rel_image["path"], size=(120, 145)),
        )
        preview_label.pack(side="left", padx=14, pady=12)

        img_info = ctk.CTkFrame(img_panel, fg_color="transparent")
        img_info.pack(side="left", fill="both", expand=True, padx=8, pady=12)
        path_lbl = ctk.CTkLabel(
            img_info,
            text=current_rel_image["path"] or "Belum ada gambar dipilih (akan memakai placeholder).",
            font=(FONT_FAMILY, 11),
            text_color=TEXT_SECONDARY,
            anchor="w",
            wraplength=420,
        )
        path_lbl.pack(anchor="w", pady=(6, 10))

        def choose_image() -> None:
            file_path = filedialog.askopenfilename(
                parent=modal,
                title="Pilih Gambar Produk",
                filetypes=[("Gambar Produk", "*.png *.jpg *.jpeg *.webp *.bmp")],
            )
            if not file_path:
                return
            try:
                # Preview langsung sebelum disimpan ke database
                pil_preview = self._image_manager.load_pil_image(file_path, size=(120, 145))
                tk_prev = ctk.CTkImage(light_image=pil_preview, dark_image=pil_preview, size=(120, 145))
                preview_label.configure(image=tk_prev)
                preview_label._preview_ref = tk_prev
                selected_source_file["path"] = file_path
                path_lbl.configure(text=f"File dipilih: {file_path}")
            except Exception as exc:
                messagebox.showerror("Gambar Tidak Valid", f"Gagal membaca gambar: {exc}", parent=modal)

        ctk.CTkButton(
            img_info,
            text="Unggah Gambar dari Komputer",
            height=34,
            fg_color=NAVY,
            hover_color=NAVY_DARK,
            font=(FONT_FAMILY, 12, "bold"),
            command=choose_image,
        ).pack(anchor="w")

        # Input fields
        def add_input(lbl: str, val: str, r: int, c: int, span: int = 1) -> ctk.CTkEntry:
            ctk.CTkLabel(scroll, text=lbl, font=(FONT_FAMILY, 11, "bold"), text_color=TEXT_PRIMARY).grid(
                row=r, column=c, columnspan=span, sticky="w", padx=16, pady=(6, 2)
            )
            e = ctk.CTkEntry(scroll, height=36, border_color=BORDER_COLOR)
            if val:
                e.insert(0, val)
            e.grid(row=r + 1, column=c, columnspan=span, sticky="ew", padx=16, pady=(0, 6))
            return e

        name_e = add_input("Nama Produk *", product.name if is_edit else "", 2, 0)

        ctk.CTkLabel(scroll, text="Kategori *", font=(FONT_FAMILY, 11, "bold"), text_color=TEXT_PRIMARY).grid(
            row=2, column=1, sticky="w", padx=16, pady=(6, 2)
        )
        cat_var = ctk.StringVar(value=default_cat_name)
        ctk.CTkOptionMenu(
            scroll,
            values=list(cat_name_to_obj.keys()),
            variable=cat_var,
            height=36,
            fg_color=BG_MUTED,
            text_color=TEXT_PRIMARY,
            button_color=NAVY,
        ).grid(row=3, column=1, sticky="ew", padx=16, pady=(0, 6))

        author_e = add_input(
            "Penulis / Merek *", product.author_or_brand if is_edit else "", 4, 0
        )
        price_e = add_input("Harga (Rp) *", str(product.price) if is_edit else "", 4, 1)
        disc_e = add_input("Diskon (%)", str(product.discount_percent) if is_edit else "0", 6, 0)
        stock_e = add_input("Stok *", str(product.stock) if is_edit else "10", 6, 1)

        ctk.CTkLabel(scroll, text="Deskripsi Produk *", font=(FONT_FAMILY, 11, "bold")).grid(
            row=8, column=0, columnspan=2, sticky="w", padx=16, pady=(6, 2)
        )
        desc_box = ctk.CTkTextbox(scroll, height=76, border_width=1, border_color=BORDER_COLOR)
        if is_edit:
            desc_box.insert("1.0", product.description)
        desc_box.grid(row=9, column=0, columnspan=2, sticky="ew", padx=16, pady=(0, 8))

        is_book_var = ctk.BooleanVar(value=product.is_book if is_edit else True)
        ctk.CTkCheckBox(
            scroll,
            text="Produk Kategori Buku (Tampilkan ISBN, Penerbit, Halaman, Format)",
            variable=is_book_var,
            font=(FONT_FAMILY, 11, "bold"),
        ).grid(row=10, column=0, columnspan=2, sticky="w", padx=16, pady=(4, 6))

        isbn_e = add_input("ISBN", product.isbn if is_edit else "", 11, 0)
        pub_e = add_input("Penerbit", product.publisher if is_edit else "", 11, 1)
        pages_e = add_input("Jumlah Halaman", str(product.pages) if is_edit and product.pages else "", 13, 0)
        format_e = add_input("Format (Hardcover/Softcover)", product.book_format if is_edit else "", 13, 1)
        dim_e = add_input("Ukuran", product.dimensions if is_edit else "", 15, 0)
        weight_e = add_input("Berat (gram)", str(product.weight_grams) if is_edit and product.weight_grams else "", 15, 1)

        def save_product() -> None:
            try:
                cat_obj = cat_name_to_obj[cat_var.get()]
                price_val = int(price_e.get().strip())
                disc_val = int(disc_e.get().strip() or "0")
                stock_val = int(stock_e.get().strip() or "0")
                pages_val = int(pages_e.get().strip() or "0")
                weight_val = int(weight_e.get().strip() or "0")
                desc_val = desc_box.get("1.0", "end").strip()
                if not desc_val:
                    raise ValueError("Deskripsi produk wajib diisi.")

                final_img_path = current_rel_image["path"]
                if selected_source_file["path"]:
                    final_img_path = self._image_manager.save_uploaded_product_image(
                        selected_source_file["path"]
                    )

                if is_edit:
                    self._product_service.update_product(
                        product_id=product.id,
                        name=name_e.get(),
                        category_id=cat_obj.id,
                        author_or_brand=author_e.get(),
                        description=desc_val,
                        price=price_val,
                        discount_percent=disc_val,
                        stock=stock_val,
                        image_path=final_img_path,
                        is_book=is_book_var.get(),
                        isbn=isbn_e.get(),
                        publisher=pub_e.get(),
                        pages=pages_val,
                        published_date=product.published_date or "2026-01-01",
                        dimensions=dim_e.get(),
                        weight_grams=weight_val,
                        book_format=format_e.get(),
                        is_featured=product.is_featured,
                    )
                else:
                    self._product_service.create_product(
                        name=name_e.get(),
                        category_id=cat_obj.id,
                        author_or_brand=author_e.get(),
                        description=desc_val,
                        price=price_val,
                        discount_percent=disc_val,
                        stock=stock_val,
                        image_path=final_img_path,
                        is_book=is_book_var.get(),
                        isbn=isbn_e.get(),
                        publisher=pub_e.get(),
                        pages=pages_val,
                        published_date="2026-12-01",
                        dimensions=dim_e.get(),
                        weight_grams=weight_val,
                        book_format=format_e.get(),
                    )

                self.refresh_table()
                self._on_data_changed()
                modal.destroy()
                messagebox.showinfo("Berhasil", "Data produk berhasil disimpan.")
            except ValueError as err:
                messagebox.showwarning("Validasi Input", str(err), parent=modal)
            except Exception as exc:
                messagebox.showerror("Kesalahan", f"Gagal menyimpan produk: {exc}", parent=modal)

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=17, column=0, columnspan=2, sticky="ew", padx=16, pady=(14, 16))
        ctk.CTkButton(
            btn_row,
            text="Simpan Produk",
            height=42,
            fg_color=NAVY,
            hover_color=NAVY_DARK,
            font=(FONT_FAMILY, 13, "bold"),
            command=save_product,
        ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(
            btn_row,
            text="Batal",
            height=42,
            fg_color=BG_MUTED,
            text_color=TEXT_PRIMARY,
            hover_color="#DCE3EC",
            command=modal.destroy,
        ).pack(side="left")
