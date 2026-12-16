"""Konstanta warna, tipografi, dan pemformatan rupiah terpusat untuk Bookstore GUI."""

NAVY = "#0F294A"
NAVY_DARK = "#091B33"
NAVY_SOFT = "#1B3E6B"
BLUE_ACCENT = "#1D5FA7"
AMBER = "#D96B27"
AMBER_HOVER = "#B8561A"
BG_PAGE = "#F6F8FB"
BG_CARD = "#FFFFFF"
BG_MUTED = "#EEF2F7"
BORDER_COLOR = "#DCE3EC"
TEXT_PRIMARY = "#0F172A"
TEXT_SECONDARY = "#475569"
TEXT_MUTED = "#64748B"
SUCCESS_GREEN = "#15803D"
SUCCESS_BG = "#DCFCE7"
WARNING_AMBER = "#B45309"
WARNING_BG = "#FEF3C7"
DANGER_RED = "#B91C1C"
DANGER_BG = "#FEE2E2"

FONT_FAMILY = "Segoe UI"


def format_rupiah(amount: int) -> str:
    return f"Rp{int(amount):,}".replace(",", ".")
