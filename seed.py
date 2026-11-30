"""Creates the schema and fills it with random sample data."""
import os, random
from datetime import date, timedelta
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
random.seed(42)

url = (f"mysql+pymysql://{os.getenv('DB_ADMIN_USER')}:{os.getenv('DB_ADMIN_PASSWORD')}"
       f"@{os.getenv('DB_HOST','localhost')}:{os.getenv('DB_PORT','3306')}/")
engine = create_engine(url)

with engine.begin() as conn:
    for stmt in open("schema.sql").read().split(";"):
        if stmt.strip():
            conn.execute(text(stmt))
    conn.execute(text("USE retail_db"))

    stores = [("Downtown", "Pune"), ("Kothrud", "Pune"), ("Andheri", "Mumbai"), ("Indiranagar", "Bengaluru")]
    for n, c in stores:
        conn.execute(text("INSERT INTO stores (store_name, city) VALUES (:n,:c)"), {"n": n, "c": c})

    brands = ["Nike", "Adidas", "Puma", "Levi"]
    cats = ["T-Shirt", "Jeans", "Shoes", "Jacket"]
    colors = ["Red", "Blue", "Black", "White", "Green"]
    sizes = ["XS", "S", "M", "L", "XL"]
    for _ in range(200):
        conn.execute(text(
            "INSERT INTO products (brand,category,color,size,price,stock_quantity) "
            "VALUES (:b,:c,:col,:s,:p,:q)"),
            dict(b=random.choice(brands), c=random.choice(cats), col=random.choice(colors),
                 s=random.choice(sizes), p=random.randint(15, 200), q=random.randint(0, 100)))

    for pid in random.sample(range(1, 201), 60):
        conn.execute(text("INSERT INTO discounts (product_id, pct_discount) VALUES (:p,:d)"),
                     dict(p=pid, d=random.choice([5, 10, 15, 20, 25, 30])))

    today = date.today()
    for _ in range(2000):
        conn.execute(text(
            "INSERT INTO sales (product_id,store_id,quantity,sale_date) VALUES (:p,:s,:q,:d)"),
            dict(p=random.randint(1, 200), s=random.randint(1, 4), q=random.randint(1, 5),
                 d=today - timedelta(days=random.randint(0, 180))))
print("Database seeded.")
