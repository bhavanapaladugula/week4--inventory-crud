"""SQLite repository for the Week 4 inventory assignment."""
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_DB = ROOT / "inventory.db"


def connect(db_path=DEFAULT_DB):
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database(db_path=DEFAULT_DB):
    with connect(db_path) as conn:
        conn.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
        if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO products(sku,name,stock) VALUES(?,?,?)",
                [("PEN", "Blue Pen", 30), ("NOTEBOOK", "Notebook", 20),
                 ("PENCIL", "HB Pencil", 40), ("ERASER", "White Eraser", 25),
                 ("MARKER", "Black Marker", 15)],
            )


def create_product(db_path, sku, name, stock):
    if not sku.strip() or not name.strip() or type(stock) is not int or stock < 0:
        raise ValueError("Provide a SKU, name, and non-negative integer stock.")
    with connect(db_path) as conn:
        conn.execute("INSERT INTO products(sku,name,stock) VALUES(?,?,?)",
                     (sku.strip().upper(), name.strip(), stock))


def list_products(db_path, include_inactive=False):
    sql = "SELECT sku,name,stock,is_active FROM products"
    if not include_inactive:
        sql += " WHERE is_active=1"
    sql += " ORDER BY sku"
    with connect(db_path) as conn:
        return [dict(r) for r in conn.execute(sql)]


def update_product(db_path, sku, name=None, stock=None):
    if name is None and stock is None:
        raise ValueError("Provide a name or stock to update.")
    if stock is not None and (type(stock) is not int or stock < 0):
        raise ValueError("Stock must be a non-negative integer.")
    with connect(db_path) as conn:
        key = sku.strip().upper()
        if conn.execute("SELECT 1 FROM products WHERE sku=? AND is_active=1", (key,)).fetchone() is None:
            raise ValueError("Active product not found.")
        if name is not None:
            if not name.strip():
                raise ValueError("Name cannot be empty.")
            conn.execute("UPDATE products SET name=? WHERE sku=?", (name.strip(), key))
        if stock is not None:
            conn.execute("UPDATE products SET stock=? WHERE sku=?", (stock, key))


def delete_product(db_path, sku):
    with connect(db_path) as conn:
        cur = conn.execute("UPDATE products SET is_active=0 WHERE sku=? AND is_active=1", (sku.strip().upper(),))
        if cur.rowcount != 1:
            raise ValueError("Active product not found.")


def sell_product(db_path, sku, quantity):
    if type(quantity) is not int or quantity <= 0:
        raise ValueError("Quantity must be a positive integer.")
    conn = connect(db_path)
    try:
        conn.execute("BEGIN")
        cur = conn.execute(
            "UPDATE products SET stock=stock-? WHERE sku=? AND is_active=1 AND stock>=?",
            (quantity, sku.strip().upper(), quantity),
        )
        if cur.rowcount != 1:
            raise ValueError("Unknown/inactive SKU or insufficient stock.")
        conn.execute("INSERT INTO stock_movements(sku,movement_type,quantity,note) VALUES(?,'SALE',?,?)",
                     (sku.strip().upper(), quantity, "Inventory sale"))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def restock_product(db_path, sku, quantity):
    if type(quantity) is not int or quantity <= 0:
        raise ValueError("Quantity must be a positive integer.")
    key = sku.strip().upper()
    conn = connect(db_path)
    try:
        conn.execute("BEGIN")
        cur = conn.execute("UPDATE products SET stock=stock+? WHERE sku=? AND is_active=1", (quantity, key))
        if cur.rowcount != 1:
            raise ValueError("Active product not found.")
        conn.execute("INSERT INTO stock_movements(sku,movement_type,quantity,note) VALUES(?,'RESTOCK',?,?)",
                     (key, quantity, "Stock replenishment"))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def sales_report(db_path):
    with connect(db_path) as conn:
        rows = conn.execute("""SELECT p.sku,p.name,
          COALESCE(SUM(CASE WHEN m.movement_type='SALE' THEN m.quantity ELSE 0 END),0) AS total_sold
          FROM products p LEFT JOIN stock_movements m ON m.sku=p.sku
          GROUP BY p.sku,p.name ORDER BY p.sku""").fetchall()
        return [dict(r) for r in rows]


def get_movements(db_path, sku=None):
    with connect(db_path) as conn:
        if sku:
            rows = conn.execute("SELECT * FROM stock_movements WHERE sku=? ORDER BY id", (sku.strip().upper(),))
        else:
            rows = conn.execute("SELECT * FROM stock_movements ORDER BY id")
        return [dict(r) for r in rows]
