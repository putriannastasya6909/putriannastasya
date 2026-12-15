import pandas as pd
from models.criteria import CRITERIA
from services.saw import transform_to_scores


def build_eda_summary(df: pd.DataFrame, category_scores: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    scored = transform_to_scores(df, category_scores)
    stats = []
    for c in CRITERIA:
        s = scored[c.key].dropna()
        stats.append({
            "Kriteria": c.label,
            "Terisi": int(s.count()),
            "Kosong / belum dipetakan": int(len(df) - s.count()),
            "Minimum": float(s.min()) if not s.empty else None,
            "Rata-rata": float(s.mean()) if not s.empty else None,
            "Maksimum": float(s.max()) if not s.empty else None,
        })
    return pd.DataFrame(stats), scored
