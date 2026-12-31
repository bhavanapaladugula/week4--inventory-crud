PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS products (
 sku TEXT PRIMARY KEY NOT NULL,
 name TEXT NOT NULL,
 stock INTEGER NOT NULL CHECK(stock >= 0),
 is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1)),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS stock_movements (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 sku TEXT NOT NULL,
 movement_type TEXT NOT NULL CHECK(movement_type IN ('SALE','RESTOCK')),
 quantity INTEGER NOT NULL CHECK(quantity > 0),
 note TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(sku) REFERENCES products(sku)
);
CREATE INDEX IF NOT EXISTS idx_stock_movements_sku ON stock_movements(sku);
