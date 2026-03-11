from flask import Flask, render_template, request, jsonify
import mysql.connector
import os
from decimal import Decimal
from datetime import datetime, date

app = Flask(__name__)

# ── MySQL Config ──────────────────────────────────────────────────────────────
db_config = {
    "host":     os.getenv("MYSQL_HOST", "mysql"),
    "user":     os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", "root"),
    "database": os.getenv("MYSQL_DB", "grocery_db"),
}

def get_db():
    return mysql.connector.connect(**db_config)

# ── Fix: convert Decimal/datetime → plain Python types ───────────────────────
def sanitize(rows):
    result = []
    for row in rows:
        clean = {}
        for k, v in row.items():
            if isinstance(v, Decimal):
                clean[k] = float(v)
            elif isinstance(v, (datetime, date)):
                clean[k] = str(v)
            else:
                clean[k] = v
        result.append(clean)
    return result

# ── DB Init ───────────────────────────────────────────────────────────────────
def init_db():
    conn = get_db()
    cur  = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id          INT AUTO_INCREMENT PRIMARY KEY,
            name        VARCHAR(200)   NOT NULL,
            category    VARCHAR(100),
            price       DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
            stock       INT            DEFAULT 0,
            unit        VARCHAR(50)    DEFAULT 'piece',
            description TEXT,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id          INT AUTO_INCREMENT PRIMARY KEY,
            customer    VARCHAR(200)   NOT NULL,
            phone       VARCHAR(20),
            items       TEXT,
            total       DECIMAL(10,2)  DEFAULT 0.00,
            order_time  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status      VARCHAR(50)    DEFAULT 'Confirmed'
        )
    """)
    conn.commit()
    cur.close()
    conn.close()


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    conn = get_db()
    cur  = conn.cursor(dictionary=True)

    cur.execute("SELECT * FROM products ORDER BY created_at DESC")
    products = sanitize(cur.fetchall())

    cur.execute("SELECT * FROM orders ORDER BY order_time DESC LIMIT 50")
    orders = sanitize(cur.fetchall())

    cur.close()
    conn.close()
    return render_template("index.html", products=products, orders=orders)


@app.route("/add_product", methods=["POST"])
def add_product():
    name     = request.form.get("name", "").strip()
    category = request.form.get("category", "")
    price    = request.form.get("price", 0)
    stock    = request.form.get("stock", 0)
    unit     = request.form.get("unit", "piece")
    desc     = request.form.get("desc", "")

    if not name or not price:
        return jsonify({"error": "Name and price are required"}), 400

    conn = get_db()
    cur  = conn.cursor()
    cur.execute(
        "INSERT INTO products (name, category, price, stock, unit, description) VALUES (%s,%s,%s,%s,%s,%s)",
        (name, category, float(price), int(stock), unit, desc)
    )
    conn.commit()
    new_id = cur.lastrowid
    cur.close()
    conn.close()
    return jsonify({"message": f"Product '{name}' added!", "id": new_id})


@app.route("/restock", methods=["POST"])
def restock():
    prod_id = request.form.get("id")
    qty     = request.form.get("qty", 0)
    conn = get_db()
    cur  = conn.cursor()
    cur.execute("UPDATE products SET stock = stock + %s WHERE id = %s", (int(qty), int(prod_id)))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": f"Restocked by {qty}"})


@app.route("/delete_product", methods=["POST"])
def delete_product():
    prod_id = request.form.get("id")
    conn = get_db()
    cur  = conn.cursor()
    cur.execute("DELETE FROM products WHERE id = %s", (int(prod_id),))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": "Product deleted"})


@app.route("/place_order", methods=["POST"])
def place_order():
    customer = request.form.get("customer", "").strip()
    phone    = request.form.get("phone", "")
    items    = request.form.get("items", "")
    total    = request.form.get("total", 0)

    if not customer:
        return jsonify({"error": "Customer name required"}), 400

    conn = get_db()
    cur  = conn.cursor()
    cur.execute(
        "INSERT INTO orders (customer, phone, items, total) VALUES (%s,%s,%s,%s)",
        (customer, phone, items, float(total))
    )
    conn.commit()
    order_id = cur.lastrowid
    cur.close()
    conn.close()
    return jsonify({"message": f"Order #{order_id} placed!", "order_id": order_id})


@app.route("/get_products")
def get_products():
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM products ORDER BY name")
    products = sanitize(cur.fetchall())
    cur.close()
    conn.close()
    return jsonify(products)


@app.route("/get_orders")
def get_orders():
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM orders ORDER BY order_time DESC")
    orders = sanitize(cur.fetchall())
    cur.close()
    conn.close()
    return jsonify(orders)


# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
