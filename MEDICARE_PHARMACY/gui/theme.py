COLORS = {
    "primary": "#E91E63",
    "primary_hover": "#C2185B",
    "secondary": "#FCE4EC",
    "background": "#F8F9FC",
    "card": "#FFFFFF",
    "text_primary": "#263238",
    "text_secondary": "#7B8794",
    "border": "#E2E8F0",
    "sidebar": "#1E293B",
    "success": "#16A34A",
    "warning": "#D97706",
    "danger": "#DC2626",
}


def format_rupiah(amount: float) -> str:
    return f"Rp {int(round(amount)):,}".replace(",", ".")
