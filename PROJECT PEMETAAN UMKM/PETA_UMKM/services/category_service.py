class CategoryService:
    def __init__(self, db): self.db = db

    def list_all(self, include_inactive=False):
        sql = "SELECT * FROM categories" + ("" if include_inactive else " WHERE is_active=1") + " ORDER BY name"
        with self.db.connect() as conn:
            return [dict(r) for r in conn.execute(sql)]

    def add(self, name, description="", color="#2D8C75"):
        name = name.strip()
        if len(name) < 2: raise ValueError("Nama kategori minimal 2 karakter.")
        with self.db.transaction() as conn:
            conn.execute("INSERT INTO categories(name,description,color) VALUES(?,?,?)", (name, description.strip(), color))

    def deactivate(self, category_id):
        with self.db.transaction() as conn:
            used = conn.execute("SELECT COUNT(*) FROM umkm WHERE category_id=? AND is_active=1", (category_id,)).fetchone()[0]
            if used: raise ValueError("Kategori masih digunakan UMKM aktif. Pindahkan UMKM terlebih dahulu.")
            conn.execute("UPDATE categories SET is_active=0 WHERE id=?", (category_id,))
