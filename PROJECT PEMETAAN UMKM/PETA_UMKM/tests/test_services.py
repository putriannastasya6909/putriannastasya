import tempfile
import unittest
from pathlib import Path
from database.db_manager import DatabaseManager
from services.auth_service import AuthService
from services.category_service import CategoryService
from services.umkm_service import UMKMService
from services.report_service import ReportService

class PetaUMKMServiceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=DatabaseManager(Path(self.tmp.name)/"test.db")
        self.auth=AuthService(self.db);self.cat=CategoryService(self.db)
        self.umkm=UMKMService(self.db);self.report=ReportService(self.db)
        self.admin=self.auth.login("admin","umkm12345")
        self.category=next(c for c in self.cat.list_all() if c["name"]=="Makanan Siap Saji")

    def tearDown(self): self.tmp.cleanup()

    def make_data(self, **changes):
        data={"name":"UMKM Uji Satu","category_id":self.category["id"],"description":"Jual makanan","address":"Jl. Contoh 1","village":"Kelurahan Uji","district":"Medan Baru","city":"Medan","latitude":"3.5800","longitude":"98.6600","phone":"08123456789","opening_hours":"08.00-20.00","price_range":"Rp10.000-Rp20.000","image_path":""}
        data.update(changes);return data

    def test_admin_login_and_reject_wrong_password(self):
        self.assertEqual(self.admin.role,"admin")
        with self.assertRaises(ValueError):self.auth.login("admin","salah")

    def test_create_update_and_soft_delete(self):
        uid=self.umkm.create(self.make_data(),self.admin.id)
        self.umkm.update(uid,self.make_data(name="UMKM Uji Diperbarui"),self.admin.id)
        self.assertEqual(self.umkm.get(uid)["name"],"UMKM Uji Diperbarui")
        self.umkm.delete(uid,self.admin.id)
        self.assertIsNone(self.umkm.get(uid))

    def test_search_filter_and_area(self):
        self.umkm.create(self.make_data(),self.admin.id)
        rows=self.umkm.list_umkm(search="UMKM Uji",area="Medan Baru")
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["district"],"Medan Baru")

    def test_invalid_coordinates_rejected(self):
        with self.assertRaises(ValueError):self.umkm.create(self.make_data(latitude="300"),self.admin.id)

    def test_favorites_toggle(self):
        uid=self.umkm.create(self.make_data(),self.admin.id)
        self.assertTrue(self.umkm.toggle_favorite(uid))
        self.assertIn(uid,self.umkm.favorite_ids())
        self.assertFalse(self.umkm.toggle_favorite(uid))
        self.assertNotIn(uid,self.umkm.favorite_ids())

    def test_category_and_csv_export(self):
        self.cat.add("Produk Kreatif","Deskripsi","#123456")
        self.assertTrue(any(x["name"]=="Produk Kreatif" for x in self.cat.list_all()))
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"umkm.csv"
            self.assertGreater(self.report.export_csv(path),0)
            self.assertTrue(path.exists())
            self.assertIn("Nama UMKM",path.read_text(encoding="utf-8-sig"))

if __name__=="__main__":unittest.main()
