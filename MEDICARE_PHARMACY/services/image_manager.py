import shutil
from pathlib import Path
from typing import Any, Tuple

try:
    import customtkinter as ctk
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    ctk = None  # type: ignore
    Image = None  # type: ignore
    ImageDraw = None  # type: ignore


class ImageManager:
    """Mengelola pemuatan gambar produk dengan Pillow dan penyimpanan gambar lokal."""

    def __init__(self, base_dir: Path | None = None) -> None:
        self._base_dir = base_dir or Path(__file__).resolve().parent.parent
        self._images_dir = self._base_dir / "assets" / "images"
        self._images_dir.mkdir(parents=True, exist_ok=True)

    def load_ctk_image(
        self, relative_or_abs_path: str, size: Tuple[int, int] = (140, 105)
    ) -> Any:
        path = Path(relative_or_abs_path)
        if not path.is_absolute():
            path = self._base_dir / path

        if path.exists():
            try:
                img = Image.open(path).convert("RGBA")
                img.thumbnail(size, Image.Resampling.LANCZOS)
                canvas = Image.new("RGBA", size, (248, 249, 252, 255))
                offset = ((size[0] - img.width) // 2, (size[1] - img.height) // 2)
                canvas.paste(img, offset, img)
                return ctk.CTkImage(light_image=canvas, dark_image=canvas, size=size)
            except Exception:
                pass

        # Fallback placeholder image generated with Pillow
        placeholder = Image.new("RGBA", size, (252, 228, 236, 255))
        draw = ImageDraw.Draw(placeholder)
        cx, cy = size[0] // 2, size[1] // 2
        draw.rectangle([cx - 6, cy - 18, cx + 6, cy + 18], fill=(233, 30, 99, 255))
        draw.rectangle([cx - 18, cy - 6, cx + 18, cy + 6], fill=(233, 30, 99, 255))
        return ctk.CTkImage(light_image=placeholder, dark_image=placeholder, size=size)

    def import_product_image(self, source_file: str) -> str:
        src = Path(source_file)
        if not src.exists():
            raise FileNotFoundError("File gambar tidak ditemukan.")
        dest_name = f"uploaded_{src.stem[:32]}{src.suffix.lower()}"
        dest_path = self._images_dir / dest_name
        shutil.copy2(src, dest_path)
        return f"assets/images/{dest_name}"
