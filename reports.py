import pandas as pd
from db import run_query

# Joins each product with only its most recent price
LATEST_PRICE_JOIN = """
    FROM products p
    JOIN (
        SELECT ph1.product_id, ph1.price
        FROM price_history ph1
        JOIN (
            SELECT product_id, MAX(checked_at) AS max_checked_at
            FROM price_history
            GROUP BY product_id
        ) latest
          ON ph1.product_id = latest.product_id
         AND ph1.checked_at = latest.max_checked_at
    ) ph ON ph.product_id = p.id
"""


def to_dataframe(rows, columns):
    """Returns a DataFrame that has the right columns even when there are no rows."""
    return pd.DataFrame(rows, columns=columns)


def price_summary():
    """Latest price of each product."""
    sql = f"""
        SELECT p.id, p.title, p.category, ph.price AS current_price
        {LATEST_PRICE_JOIN}
        ORDER BY p.id
    """
    return to_dataframe(run_query(sql), ["id", "title", "category", "current_price"])


def category_summary():
    """Total products and average, lowest and highest current price per category."""
    sql = f"""
        SELECT
            p.category,
            COUNT(*) AS total_products,
            ROUND(AVG(ph.price), 2) AS avg_price,
            MIN(ph.price) AS min_price,
            MAX(ph.price) AS max_price
        {LATEST_PRICE_JOIN}
        GROUP BY p.category
        ORDER BY total_products DESC
    """
    columns = ["category", "total_products", "avg_price", "min_price", "max_price"]
    return to_dataframe(run_query(sql), columns)


def recent_alerts(limit=20):
    """Most recent price alerts with the product name."""
    sql = f"""
        SELECT
            a.id,
            p.title AS product,
            a.old_price,
            a.new_price,
            a.change_percent,
            a.created_at
        FROM alerts a
        JOIN products p ON a.product_id = p.id
        ORDER BY a.created_at DESC, a.id DESC
        LIMIT {int(limit)}
    """
    columns = ["id", "product", "old_price", "new_price", "change_percent", "created_at"]
    return to_dataframe(run_query(sql), columns)


def price_history(product_id=None):
    """Price history of one product, or of all products if no id is given."""
    where = "" if product_id is None else "WHERE ph.product_id = %s"
    params = None if product_id is None else (int(product_id),)
    sql = f"""
        SELECT
            ph.id,
            p.title AS product,
            ph.price,
            ph.checked_at AS recorded_at
        FROM price_history ph
        JOIN products p ON ph.product_id = p.id
        {where}
        ORDER BY ph.checked_at
    """
    return to_dataframe(run_query(sql, params), ["id", "product", "price", "recorded_at"])