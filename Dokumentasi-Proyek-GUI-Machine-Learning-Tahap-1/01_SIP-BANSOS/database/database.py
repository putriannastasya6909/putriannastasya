from pathlib import Path
import sqlite3
import json
import pandas as pd
from io import StringIO

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "spk_bansos.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS app_config (config_key TEXT PRIMARY KEY, config_value TEXT NOT NULL)")
    conn.commit()
    return conn


def save_config(config: dict):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO app_config(config_key, config_value) VALUES(?, ?) "
            "ON CONFLICT(config_key) DO UPDATE SET config_value=excluded.config_value",
            ("settings", json.dumps(config, ensure_ascii=False)),
        )


def load_config() -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT config_value FROM app_config WHERE config_key=?", ("settings",)).fetchone()
    return json.loads(row[0]) if row else None


def save_alternatives(df: pd.DataFrame, source_name: str):
    payload = df.to_json(orient="records", force_ascii=False)
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO app_config(config_key, config_value) VALUES(?, ?) "
            "ON CONFLICT(config_key) DO UPDATE SET config_value=excluded.config_value",
            ("alternatives", json.dumps({"source_name": source_name, "records": payload}, ensure_ascii=False)),
        )


def load_alternatives():
    with get_connection() as conn:
        row = conn.execute("SELECT config_value FROM app_config WHERE config_key=?", ("alternatives",)).fetchone()
    if not row:
        return None, None
    saved = json.loads(row[0])
    records = saved.get("records", "[]")
    df = pd.read_json(StringIO(records), orient="records")
    return df, saved.get("source_name", "Data tersimpan")
