from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


class BarcodeService:
    """Membuat barcode Code 39 sederhana yang dapat dibaca banyak scanner USB."""
    PATTERNS = {
        "0": "nnnwwnwnn", "1": "wnnwnnnnw", "2": "nnwwnnnnw", "3": "wnwwnnnnn",
        "4": "nnnwwnnnw", "5": "wnnwwnnnn", "6": "nnwwwnnnn", "7": "nnnwnnwnw",
        "8": "wnnwnnwnn", "9": "nnwwnnwnn", "A": "wnnnnwnnw", "B": "nnwnnwnnw",
        "C": "wnwnnwnnn", "D": "nnnnwwnnw", "E": "wnnnwwnnn", "F": "nnwnwwnnn",
        "G": "nnnnnwwnw", "H": "wnnnnwwnn", "I": "nnwnnwwnn", "J": "nnnnwwwnn",
        "K": "wnnnnnnww", "L": "nnwnnnnww", "M": "wnwnnnnwn", "N": "nnnnwnnww",
        "O": "wnnnwnnwn", "P": "nnwnwnnwn", "Q": "nnnnnnwww", "R": "wnnnnnwwn",
        "S": "nnwnnnwwn", "T": "nnnnwnwwn", "U": "wwnnnnnnw", "V": "nwwnnnnnw",
        "W": "wwwnnnnnn", "X": "nwnnwnnnw", "Y": "wwnnwnnnn", "Z": "nwwnwnnnn",
        "-": "nwnnnnwnw", ".": "wwnnnnwnn", " ": "nwwnnnwnn", "$": "nwnwnwnnn",
        "/": "nwnwnnnwn", "+": "nwnnnwnwn", "%": "nnnwnwnwn", "*": "nwnnwnwnn",
    }

    @classmethod
    def normalize(cls, value: str) -> str:
        value = str(value).strip().upper()
        if not value:
            raise ValueError("Barcode tidak boleh kosong.")
        unsupported = sorted(set(value) - (set(cls.PATTERNS) - {"*"}))
        if unsupported:
            raise ValueError("Barcode Code 39 hanya mendukung huruf A-Z, angka, spasi, dan - . $ / + %.")
        return value

    @classmethod
    def create_png(cls, value: str, destination: str | Path, scale: int = 3) -> Path:
        value = cls.normalize(value)
        encoded = f"*{value}*"
        narrow = 2 * scale
        wide = 5 * scale
        quiet = 12 * scale
        height = 170
        modules = []
        for char_index, char in enumerate(encoded):
            pattern = cls.PATTERNS[char]
            for i, token in enumerate(pattern):
                modules.append((wide if token == "w" else narrow, i % 2 == 0))
            if char_index != len(encoded) - 1:
                modules.append((narrow, False))
        total_width = quiet * 2 + sum(width for width, _ in modules)
        image = Image.new("RGB", (total_width, height), "white")
        draw = ImageDraw.Draw(image)
        x = quiet
        for width, is_bar in modules:
            if is_bar:
                draw.rectangle((x, 12, x + width - 1, 118), fill="black")
            x += width
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except OSError:
            font = ImageFont.load_default()
        label = value
        bbox = draw.textbbox((0, 0), label, font=font)
        text_width = bbox[2] - bbox[0]
        draw.text(((total_width - text_width) // 2, 128), label, fill="black", font=font)
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        image.save(destination)
        return destination
