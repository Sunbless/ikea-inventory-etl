import pandas as pd
import sqlite3
import re

DB_PATH = "ikea_inventory.db"

def clean_price(x):
    try:
        p = float(x)
        return p if p >= 0 else None
    except:
        return None

def normalize_name(n):
    if pd.isna(n):
        return None
    n = str(n).strip()
    n = re.sub(r"\s+", " ", n)
    return n.title()

def infer_category(name, existing_categories):
    if not name:
        return "UNKNOWN"
    name_lower = name.lower()
    for cat in existing_categories:
        if cat.lower() in name_lower:
            return cat
    return "UNKNOWN"

existing_categories = ["Furniture", "Kitchen", "Lighting", "Textiles", "Storage", "Decoration", "Outdoor"]

conn = sqlite3.connect(DB_PATH)

# Load products
products = pd.read_sql("SELECT * FROM products", conn)
products['name'] = products['name'].apply(normalize_name)
products['price'] = products['price'].apply(clean_price)
products['category'] = products.apply(lambda row: row['category'] if pd.notna(row['category']) else infer_category(row['name'], existing_categories), axis=1)
products = products.drop_duplicates(subset=['product_id'])

# Load and clean inventory
inventory = pd.read_sql("SELECT * FROM inventory", conn)
inventory['stock'] = pd.to_numeric(inventory['stock'], errors='coerce').fillna(0).astype(int)
inventory['location'] = inventory['location'].fillna('UNKNOWN')

# Load and clean deliveries
deliveries = pd.read_sql("SELECT * FROM deliveries", conn)
deliveries['quantity'] = pd.to_numeric(deliveries['quantity'], errors='coerce').fillna(0).astype(int)
deliveries['date'] = pd.to_datetime(deliveries['date'], errors='coerce').dt.date

# Load and clean sales
sales = pd.read_sql("SELECT * FROM sales", conn)
sales['quantity'] = pd.to_numeric(sales['quantity'], errors='coerce').fillna(0).astype(int)
sales['date'] = pd.to_datetime(sales['date'], errors='coerce').dt.date

# Overwrite tables with cleaned data
products.to_sql("products", conn, if_exists="replace", index=False)
inventory.to_sql("inventory", conn, if_exists="replace", index=False)
deliveries.to_sql("deliveries", conn, if_exists="replace", index=False)
sales.to_sql("sales", conn, if_exists="replace", index=False)

# Simple checks
print("Counts after cleaning:")
for t in ['products','inventory','deliveries','sales']:
    c = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f" {t}: {c}")

null_price = conn.execute("SELECT COUNT(*) FROM products WHERE price IS NULL").fetchone()[0]
print("Products with NULL price:", null_price)

unknown_cat = conn.execute("SELECT COUNT(*) FROM products WHERE category='UNKNOWN'").fetchone()[0]
print("Products with UNKNOWN category:", unknown_cat)

conn.close()
print("ETL cleaning done.")

products.to_csv("clean_products.csv", index=False)
inventory.to_csv("clean_inventory.csv", index=False)
deliveries.to_csv("clean_deliveries.csv", index=False)
sales.to_csv("clean_sales.csv", index=False)

print("CSV export completed.")