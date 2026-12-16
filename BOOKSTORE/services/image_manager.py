from __future__ import annotations

import os
import time
from typing import TYPE_CHECKING, Dict, Optional, Tuple

try:
    from PIL import Image, ImageDraw, ImageOps
except ImportError:  # pragma: no cover - hanya terjadi di environment headless tanpa Pillow
    Image = None  # type: ignore[assignment]
    ImageDraw = None  # type: ignore[assignment]
    ImageOps = None  # type: ignore[assignment]

try:
    import customtkinter as ctk
except ImportError:  # pragma: no cover - hanya terjadi di environment headless tanpa CustomTkinter
    ctk = None  # type: ignore[assignment]

if TYPE_CHECKING:
    from PIL import Image as PILImage


class ImageManager:
    """Mengelola upload gambar lokal, resize proporsional Pillow, cache, dan fallback placeholder."""

    SUPPORTED_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp", ".bmp")

    def __init__(self, base_dir: Optional[str] = None) -> None:
        self._base_dir = base_dir or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self._products_dir = os.path.join(self._base_dir, "assets", "products")
        self._banners_dir = os.path.join(self._base_dir, "assets", "banners")
        os.makedirs(self._products_dir, exist_ok=True)
        os.makedirs(self._banners_dir, exist_ok=True)
        self._tk_cache: Dict[Tuple[str, int, int], ctk.CTkImage] = {}

    @property
    def products_dir(self) -> str:
        return self._products_dir

    def resolve_path(self, relative_or_abs_path: str) -> str:
        if not relative_or_abs_path:
            return ""
        if os.path.isabs(relative_or_abs_path):
            return relative_or_abs_path
        return os.path.join(self._base_dir, relative_or_abs_path.replace("/", os.sep))

    def save_uploaded_product_image(self, source_file_path: str) -> str:
        """Menyalin gambar yang dipilih pengguna ke assets/products/ dan mengembalikan path relatif."""
        if not source_file_path or not os.path.isfile(source_file_path):
            raise FileNotFoundError("File gambar sumber tidak ditemukan.")

        ext = os.path.splitext(source_file_path)[1].lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            raise ValueError("Format gambar harus PNG, JPG, JPEG, WEBP, atau BMP.")

        # Validasi file dapat dibaca oleh Pillow sebelum disalin
        with Image.open(source_file_path) as img:
            img.verify()

        timestamp = int(time.time() * 1000)
        safe_stem = "".join(
            ch if ch.isalnum() or ch in ("-", "_") else "_"
            for ch in os.path.splitext(os.path.basename(source_file_path))[0]
        )[:32]
        target_filename = f"upload_{safe_stem}_{timestamp}.png"
        target_abs = os.path.join(self._products_dir, target_filename)

        # Konversi ke PNG yang bersih dan optimal agar konsisten di semua OS
        with Image.open(source_file_path) as img:
            converted = img.convert("RGB")
            converted.thumbnail((900, 900), Image.Resampling.LANCZOS)
            converted.save(target_abs, format="PNG", optimize=True)

        return os.path.join("assets", "products", target_filename).replace("\\", "/")

    def load_pil_image(
        self,
        image_path: str,
        size: Tuple[int, int] = (240, 280),
        bg_color: Tuple[int, int, int] = (244, 246, 249),
    ) -> Image.Image:
        """Membaca gambar dari disk dengan proporsi terjaga atau membuat placeholder jika hilang."""
        resolved = self.resolve_path(image_path)
        if resolved and os.path.isfile(resolved):
            try:
                with Image.open(resolved) as src:
                    rgb = src.convert("RGB")
                    fitted = ImageOps.contain(rgb, size, Image.Resampling.LANCZOS)
                    canvas = Image.new("RGB", size, bg_color)
                    offset = ((size[0] - fitted.width) // 2, (size[1] - fitted.height) // 2)
                    canvas.paste(fitted, offset)
                    return canvas
            except Exception:
                pass
        return self._create_placeholder_image(size)

    def get_ctk_image(
        self,
        image_path: str,
        size: Tuple[int, int] = (200, 240),
        bg_color: Tuple[int, int, int] = (244, 246, 249),
    ) -> ctk.CTkImage:
        key = (image_path or "__placeholder__", size[0], size[1])
        if key not in self._tk_cache:
            pil_img = self.load_pil_image(image_path, size=size, bg_color=bg_color)
            self._tk_cache[key] = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=size)
        return self._tk_cache[key]

    def get_banner_ctk_image(self, size: Tuple[int, int] = (1180, 240)) -> ctk.CTkImage:
        banner_path = os.path.join("assets", "banners", "hero_banner.jpg")
        resolved = self.resolve_path(banner_path)
        key = (banner_path, size[0], size[1])
        if key not in self._tk_cache:
            if os.path.isfile(resolved):
                try:
                    with Image.open(resolved) as src:
                        fitted = ImageOps.fit(src.convert("RGB"), size, Image.Resampling.LANCZOS)
                        self._tk_cache[key] = ctk.CTkImage(light_image=fitted, dark_image=fitted, size=size)
                        return self._tk_cache[key]
                except Exception:
                    pass
            placeholder = self._create_placeholder_image(size, label="BOOKSTORE")
            self._tk_cache[key] = ctk.CTkImage(light_image=placeholder, dark_image=placeholder, size=size)
        return self._tk_cache[key]

    @staticmethod
    def _create_placeholder_image(
        size: Tuple[int, int], label: str = "Gambar Produk"
    ) -> Image.Image:
        w, h = size
        img = Image.new("RGB", (w, h), (236, 241, 247))
        draw = ImageDraw.Draw(img)
        pad_x = max(12, w // 6)
        pad_y = max(12, h // 6)
        draw.rectangle(
            [pad_x, pad_y, w - pad_x, h - pad_y],
            fill=(222, 230, 240),
            outline=(15, 41, 74),
            width=2,
        )
        draw.text((w // 2 - len(label) * 3, h // 2 - 6), label, fill=(15, 41, 74))
        return img
