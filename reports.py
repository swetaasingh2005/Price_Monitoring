from db import run_query

def price_summary():
    return run_query("""
        SELECT p.id, p.title, p.category,
               COUNT(h.id) AS checks,
               (SELECT price FROM price_history WHERE product_id = p.id
                ORDER BY checked_at DESC, id DESC LIMIT 1) AS current,
               MIN(h.price) AS lowest,
               MAX(h.price) AS highest,
               ROUND(AVG(h.price), 2) AS average,
               ROUND((MAX(h.price) - MIN(h.price)) * 100 / MIN(h.price), 2) AS swing_pct
        FROM products p JOIN price_history h ON h.product_id = p.id
        GROUP BY p.id, p.title, p.category
        ORDER BY p.id
    """)

def category_summary():
    return run_query("""
        SELECT p.category, COUNT(DISTINCT p.id) AS products,
               ROUND(AVG(h.price), 2) AS average_price
        FROM products p JOIN price_history h ON h.product_id = p.id
        GROUP BY p.category
        ORDER BY average_price DESC
    """)

def recent_alerts():
    return run_query("""
        SELECT a.created_at, p.title, a.old_price, a.new_price, a.change_pct
        FROM alerts a JOIN products p ON p.id = a.product_id
        ORDER BY a.created_at DESC, a.id DESC
        LIMIT 50
    """)

def price_history(product_id):
    return run_query(
        "SELECT checked_at, price FROM price_history WHERE product_id = %s ORDER BY checked_at, id",
        (product_id,)
    )


