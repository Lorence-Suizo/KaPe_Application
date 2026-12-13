import os
import secrets
import sqlite3
from datetime import datetime

from accounts import User
from ordering import ORDER_TYPES, CartItem, Customer, Product, create_order

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kape.db")
SCHEMA_VERSION = 3
NOT_ENOUGH = ("Sorry, we don't have enough ingredients for this order. "
              "Please reduce the quantities or remove a drink.")

DEFAULT_PRODUCTS = [
    ("P001", "Iced Coffee", 100.0,
     "Chilled espresso poured over ice and served black. A clean, strong coffee with no milk.",
     "Lactose-free (no milk)", "None listed", "Iced"),
    ("P002", "Caffe Latte", 120.0,
     "Espresso with steamed milk and a light layer of foam. Smooth and mellow.",
     "Contains lactose (milk)", "Milk", "Hot,Iced"),
    ("P003", "Cappuccino", 120.0,
     "Equal parts espresso, steamed milk and thick milk foam. Bold and creamy.",
     "Contains lactose (milk)", "Milk", "Hot"),
    ("P004", "Caramel Macchiato", 140.0,
     "Vanilla-flavored steamed milk marked with espresso and finished with a caramel drizzle.",
     "Contains lactose (milk)", "Milk", "Hot,Iced"),
    ("P005", "Mocha", 130.0,
     "Espresso, steamed milk and chocolate sauce.",
     "Contains lactose (milk)", "Milk", "Hot,Iced"),
    ("P006", "Matcha Latte", 150.0,
     "Ceremonial-style matcha whisked with steamed soy milk. Earthy and lightly sweet.",
     "Lactose-free (made with soy milk)", "Soy", "Hot,Iced"),
]

DEFAULT_INGREDIENTS = [
    ("Coffee beans", "g", 2000, 200),
    ("Milk", "ml", 6000, 800),
    ("Soy milk", "ml", 3000, 400),
    ("Ice", "g", 4000, 500),
    ("Cups", "pcs", 100, 15),
    ("Syrup", "ml", 600, 80),
    ("Chocolate", "ml", 500, 60),
    ("Matcha powder", "g", 150, 20),
]

