"""Command-line interface for the inventory application."""
import argparse
from pathlib import Path
from repository import (DEFAULT_DB, initialize_database, create_product, list_products,
 update_product, delete_product, sell_product, restock_product, sales_report, get_movements)


def main():
    parser = argparse.ArgumentParser(description="Persistent SQLite inventory manager")
    parser.add_argument("--db", default=str(DEFAULT_DB))
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init"); sub.add_parser("list"); sub.add_parser("report"); sub.add_parser("movements")
    p = sub.add_parser("create"); p.add_argument("sku"); p.add_argument("name"); p.add_argument("stock", type=int)
    p = sub.add_parser("update"); p.add_argument("sku"); p.add_argument("--name"); p.add_argument("--stock", type=int)
    p = sub.add_parser("delete"); p.add_argument("sku")
    p = sub.add_parser("sell"); p.add_argument("sku"); p.add_argument("quantity", type=int)
    p = sub.add_parser("restock"); p.add_argument("sku"); p.add_argument("quantity", type=int)
    args = parser.parse_args(); db = Path(args.db)
    try:
        if args.command == "init": initialize_database(db); print(f"Initialized {db}")
        elif args.command == "list":
            for x in list_products(db): print(f"{x['sku']:<12} {x['name']:<22} stock={x['stock']}")
        elif args.command == "create": create_product(db,args.sku,args.name,args.stock); print("Product created.")
        elif args.command == "update": update_product(db,args.sku,args.name,args.stock); print("Product updated.")
        elif args.command == "delete": delete_product(db,args.sku); print("Product soft-deleted.")
        elif args.command == "sell": sell_product(db,args.sku,args.quantity); print("Sale recorded.")
        elif args.command == "restock": restock_product(db,args.sku,args.quantity); print("Stock replenished.")
        elif args.command == "report":
            for x in sales_report(db): print(f"{x['sku']:<12} {x['name']:<22} total_sold={x['total_sold']}")
        elif args.command == "movements":
            for x in get_movements(db): print(x)
    except Exception as exc:
        parser.exit(1, f"Error: {exc}\n")

if __name__ == "__main__": main()
