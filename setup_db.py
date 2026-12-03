"""Creates a small sample SQLite database (shop.db) with fake data."""
import random
import sqlite3
from datetime import date, timedelta

random.seed(42)
conn = sqlite3.connect("shop.db")
cur = conn.cursor()

cur.executescript("""
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT,
    signup_date TEXT
);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(customer_id),
    order_date TEXT,
    amount REAL
);
CREATE TABLE payments (
    payment_id INTEGER PRIMARY KEY,
    order_id INTEGER REFERENCES orders(order_id),
    method TEXT,
    status TEXT
);
""")

cities = ["Chennai", "Delhi", "Mumbai", "Pune", "Kolkata"]
today = date.today()

for i in range(1, 41):
    signup = today - timedelta(days=random.randint(1, 180))
    cur.execute("INSERT INTO customers VALUES (?,?,?,?)",
                (i, f"Customer {i}", random.choice(cities), signup.isoformat()))

order_id = 1
for cid in range(1, 41):
    if cid % 7 == 0:          # some customers never order (useful for test questions)
        continue
    for _ in range(random.randint(1, 6)):
        d = today - timedelta(days=random.randint(1, 120))
        amt = round(random.uniform(200, 5000), 2)
        cur.execute("INSERT INTO orders VALUES (?,?,?,?)", (order_id, cid, d.isoformat(), amt))
        cur.execute("INSERT INTO payments VALUES (?,?,?,?)",
                    (order_id, order_id, random.choice(["UPI", "Card", "COD"]),
                     random.choice(["paid", "paid", "paid", "failed"])))
        order_id += 1

conn.commit()
conn.close()
print("shop.db created")
