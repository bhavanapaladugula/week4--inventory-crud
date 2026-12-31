# Week 4 — Persistent Inventory CRUD Application

Python 3 + SQLite command-line project. It manages products, stock, sales and an audit trail using only the Python standard library.

## Files
- `schema.sql` — products and stock_movements tables, constraints, foreign key and index.
- `repository.py` — database connection, CRUD functions, atomic sale/restock operations and sales report.
- `cli.py` — command-line interface.
- `tests/test_repository.py` — automated tests.
- `inventory.db` — generated local database; intentionally not committed.

## Setup
Use Python 3.11 or 3.12. Open a terminal in this folder and run:

```bash
python cli.py init
```

Five fictional sample products are inserted on first initialization.

## Commands
```bash
python cli.py list
python cli.py create RULER "30 cm Ruler" 12
python cli.py update RULER --name "Plastic Ruler"
python cli.py update RULER --stock 15
python cli.py delete RULER
python cli.py sell PEN 3
python cli.py restock PEN 10
python cli.py report
python cli.py movements
```

Deletion is a soft delete (`is_active=0`) so historical movement records remain linked.

## Tests
```bash
python -m unittest discover -s tests -v
```

Tests use a temporary database and check seed data, CRUD, sale audit, insufficient-stock rollback, duplicate SKU rejection, zero-sales reporting and persistence through a fresh connection.

## Implementation notes
- `products.sku` is the primary key; `stock_movements.sku` is a foreign key.
- Foreign keys are enabled on every connection.
- SQL values are bound with `?` placeholders.
- A sale uses one transaction: conditional stock decrement plus audit insert. Any failure rolls back both.
- The report uses `LEFT JOIN` and `COALESCE` to include products with no sales.
- The application persists data in the local `inventory.db` file.
- The SKU primary key and stock movement SKU index support lookups. Inspect a plan with:

```bash
python -c "import sqlite3; c=sqlite3.connect('inventory.db'); print(c.execute('EXPLAIN QUERY PLAN SELECT * FROM products WHERE sku=?', ('PEN',)).fetchall())"
```

## Limitations
This is a local educational demo, not a production multi-user service. It has no authentication or GUI; sample data is synthetic.
