from datetime import datetime
from db import connect

def check_alerts(alert_percent=2):
    conn = connect()
    cur = conn.cursor()
    messages = []

    cur.execute("SELECT id, title FROM products")
    products_db = cur.fetchall()

    for product in products_db:
        pid = product["id"]
        title = product["title"]

        cur.execute(
            "SELECT price FROM price_history WHERE product_id = %s "
            "ORDER BY checked_at DESC, id DESC LIMIT 2",
            (pid,)
        )
        rows = cur.fetchall()

        if len(rows) < 2:
            continue

        new_price = float(rows[0]["price"])
        old_price = float(rows[1]["price"])
        percent = (new_price - old_price) / old_price * 100

        if abs(percent) >= alert_percent:
            cur.execute(
                "INSERT INTO alerts (product_id, old_price, new_price, change_pct, created_at) "
                "VALUES (%s, %s, %s, %s, %s)",
                (pid, old_price, new_price, round(percent, 2), datetime.now())
            )
            word = "DROP" if percent < 0 else "RISE"
            messages.append(f"{word}: {title[:35]}  {old_price} -> {new_price}  ({percent:+.1f}%)")

    cur.close()
    conn.close()
    return messages