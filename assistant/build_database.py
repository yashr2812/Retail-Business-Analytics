"""Build maven_market.db (SQLite) from the CSV files in ../data.

Run:  python build_database.py
Needs only the Python standard library.
"""

import csv
import sqlite3
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.parent / "data"
DATABASE = HERE / "maven_market.db"

# table name -> CSV files loaded into it
TABLES = {
    "customers": ["MavenMarket_Customers.csv"],
    "products": ["MavenMarket_Products.csv"],
    "regions": ["MavenMarket_Regions.csv"],
    "stores": ["MavenMarket_Stores.csv"],
    "transactions": [
        "MavenMarket_Transactions_1997.csv",
        "MavenMarket_Transactions_1998.csv",
    ],
    "returns": ["MavenMarket_Returns_1997-1998.csv"],
}

INTEGER_COLUMNS = {
    "customer_id", "product_id", "store_id", "region_id", "quantity",
    "total_children", "num_children_at_home", "recyclable", "low_fat",
    "total_sqft", "grocery_sqft",
}
DECIMAL_COLUMNS = {"product_retail_price", "product_cost", "product_weight"}


def is_date(column):
    return column.endswith("_date") or column == "birthdate"


def column_type(column):
    if column in INTEGER_COLUMNS:
        return "INTEGER"
    if column in DECIMAL_COLUMNS:
        return "REAL"
    return "TEXT"


def convert(column, value):
    if value == "":
        return None
    if is_date(column):  # 8/26/1961 -> 1961-08-26, so dates sort and compare correctly
        return datetime.strptime(value, "%m/%d/%Y").strftime("%Y-%m-%d")
    if column in INTEGER_COLUMNS:
        return int(value)
    if column in DECIMAL_COLUMNS:
        return float(value)
    return value


def load_table(connection, table, filenames):
    created = False
    for filename in filenames:
        with open(DATA / filename, newline="", encoding="utf-8-sig") as file:
            reader = csv.reader(file)
            columns = next(reader)
            if not created:
                definition = ", ".join(f"{c} {column_type(c)}" for c in columns)
                connection.execute(f"CREATE TABLE {table} ({definition})")
                created = True
            marks = ", ".join("?" for _ in columns)
            rows = ([convert(c, v) for c, v in zip(columns, row)] for row in reader)
            connection.executemany(f"INSERT INTO {table} VALUES ({marks})", rows)


def add_indexes(connection):
    """Indexes keep joins fast, like the primary keys in the SQL Server version."""
    for table, column in [
        ("customers", "customer_id"), ("products", "product_id"),
        ("stores", "store_id"), ("regions", "region_id"),
    ]:
        connection.execute(f"CREATE UNIQUE INDEX {table}_key ON {table} ({column})")
    for table in ("transactions", "returns"):
        connection.execute(f"CREATE INDEX {table}_product ON {table} (product_id)")
    connection.execute("CREATE INDEX transactions_customer ON transactions (customer_id)")
    connection.execute("ANALYZE")


def main():
    DATABASE.unlink(missing_ok=True)  # start clean, so no row is loaded twice
    connection = sqlite3.connect(DATABASE)
    for table, filenames in TABLES.items():
        load_table(connection, table, filenames)
        count = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table:<13}{count:>8,} rows")
    add_indexes(connection)
    connection.commit()

    revenue = connection.execute(
        "SELECT SUM(t.quantity * p.product_retail_price) "
        "FROM transactions t JOIN products p USING (product_id)"
    ).fetchone()[0]
    connection.close()
    print(f"Total revenue: ${revenue:,.2f} (should be $1,764,546.44)")


if __name__ == "__main__":
    main()
