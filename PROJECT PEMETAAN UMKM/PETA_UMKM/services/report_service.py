import csv
from pathlib import Path

class ReportService:
    def __init__(self, db): self.db = db

    def summary(self):
        with self.db.connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM umkm WHERE is_active=1").fetchone()[0]
            categories = conn.execute("SELECT COUNT(DISTINCT category_id) FROM umkm WHERE is_active=1").fetchone()[0]
            districts = conn.execute("SELECT COUNT(DISTINCT district) FROM umkm WHERE is_active=1").fetchone()[0]
            top = [dict(r) for r in conn.execute("SELECT c.name,COUNT(u.id) total FROM categories c LEFT JOIN umkm u ON u.category_id=c.id AND u.is_active=1 GROUP BY c.id ORDER BY total DESC,c.name LIMIT 6")]
            areas = [dict(r) for r in conn.execute("SELECT district,COUNT(*) total FROM umkm WHERE is_active=1 GROUP BY district ORDER BY total DESC,district LIMIT 6")]
        return {"total":total,"categories":categories,"districts":districts,"top_categories":top,"top_areas":areas}

    def export_csv(self, destination):
        with self.db.connect() as conn:
            rows = conn.execute("""SELECT u.id,u.name,c.name category,u.description,u.address,u.village,u.district,u.city,u.latitude,u.longitude,u.phone,u.opening_hours,u.price_range
                FROM umkm u JOIN categories c ON c.id=u.category_id WHERE u.is_active=1 ORDER BY u.city,u.district,u.name""").fetchall()
        path = Path(destination)
        with path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["ID","Nama UMKM","Kategori","Deskripsi","Alamat","Kelurahan","Kecamatan","Kota/Kabupaten","Latitude","Longitude","Telepon","Jam Operasional","Kisaran Harga"])
            writer.writerows([tuple(r) for r in rows])
        return len(rows)
