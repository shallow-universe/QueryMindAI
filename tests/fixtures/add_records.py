import random
import sqlite3
import uuid

from contextlib import closing
from datetime import date, timedelta

from src.config import DATABASE_PATH


def add_records():
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            "Database not found. Run create_database.py first."
        )

    with closing(sqlite3.connect(DATABASE_PATH)) as conn:
        conn.execute("PRAGMA foreign_keys = ON")

        try:
            with conn:
                cursor = conn.cursor()

                # Step 1: Insert 10 customers
                customer_ids = []

                first_names = [
                    "Aarav", "Riya", "Kabir", "Ananya", "Ishaan",
                    "Meera", "Arjun", "Diya", "Vivaan", "Sara"
                ]

                last_names = [
                    "Sharma", "Patel", "Verma", "Gupta", "Singh",
                    "Mehta", "Rao", "Khan", "Joshi", "Kapoor"
                ]

                cities = [
                    "Indore", "Bhopal", "Mumbai", "Delhi", "Pune",
                    "Jaipur", "Bengaluru", "Hyderabad",
                    "Chennai", "Kolkata"
                ]

                for _ in range(10):
                    name = (
                        f"{random.choice(first_names)} "
                        f"{random.choice(last_names)}"
                    )

                    email = f"customer_{uuid.uuid4().hex[:12]}@example.com"
                    city = random.choice(cities)

                    join_date = (
                        date.today()
                        - timedelta(days=random.randint(1, 1000))
                    ).isoformat()

                    cursor.execute("""
                        INSERT INTO customers
                        (name, email, city, join_date)
                        VALUES (?, ?, ?, ?)
                    """, (name, email, city, join_date))

                    customer_ids.append(cursor.lastrowid)

                # Step 2: Insert 10 products
                product_ids = []

                product_data = [
                    ("Wireless Mouse", "Electronics", 599),
                    ("Mechanical Keyboard", "Electronics", 2499),
                    ("USB-C Cable", "Accessories", 299),
                    ("Laptop Stand", "Accessories", 899),
                    ("Bluetooth Speaker", "Electronics", 1799),
                    ("Water Bottle", "Home", 499),
                    ("Office Chair", "Furniture", 5499),
                    ("Notebook", "Stationery", 99),
                    ("Smart Watch", "Electronics", 3999),
                    ("Backpack", "Fashion", 1299)
                ]

                for name, category, price in product_data:
                    cursor.execute("""
                        INSERT INTO products (name, category, price)
                        VALUES (?, ?, ?)
                    """, (name, category, price))

                    product_ids.append(cursor.lastrowid)

                # Step 3: Insert 10 orders
                order_ids = []

                for customer_id in customer_ids:
                    order_date = (
                        date.today()
                        - timedelta(days=random.randint(0, 180))
                    ).isoformat()

                    cursor.execute("""
                        INSERT INTO orders
                        (customer_id, order_date, total_amount)
                        VALUES (?, ?, ?)
                    """, (customer_id, order_date, 0))

                    order_ids.append(cursor.lastrowid)

                # Step 4: Insert order items
                for order_id, product_id in zip(order_ids, product_ids):
                    cursor.execute("""
                        SELECT price
                        FROM products
                        WHERE product_id = ?
                    """, (product_id,))

                    price = cursor.fetchone()[0]
                    quantity = random.randint(1, 5)
                    subtotal = round(price * quantity, 2)

                    cursor.execute("""
                        INSERT INTO order_items
                        (order_id, product_id, quantity, subtotal)
                        VALUES (?, ?, ?, ?)
                    """, (order_id, product_id, quantity, subtotal))

                    cursor.execute("""
                        UPDATE orders
                        SET total_amount = ?
                        WHERE order_id = ?
                    """, (subtotal, order_id))

            print("Successfully inserted correlated records!")
            print(f"Customers added: {len(customer_ids)}")
            print(f"Products added: {len(product_ids)}")
            print(f"Orders added: {len(order_ids)}")
            print(f"Order items added: {len(order_ids)}")

        except sqlite3.Error as error:
            print(f"Error: {error}")
            print("No records were added.")
            raise


if __name__ == "__main__":
    add_records()