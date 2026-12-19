from __future__ import annotations
from datetime import datetime

class UMKMService:
    def __init__(self, db): self.db = db

    @staticmethod
    def validate(data):
        required = {"name":"Nama UMKM", "category_id":"Kategori", "address":"Alamat", "district":"Kecamatan", "city":"Kota/Kabupaten", "latitude":"Latitude", "longitude":"Longitude"}
        for key, label in required.items():
            if data.get(key) is None or str(data.get(key)).strip() == "":
                raise ValueError(f"{label} wajib diisi.")
        try:
            lat, lon = float(data["latitude"]), float(data["longitude"])
        except (TypeError, ValueError):
            raise ValueError("Koordinat latitude dan longitude harus berupa angka.")
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError("Koordinat berada di luar rentang yang valid.")
        if len(str(data["name"]).strip()) < 2: raise ValueError("Nama UMKM minimal 2 karakter.")
        return lat, lon

    def list_umkm(self, search="", category_id=None, area="", sort="name", favorites_only=False):
        clauses = ["u.is_active=1"]
        args = []
        if search.strip():
            like = f"%{search.strip()}%"
            clauses.append("(u.name LIKE ? OR u.description LIKE ? OR u.address LIKE ? OR u.district LIKE ? OR u.city LIKE ? OR c.name LIKE ?)")
            args.extend([like] * 6)
        if category_id:
            clauses.append("u.category_id=?"); args.append(category_id)
        if area.strip():
            like = f"%{area.strip()}%"
            clauses.append("(u.city LIKE ? OR u.district LIKE ? OR u.village LIKE ? OR u.address LIKE ?)")
            args.extend([like] * 4)
        if favorites_only: clauses.append("f.id IS NOT NULL")
        order = {"name":"u.name COLLATE NOCASE", "newest":"u.created_at DESC", "category":"c.name, u.name", "area":"u.district, u.name"}.get(sort, "u.name COLLATE NOCASE")
        sql = f"""SELECT u.*, c.name AS category_name, c.color AS category_color,
                    CASE WHEN f.id IS NULL THEN 0 ELSE 1 END AS is_favorite
                 FROM umkm u JOIN categories c ON c.id=u.category_id
                 LEFT JOIN favorites f ON f.umkm_id=u.id
                 WHERE {' AND '.join(clauses)} ORDER BY {order}"""
        with self.db.connect() as conn:
            return [dict(r) for r in conn.execute(sql, args)]

    def get(self, umkm_id):
        with self.db.connect() as conn:
            row = conn.execute("""SELECT u.*, c.name AS category_name, c.color AS category_color
                 FROM umkm u JOIN categories c ON c.id=u.category_id WHERE u.id=? AND u.is_active=1""", (umkm_id,)).fetchone()
            return dict(row) if row else None

    def create(self, data, user_id=None):
        lat, lon = self.validate(data)
        with self.db.transaction() as conn:
            cur = conn.execute("""INSERT INTO umkm(name,category_id,description,address,village,district,city,latitude,longitude,phone,opening_hours,price_range,image_path)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""", (
                data["name"].strip(), int(data["category_id"]), data.get("description", "").strip(), data["address"].strip(),
                data.get("village", "").strip(), data["district"].strip(), data["city"].strip(), lat, lon,
                data.get("phone", "").strip(), data.get("opening_hours", "").strip(), data.get("price_range", "").strip(), data.get("image_path", "").strip()))
            new_id = cur.lastrowid
            self._audit(conn, user_id, "CREATE", "umkm", new_id, data["name"])
            return new_id

    def update(self, umkm_id, data, user_id=None):
        lat, lon = self.validate(data)
        with self.db.transaction() as conn:
            cur = conn.execute("""UPDATE umkm SET name=?,category_id=?,description=?,address=?,village=?,district=?,city=?,latitude=?,longitude=?,phone=?,opening_hours=?,price_range=?,image_path=?,updated_at=CURRENT_TIMESTAMP
                WHERE id=? AND is_active=1""", (
                data["name"].strip(), int(data["category_id"]), data.get("description", "").strip(), data["address"].strip(),
                data.get("village", "").strip(), data["district"].strip(), data["city"].strip(), lat, lon,
                data.get("phone", "").strip(), data.get("opening_hours", "").strip(), data.get("price_range", "").strip(), data.get("image_path", "").strip(), umkm_id))
            if cur.rowcount == 0: raise ValueError("Data UMKM tidak ditemukan.")
            self._audit(conn, user_id, "UPDATE", "umkm", umkm_id, data["name"])

    def delete(self, umkm_id, user_id=None):
        with self.db.transaction() as conn:
            row = conn.execute("SELECT name FROM umkm WHERE id=?", (umkm_id,)).fetchone()
            if not row: raise ValueError("Data UMKM tidak ditemukan.")
            conn.execute("UPDATE umkm SET is_active=0,updated_at=CURRENT_TIMESTAMP WHERE id=?", (umkm_id,))
            conn.execute("DELETE FROM favorites WHERE umkm_id=?", (umkm_id,))
            self._audit(conn, user_id, "DELETE", "umkm", umkm_id, row["name"])

    def toggle_favorite(self, umkm_id):
        with self.db.transaction() as conn:
            exists = conn.execute("SELECT id FROM favorites WHERE umkm_id=?", (umkm_id,)).fetchone()
            if exists: conn.execute("DELETE FROM favorites WHERE umkm_id=?", (umkm_id,)); return False
            conn.execute("INSERT OR IGNORE INTO favorites(umkm_id) VALUES(?)", (umkm_id,)); return True

    def favorite_ids(self):
        with self.db.connect() as conn:
            return {r[0] for r in conn.execute("SELECT umkm_id FROM favorites")}

    @staticmethod
    def _audit(conn, user_id, action, entity, entity_id, details):
        conn.execute("INSERT INTO audit_logs(user_id,action,entity,entity_id,details) VALUES(?,?,?,?,?)",
                     (user_id, action, entity, entity_id, str(details)[:250]))
