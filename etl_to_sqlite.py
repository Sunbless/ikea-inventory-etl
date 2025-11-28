import pandas as pd
import sqlite3
import os

DATA_DIR = "data"
DB_PATH = "ikea_inventory.db"

#reading CSV files
products = pd.read_csv(os.path.join(DATA_DIR, "products.csv"), dtype=str)
inventory = pd.read_csv(os.path.join(DATA_DIR, "inventory.csv"), dtype=str)
deliveries = pd.read_csv(os.path.join(DATA_DIR, "deliveries.csv"), dtype=str)
sales = pd.read_csv(os.path.join(DATA_DIR, "sales.csv"), dtype=str)

#creating and connecting to the SQLite 
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

#deletion of exiting tables
cur.executescript("""
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS inventory;
DROP TABLE IF EXISTS deliveries;
DROP TABLE IF EXISTS sales;
""")

#creation of tables
cur.executescript("""
CREATE TABLE products (
    product_id TEXT PRIMARY KEY,
    name TEXT,
    category TEXT,
    description TEXT,
    price REAL
);

CREATE TABLE inventory (
    product_id TEXT PRIMARY KEY,
    stock INTEGER,
    location TEXT,
    FOREIGN KEY(product_id) REFERENCES products(product_id)
);

CREATE TABLE deliveries (
    delivery_id TEXT PRIMARY KEY,
    product_id TEXT,
    quantity INTEGER,
    date TEXT,
    FOREIGN KEY(product_id) REFERENCES products(product_id)
);

CREATE TABLE sales (
    sale_id TEXT PRIMARY KEY,
    product_id TEXT,
    quantity INTEGER,
    date TEXT,
    FOREIGN KEY(product_id) REFERENCES products(product_id)
);
""")

#droping data into tables
products.to_sql("products", conn, if_exists="append", index=False)
inventory.to_sql("inventory", conn, if_exists="append", index=False)
deliveries.to_sql("deliveries", conn, if_exists="append", index=False)
sales.to_sql("sales", conn, if_exists="append", index=False)


conn.commit()
conn.close()

print("SQLite database is created and all data is inserted into ikea_inventory.db")