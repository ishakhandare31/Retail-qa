"""Measures execution accuracy: does generated SQL return the same rows as gold SQL?
Run: python eval.py  -> prints accuracy to put on your resume."""
import pandas as pd
from sqlalchemy import text
from sql_chain import RetailQA

TESTS = [
    ("How many Nike T-Shirts do we have in stock?",
     "SELECT SUM(stock_quantity) FROM products WHERE brand='Nike' AND category='T-Shirt'"),
    ("Total number of products in the catalog",
     "SELECT COUNT(*) FROM products"),
    ("Which brand has the highest total stock?",
     "SELECT brand FROM products GROUP BY brand ORDER BY SUM(stock_quantity) DESC LIMIT 1"),
    ("How many products have a discount?",
     "SELECT COUNT(DISTINCT product_id) FROM discounts"),
    ("What is the maximum discount percentage?",
     "SELECT MAX(pct_discount) FROM discounts"),
    ("How many Puma shoes in size L are in stock?",
     "SELECT SUM(stock_quantity) FROM products WHERE brand='Puma' AND category='Shoes' AND size='L'"),
    ("Total units sold in Pune stores",
     "SELECT SUM(s.quantity) FROM sales s JOIN stores st ON s.store_id=st.store_id WHERE st.city='Pune'"),
    ("Which category has the lowest average price?",
     "SELECT category FROM products GROUP BY category ORDER BY AVG(price) LIMIT 1"),
    ("How many products are out of stock?",
     "SELECT COUNT(*) FROM products WHERE stock_quantity=0"),
    ("Total inventory value of Levi products",
     "SELECT SUM(price*stock_quantity) FROM products WHERE brand='Levi'"),
]

def norm(df):
    return sorted(map(lambda r: tuple(round(float(x), 2) if isinstance(x, (int, float)) or str(x).replace('.','',1).isdigit() else str(x) for x in r), df.values.tolist()))

qa, ok = RetailQA(), 0
for q, gold in TESTS:
    res = qa.ask(q)
    with qa.db._engine.connect() as c:
        gold_df = pd.read_sql(text(gold), c)
    passed = res["data"] is not None and norm(res["data"]) == norm(gold_df)
    ok += passed
    print(("PASS" if passed else "FAIL"), "|", q)
print(f"\nExecution accuracy: {ok}/{len(TESTS)} = {ok/len(TESTS):.0%}")
