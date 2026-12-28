import pandas as pd
import random
import requests
from datetime import datetime, timedelta
from db import connect

api_url = "https://fakestoreapi.com"

OFFLINE_SAMPLE = [
    {"id": 1, "title": "Fjallraven Backpack", "price": 109.95, "category": "men's clothing"},
    {"id": 2, "title": "Mens Casual T-Shirt", "price": 22.30, "category": "men's clothing"},
    {"id": 3, "title": "Mens Cotton Jacket", "price": 55.99, "category": "men's clothing"},
    {"id": 4, "title": "Mens Casual Slim Fit", "price": 15.99, "category": "men's clothing"},
    {"id": 5, "title": "John Hardy Gold & Silver Bracelet", "price": 695.00, "category": "jewelery"},
    {"id": 6, "title": "Solid Gold Petite Micropave", "price": 168.00, "category": "jewelery"},
    {"id": 7, "title": "White Gold Plated Princess Ring", "price": 9.99, "category": "jewelery"},
    {"id": 8, "title": "Pierced Owl Rose Gold Earrings", "price": 10.99, "category": "jewelery"},
    {"id": 9, "title": "WD 2TB External Hard Drive", "price": 64.00, "category": "electronics"},
    {"id": 10, "title": "SanDisk SSD PLUS 1TB Internal SSD", "price": 109.00, "category": "electronics"},
    {"id": 11, "title": "Silicon Power 256GB SSD", "price": 109.00, "category": "electronics"},
    {"id": 12, "title": "Samsung 49-Inch Curved Gaming Monitor", "price": 999.99, "category": "electronics"},
    {"id": 13, "title": "BIYLACLESEN Women's 3-in-1 Snowboard Jacket", "price": 56.99, "category": "women's clothing"},
    {"id": 14, "title": "Lock and Love Women's Faux Leather Jacket", "price": 29.95, "category": "women's clothing"},
    {"id": 15, "title": "MBJ Women's Solid Short Sleeve Boat Neck V", "price": 9.85, "category": "women's clothing"},
]


def fetch_products():
    try:
        r = requests.get(f"{api_url}/products", timeout=15)
        r.raise_for_status()
        data = r.json()
    except (requests.RequestException, ValueError):
        print("API down - offline data")
        data = OFFLINE_SAMPLE
    return pd.DataFrame(data)

def clean(data):
    
    cleaned=[]
    for p in data.to_dict("records"):
        product={}
        product["id"]=int(p["id"])
        product["title"]=p["title"].strip()

        if "category" in p:
            product["category"]=p["category"].strip()
        else:
            product["category"]="unknown"

        product["price"]=round(float(p["price"]),2)
        cleaned.append(product)

    return pd.DataFrame(cleaned)


def simulate_price_changes(df):
    
    df["price"]=df["price"].apply(lambda x:round(x*random.uniform(0.92 , 1.08 ),2))
    return df



def store_prices(df):
    conn = connect()
    cur= conn.cursor()
    now=datetime.now()

    for p in df.to_dict("records"):
        cur.execute(
            "INSERT IGNORE INTO products (id , title ,category) VALUES(%s , %s , %s)",
            (p["id"], p["title"],p["category"])
        )
        cur.execute(
             "INSERT IGNORE INTO price_history (product_id , price , checked_at) VALUES(%s , %s , %s)",
            (p["id"], p["price"],now)
        )
    conn.commit()
    cur.close()
    conn.close()
    print(f"{len(df)} price saved")

def backfill(df, days=14):
    conn = connect()
    cur=conn.cursor()
    rng = random.Random(42)
    records= df.to_dict("records") if hasattr (df , "to_dict") else df

    for day in range(1, days+1):
        date_time=datetime.now ()- timedelta(days=day)

        for p in records:
            # the product must exist before its price can be saved
            cur.execute(
                "INSERT IGNORE INTO products (id, title, category) VALUES (%s, %s, %s)",
                (p["id"], p["title"], p["category"])
            )
            change = rng.uniform(0.95 , 1.05)
            price =round(p["price"]*change , 2)

            cur.execute(
                "INSERT INTO price_history(product_id , price , checked_at) VALUES (%s ,%s , %s)",
                (p["id"],price , date_time)
            )
    conn.commit()
    cur.close()
    conn.close()
    print(f"{len(df)*days} rows backfilled")