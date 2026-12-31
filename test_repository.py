import tempfile
import unittest
import sqlite3
from pathlib import Path
from repository import (initialize_database, create_product, list_products, update_product,
 delete_product, sell_product, restock_product, sales_report, get_movements)

class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "test.db"
        initialize_database(self.db)
    def tearDown(self): self.tmp.cleanup()
    def test_five_seed_rows(self): self.assertEqual(len(list_products(self.db)), 5)
    def test_create_update_soft_delete(self):
        create_product(self.db,"RULER","Ruler",12); update_product(self.db,"RULER",name="Long Ruler",stock=10)
        self.assertEqual(next(x for x in list_products(self.db) if x["sku"]=="RULER")["name"],"Long Ruler")
        delete_product(self.db,"RULER"); self.assertNotIn("RULER",[x["sku"] for x in list_products(self.db)])
    def test_sale_and_audit(self):
        sell_product(self.db,"PEN",3)
        self.assertEqual(next(x for x in list_products(self.db) if x["sku"]=="PEN")["stock"],27)
        self.assertEqual(get_movements(self.db,"PEN")[0]["movement_type"],"SALE")
    def test_insufficient_stock_rolls_back(self):
        before_stock=next(x for x in list_products(self.db) if x["sku"]=="PEN")["stock"]
        before_count=len(get_movements(self.db,"PEN"))
        with self.assertRaises(ValueError): sell_product(self.db,"PEN",9999)
        self.assertEqual(next(x for x in list_products(self.db) if x["sku"]=="PEN")["stock"],before_stock)
        self.assertEqual(len(get_movements(self.db,"PEN")),before_count)
    def test_duplicate_sku_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError): create_product(self.db,"PEN","Duplicate",2)
    def test_report_includes_zero_sales(self):
        report=sales_report(self.db); self.assertEqual(len(report),5)
        self.assertTrue(all(x["total_sold"]==0 for x in report))
    def test_restock_persists_across_connections(self):
        restock_product(self.db,"PEN",4)
        self.assertEqual(next(x for x in list_products(self.db) if x["sku"]=="PEN")["stock"],34)

if __name__ == "__main__": unittest.main()
