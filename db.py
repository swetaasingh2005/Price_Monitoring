import pymysql
from decimal import Decimal

def connect():
    return pymysql.connect(
        host="gateway01.ap-northeast-1.prod.aws.tidbcloud.com",
        port=4000,
        user="DWW2b3jnXgjYM2A.root",
        password="sLltNKK9dCn7WOtb",
        database="retail",
        cursorclass=pymysql.cursors.DictCursor,
         ssl_verify_cert=True,
        ssl_verify_identity=True

    )

def set_up():
    
    conn=connect()
    cur = conn.cursor()
    
    # 1. Create products table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INT PRIMARY KEY,
        title VARCHAR(255) NOT NULL,
        category VARCHAR(100)
    )""")

    # 2. Create price_history table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS price_history (
        id INT AUTO_INCREMENT PRIMARY KEY,
        product_id INT NOT NULL,
        price DECIMAL(10,2) NOT NULL,
        checked_at DATETIME NOT NULL
    )""")

    # 3. Create alerts table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        id INT AUTO_INCREMENT PRIMARY KEY,
        product_id INT NOT NULL,
        old_price DECIMAL(10,2),
        new_price DECIMAL(10,2),
        change_percent DECIMAL(10,2),
        created_at DATETIME NOT NULL,
        message VARCHAR(500)
        
    )""")

    # Fix column names in an alerts table created by the old code
    cur.execute("SHOW COLUMNS FROM alerts")
    columns = [row["Field"] for row in cur.fetchall()]
    if "change_pct" in columns:
        cur.execute("ALTER TABLE alerts CHANGE change_pct change_percent DECIMAL(10,2)")
    if "messege" in columns:
        cur.execute("ALTER TABLE alerts CHANGE messege message VARCHAR(500)")

    conn.commit()
    cur.close()
    conn.close()



def run_query(sql, params=None):
    conn=connect()
    cur=conn.cursor()
    cur.execute(sql, params)
    rows=cur.fetchall()
    conn.commit()   # saves INSERT / UPDATE / DELETE
    cur.close()
    conn.close()



    for row in rows:
        for key in row:
            if isinstance(row[key],Decimal):
               row[key]=float(row[key])
    return rows

              

def delete_all_data():
    conn=connect()
    cur= conn.cursor()
    cur.execute("Delete from alerts")
    cur.execute("Delete from price_history")
    cur.execute("Delete from products")
    conn.commit()
    cur.close()
    conn.close()
    print("All data deleted")