DEFAULT_RECIPES = {
    "P001": [("Coffee beans", 18), ("Ice", 150), ("Cups", 1)],
    "P002": [("Coffee beans", 18), ("Milk", 200), ("Cups", 1)],
    "P003": [("Coffee beans", 18), ("Milk", 150), ("Cups", 1)],
    "P004": [("Coffee beans", 18), ("Milk", 200), ("Syrup", 30), ("Cups", 1)],
    "P005": [("Coffee beans", 18), ("Milk", 180), ("Chocolate", 30), ("Cups", 1)],
    "P006": [("Matcha powder", 4), ("Soy milk", 220), ("Cups", 1)],
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_salt TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    full_name TEXT NOT NULL,
    contact TEXT NOT NULL,
    address TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS products (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    price REAL NOT NULL CHECK (price >= 0),
    description TEXT NOT NULL DEFAULT '',
    lactose TEXT NOT NULL DEFAULT '',
    allergens TEXT NOT NULL DEFAULT '',
    temperatures TEXT NOT NULL DEFAULT 'Hot,Iced'
);
CREATE TABLE IF NOT EXISTS ingredients (
    ingredient_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    unit TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity >= 0),
    reorder_level INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS product_ingredients (
    product_code TEXT NOT NULL REFERENCES products(code),
    ingredient_id INTEGER NOT NULL REFERENCES ingredients(ingredient_id),
    amount INTEGER NOT NULL CHECK (amount > 0),
    PRIMARY KEY (product_code, ingredient_id)
);
CREATE TABLE IF NOT EXISTS orders (
    order_no INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT NOT NULL UNIQUE,
    reference_number TEXT NOT NULL UNIQUE,
    user_id INTEGER REFERENCES users(user_id),
    timestamp TEXT NOT NULL,
    order_type TEXT NOT NULL,
    customer_name TEXT NOT NULL DEFAULT '',
    customer_contact TEXT NOT NULL DEFAULT '',
    customer_address TEXT NOT NULL DEFAULT '',
    subtotal REAL NOT NULL,
    vat REAL NOT NULL,
    delivery_fee REAL NOT NULL,
    total REAL NOT NULL,
    payment_method TEXT NOT NULL,
    payment_status TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending'
);
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT NOT NULL REFERENCES orders(order_id),
    code TEXT NOT NULL REFERENCES products(code),
    name TEXT NOT NULL,
    size TEXT NOT NULL,
    temperature TEXT NOT NULL,
    price REAL NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0)
);
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL REFERENCES orders(order_id),
    timestamp TEXT NOT NULL,
    amount REAL NOT NULL,
    payment_method TEXT NOT NULL
);
"""


class DatabaseError(Exception):
    pass


class Connection:
    def __init__(self, path):
        self.path = path
        self.conn = None

    def __enter__(self):
        try:
            self.conn = sqlite3.connect(self.path)
            self.conn.row_factory = sqlite3.Row
            self.conn.execute("PRAGMA foreign_keys = ON")
        except sqlite3.Error as error:
            raise DatabaseError(f"Database error: {error}") from error
        return self.conn

    def __exit__(self, error_type, error, trace):
        try:
            if error_type is None:
                self.conn.commit()
            else:
                self.conn.rollback()
        except sqlite3.Error as db_error:
            raise DatabaseError(f"Database error: {db_error}") from db_error
        finally:
            self.conn.close()
        if error_type is not None and issubclass(error_type, sqlite3.Error):
            raise DatabaseError(f"Database error: {error}") from error
        return False


class Repository:
    def __init__(self, path=DB_FILE):
        self._path = path

    def connect(self):
        return Connection(self._path)

    def create_schema(self):
        with self.connect() as conn:
            conn.executescript(SCHEMA)
            conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")


class ProductRepository(Repository):
    SELECT = """SELECT p.code, p.name, p.price, p.description, p.lactose, p.allergens,
                       p.temperatures,
                       COALESCE((SELECT MIN(i.quantity / r.amount)
                                 FROM product_ingredients r
                                 JOIN ingredients i ON i.ingredient_id = r.ingredient_id
                                 WHERE r.product_code = p.code), 0) AS servings
                FROM products p"""

    def initialize(self):
        self.create_schema()
        with self.connect() as conn:
            if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
                conn.executemany(
                    "INSERT INTO products (code, name, price, description, lactose, allergens, "
                    "temperatures) VALUES (?, ?, ?, ?, ?, ?, ?)", DEFAULT_PRODUCTS)
                conn.executemany(
                    "INSERT INTO ingredients (name, unit, quantity, reorder_level) "
                    "VALUES (?, ?, ?, ?)", DEFAULT_INGREDIENTS)
                ids = {row["name"]: row["ingredient_id"]
                       for row in conn.execute("SELECT ingredient_id, name FROM ingredients")}
                for code, recipe in DEFAULT_RECIPES.items():
                    conn.executemany(
                        "INSERT INTO product_ingredients (product_code, ingredient_id, amount) "
                        "VALUES (?, ?, ?)", [(code, ids[name], amount) for name, amount in recipe])

    def build(self, r):
        return Product(r["code"], r["name"], r["price"], r["servings"], r["description"],
                       r["lactose"], r["allergens"], r["temperatures"])

    def all(self):
        with self.connect() as conn:
            rows = conn.execute(self.SELECT + " ORDER BY p.code").fetchall()
        return [self.build(r) for r in rows]

    def find(self, code):
        with self.connect() as conn:
            r = conn.execute(self.SELECT + " WHERE p.code = ?", (code,)).fetchone()
        return None if r is None else self.build(r)

    def recipe(self, code):
        with self.connect() as conn:
            rows = conn.execute("SELECT i.name, i.unit, r.amount FROM product_ingredients r "
                                "JOIN ingredients i ON i.ingredient_id = r.ingredient_id "
                                "WHERE r.product_code = ? ORDER BY i.name", (code,)).fetchall()
        return [tuple(row) for row in rows]

    def ingredient_levels(self):
        with self.connect() as conn:
            rows = conn.execute("SELECT name, unit, quantity, reorder_level FROM ingredients "
                                "ORDER BY name").fetchall()
        return [tuple(row) for row in rows]

    def can_make(self, quantities):
        needed = {}
        with self.connect() as conn:
            for code, quantity in quantities.items():
                for row in conn.execute("SELECT ingredient_id, amount FROM product_ingredients "
                                        "WHERE product_code = ?", (code,)):
                    needed[row["ingredient_id"]] = needed.get(row["ingredient_id"], 0) \
                        + row["amount"] * quantity
            for ingredient_id, amount in needed.items():
                on_hand = conn.execute("SELECT quantity FROM ingredients WHERE ingredient_id = ?",
                                       (ingredient_id,)).fetchone()
                if on_hand is None or on_hand["quantity"] < amount:
                    return False
        return bool(needed)


class UserRepository(Repository):
    def add(self, username, salt, password_hash, full_name, contact, address):
        with self.connect() as conn:
            taken = conn.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone()
            if taken is not None:
                raise ValueError("Username is already taken")
            cursor = conn.execute(
                "INSERT INTO users (username, password_salt, password_hash, full_name, "
                "contact, address) VALUES (?, ?, ?, ?, ?, ?)",
                (username, salt, password_hash, full_name, contact, address))
            user_id = cursor.lastrowid
        return User(user_id, username, full_name, contact, address)

    def find_credentials(self, username):
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if row is None:
            return None
        user = User(row["user_id"], row["username"], row["full_name"], row["contact"],
                    row["address"])
        return user, row["password_salt"], row["password_hash"]

    def update_password(self, user_id, salt, password_hash):
        with self.connect() as conn:
            conn.execute("UPDATE users SET password_salt = ?, password_hash = ? "
                         "WHERE user_id = ?", (salt, password_hash, user_id))


class OrderRepository(Repository):
    def add(self, order):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        customer = order.customer

        with self.connect() as conn:
            while True:
                reference_number = f"KAPE-{secrets.token_hex(12).upper()}"
                exists = conn.execute("SELECT 1 FROM orders WHERE reference_number = ?",
                                      (reference_number,)).fetchone()
                if exists is None:
                    break

            row = conn.execute("SELECT seq FROM sqlite_sequence WHERE name = 'orders'").fetchone()
            order_no = (row[0] if row else 0) + 1
            order_id = f"ORD-{order_no:04d}"

            conn.execute(
                """INSERT INTO orders
                   (order_no, order_id, reference_number, user_id, timestamp,
                    order_type, customer_name, customer_contact, customer_address,
                    subtotal, vat, delivery_fee, total, payment_method, payment_status)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (order_no, order_id, reference_number, order.user_id, timestamp,
                 order.order_type, customer.name, customer.contact, customer.address,
                 order.subtotal(), order.vat(), order.delivery_fee(), order.total(),
                 order.payment_method, order.payment_status()))

            for item in order.items:
                conn.execute(
                    """INSERT INTO order_items
                       (order_id, code, name, size, temperature, price, quantity)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (order_id, item.code, item.name, item.size, item.temperature,
                     item.unit_price, item.quantity))

                for part in conn.execute(
                        "SELECT ingredient_id, amount FROM product_ingredients "
                        "WHERE product_code = ?", (item.code,)).fetchall():
                    cursor = conn.execute(
                        """UPDATE ingredients
                           SET quantity = quantity - ?
                           WHERE ingredient_id = ? AND quantity >= ?""",
                        (part["amount"] * item.quantity, part["ingredient_id"],
                         part["amount"] * item.quantity))
                    if cursor.rowcount == 0:
                        raise ValueError(NOT_ENOUGH)

            conn.execute(
                """INSERT INTO transactions
                   (transaction_id, order_id, timestamp, amount, payment_method)
                   VALUES (?, ?, ?, ?, ?)""",
                (f"TXN-{reference_number}", order_id, timestamp,
                 order.total(), order.payment_method))

        order.order_id = order_id
        order.reference_number = reference_number
        order.timestamp = timestamp
        return reference_number

    def find_by_reference_number(self, reference_number):
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM orders WHERE reference_number = ?",
                               (reference_number,)).fetchone()
            if row is None:
                return None
            item_rows = conn.execute("SELECT * FROM order_items WHERE order_id = ? ORDER BY id",
                                     (row["order_id"],)).fetchall()
        items = [CartItem(r["code"], r["name"], r["price"], r["quantity"], r["size"],
                          r["temperature"]) for r in item_rows]
        customer = Customer(row["customer_name"], row["customer_contact"], row["customer_address"])
        order = create_order(row["order_type"], items, row["payment_method"], customer,
                             row["user_id"])
        order.order_id = row["order_id"]
        order.reference_number = row["reference_number"]
        order.timestamp = row["timestamp"]
        order.status = row["status"]
        return order

    def list_for_user(self, user_id):
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT reference_number, timestamp, order_type, total, status FROM orders "
                "WHERE user_id = ? ORDER BY order_no DESC", (user_id,)).fetchall()
        return [tuple(row) for row in rows]

    def update_customer(self, order, user_id):
        with self.connect() as conn:
            cursor = conn.execute(
                "UPDATE orders SET customer_name = ?, customer_contact = ?, customer_address = ? "
                "WHERE order_id = ? AND user_id = ? AND status = 'Pending'",
                (order.customer.name, order.customer.contact, order.customer.address,
                 order.order_id, user_id))
            if cursor.rowcount == 0:
                raise ValueError("Only your own Pending orders can be edited")

    def cancel(self, order, user_id):
        with self.connect() as conn:
            cursor = conn.execute(
                """UPDATE orders SET status = 'Cancelled'
                   WHERE order_id = ? AND user_id = ? AND status = 'Pending'""",
                (order.order_id, user_id))
            if cursor.rowcount == 0:
                raise ValueError("Only your own Pending orders can be cancelled")
            for item in order.items:
                for part in conn.execute(
                        "SELECT ingredient_id, amount FROM product_ingredients "
                        "WHERE product_code = ?", (item.code,)).fetchall():
                    conn.execute("UPDATE ingredients SET quantity = quantity + ? "
                                 "WHERE ingredient_id = ?",
                                 (part["amount"] * item.quantity, part["ingredient_id"]))
        order.status = "Cancelled"

    def delete(self, order_id, user_id):
        with self.connect() as conn:
            found = conn.execute(
                "SELECT 1 FROM orders WHERE order_id = ? AND user_id = ? AND status = 'Cancelled'",
                (order_id, user_id)).fetchone()
            if found is None:
                raise ValueError("Only your own Cancelled orders can be deleted")
            conn.execute("DELETE FROM transactions WHERE order_id = ?", (order_id,))
            conn.execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))
            conn.execute("DELETE FROM orders WHERE order_id = ?", (order_id,))

    def dashboard(self):
        with self.connect() as conn:
            one = lambda sql, *args: conn.execute(sql, args).fetchone()[0]
            channels = {name: (0, 0.0) for name in ORDER_TYPES}
            for row in conn.execute("SELECT order_type, COUNT(*), SUM(total) FROM orders "
                                    "WHERE status != 'Cancelled' GROUP BY order_type"):
                if row[0] in channels:
                    channels[row[0]] = (row[1], row[2])
            return {
                "total_sales": one("SELECT COALESCE(SUM(total), 0) FROM orders "
                                   "WHERE status != 'Cancelled'"),
                "completed_orders": one("SELECT COUNT(*) FROM orders WHERE status = 'Completed'"),
                "online_orders": one("SELECT COUNT(*) FROM orders "
                                     "WHERE order_type != 'In-Store' AND status != 'Cancelled'"),
                "total_products": one("SELECT COUNT(*) FROM products"),
                "sales_by_channel": [(name, count, total)
                                     for name, (count, total) in channels.items()],
                "recent": [tuple(r) for r in conn.execute(
                    "SELECT order_id, timestamp, order_type, total, payment_method FROM orders "
                    "WHERE status != 'Cancelled' ORDER BY rowid DESC LIMIT 10")],
                "best_sellers": [tuple(r) for r in conn.execute(
                    "SELECT i.name, SUM(i.quantity) AS sold FROM order_items i "
                    "JOIN orders o ON o.order_id = i.order_id WHERE o.status != 'Cancelled' "
                    "GROUP BY i.name ORDER BY sold DESC LIMIT 5")],
                "low_ingredients": [tuple(r) for r in conn.execute(
                    "SELECT name, unit, quantity FROM ingredients "
                    "WHERE quantity <= reorder_level ORDER BY quantity")],
            }