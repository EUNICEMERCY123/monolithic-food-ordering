
from flask import Flask, request, render_template_string
import sqlite3
import uuid

app = Flask(__name__)

# Connect to database
def get_db():
    return sqlite3.connect("food.db")

# Create database tables
def initialize_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            food_name TEXT,
            price REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            food_name TEXT,
            price REAL
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM menu")

    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO menu (food_name, price) VALUES (?, ?)",
            [
                ("Burger", 120),
                ("Pizza", 250),
                ("Pasta", 180),
                ("Sandwich", 100),
                ("Fried Rice", 150)
            ]
        )

    conn.commit()
    conn.close()


# Display food menu
@app.route("/")
def home():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM menu")
    foods = cursor.fetchall()

    conn.close()

    return render_template_string("""
    <h1>Online Food Ordering System</h1>
    <h2>Available Menu</h2>

    <form action="/order" method="POST">
        {% for food in foods %}
            <input type="radio" name="food_id"
                   value="{{ food[0] }}" required>
            {{ food[1] }} - Rs. {{ food[2] }}
            <br><br>
        {% endfor %}

        <button type="submit">Select Food</button>
    </form>
    """, foods=foods)


# Confirm order
@app.route("/order", methods=["POST"])
def place_order():
    food_id = request.form.get("food_id")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT food_name, price FROM menu WHERE id = ?",
        (food_id,)
    )

    food = cursor.fetchone()

    if food is None:
        conn.close()
        return "Invalid food selection", 400

    food_name, price = food

    order_id = "ORD-" + uuid.uuid4().hex[:6].upper()

    cursor.execute(
        "INSERT INTO orders VALUES (?, ?, ?)",
        (order_id, food_name, price)
    )

    conn.commit()
    conn.close()

    return render_template_string("""
        <h1>Order Confirmed!</h1>
        <h3>Food: {{ food_name }}</h3>
        <h3>Price: Rs. {{ price }}</h3>
        <h2>Order Number: {{ order_id }}</h2>
        <a href="/">Order Again</a>
    """, food_name=food_name,
         price=price, order_id=order_id)


if __name__ == "__main__":
    initialize_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
