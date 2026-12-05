import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime

from ordering import ORDER_TYPES, CartItem, Customer, Product, create_order

# The database file is kept in the same folder as this code, wherever the program is run from.
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kape.db")
LOW_STOCK_THRESHOLD = 5  # products with this much stock or less appear as "low stock"

DEFAULT_PRODUCTS = [
    ("P001", "Iced Coffee", 100.0, 20), ("P002", "Caffe Latte", 120.0, 20),
    ("P003", "Cappuccino", 120.0, 15), ("P004", "Caramel Macchiato", 140.0, 15),
    ("P005", "Mocha", 130.0, 12), ("P006", "Matcha Latte", 150.0, 10),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    price REAL NOT NULL CHECK (price >= 0),
    stock INTEGER NOT NULL CHECK (stock >= 0),
    available INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS orders (
    order_no INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT NOT NULL UNIQUE,
    reference_number TEXT NOT NULL UNIQUE,
    timestamp TEXT NOT NULL,
    order_type TEXT NOT NULL,
    customer_name TEXT NOT NULL DEFAULT '',
    customer_contact TEXT NOT NULL DEFAULT '',
    customer_address TEXT NOT NULL DEFAULT '',
    subtotal REAL NOT NULL,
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
    """Raised when the database cannot be opened, read or written."""


class Repository:
    """Base class of the repositories. It only knows how to open the database safely."""

    def __init__(self, path=DB_FILE):
        self._path = path  # a different path lets the tests use a temporary database

    # @contextmanager lets us write "with self.connect() as conn:" in every method.
    # Why: the open / commit / rollback / close steps are written once here instead of
    # being repeated in every method, and a failed order is always rolled back so
    # no half-saved order or wrong stock count is left in the database.
    @contextmanager
    def connect(self):
        """Open the database; commit on success, roll back on any error."""
        try:
            conn = sqlite3.connect(self._path)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()
        except sqlite3.Error as error:
            raise DatabaseError(f"Database error: {error}") from error

    def create_schema(self):
        with self.connect() as conn:
            conn.executescript(SCHEMA)


class ProductRepository(Repository):
    def initialize(self):
        """Create the tables, and add the sample products when the database is new."""
        self.create_schema()
        with self.connect() as conn:
            if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
                conn.executemany(
                    "INSERT INTO products (code, name, price, stock) VALUES (?, ?, ?, ?)",
                    DEFAULT_PRODUCTS)

    def all(self):
        """All products as Product objects."""
        with self.connect() as conn:
            rows = conn.execute("SELECT code, name, price, stock, available FROM products "
                                "ORDER BY code").fetchall()
        return [Product(r["code"], r["name"], r["price"], r["stock"], bool(r["available"]))
                for r in rows]

    def find(self, code):
        """One Product, or None if the code does not exist."""
        for product in self.all():
            if product.code == code:
                return product
        return None


class OrderRepository(Repository):
    # ------------------------------------------------------------------ Create
    def add(self, order):
        """Save an order, its items and its transaction, and reduce stock. All or nothing.
        Fills in order.order_id, order.reference_number and order.timestamp.
        Raises ValueError if stock is not enough."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        customer = order.customer
        with self.connect() as conn:
            # Customer-facing lookup code: random and not guessable, checked to be unused.
            while True:
                reference_number = f"KAPE-{secrets.token_hex(12).upper()}"
                exists = conn.execute("SELECT 1 FROM orders WHERE reference_number = ?",
                                      (reference_number,)).fetchone()
                if exists is None:
                    break

            # AUTOINCREMENT remembers the highest number ever used (in sqlite_sequence), so an
            # internal order number is never given out again, even after the newest order is deleted.
            row = conn.execute("SELECT seq FROM sqlite_sequence WHERE name = 'orders'").fetchone()
            order_no = (row[0] if row else 0) + 1
            order_id = f"ORD-{order_no:04d}"

            conn.execute(
                """INSERT INTO orders
                   (order_no, order_id, reference_number, timestamp, order_type, customer_name,
                    customer_contact, customer_address, subtotal, delivery_fee,
                    total, payment_method, payment_status)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (order_no, order_id, reference_number, timestamp, order.order_type,
                 customer.name, customer.contact, customer.address,
                 order.subtotal, order.delivery_fee(), order.total,
                 order.payment_method, order.payment_status()))

            for item in order.items:
                conn.execute(
                    """INSERT INTO order_items
                       (order_id, code, name, size, temperature, price, quantity)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (order_id, item.code, item.name, item.size, item.temperature,
                     item.unit_price, item.quantity))

                cursor = conn.execute(
                    """UPDATE products
                       SET stock = stock - ?
                       WHERE code = ? AND stock >= ?""",
                    (item.quantity, item.code, item.quantity))

                if cursor.rowcount == 0:
                    raise ValueError(f"Insufficient stock for {item.name}")

            conn.execute(
                """INSERT INTO transactions
                   (transaction_id, order_id, timestamp, amount, payment_method)
                   VALUES (?, ?, ?, ?, ?)""",
                (f"TXN-{reference_number}", order_id, timestamp,
                 order.total, order.payment_method))

        order.order_id = order_id
        order.reference_number = reference_number
        order.timestamp = timestamp
        return reference_number

    # -------------------------------------------------------------------- Read
    def find_by_reference_number(self, reference_number):
        """The saved order as an Order object (of the right subclass), or None."""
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
        order = create_order(row["order_type"], items, row["payment_method"], customer)
        order.order_id = row["order_id"]
        order.reference_number = row["reference_number"]
        order.timestamp = row["timestamp"]
        order.status = row["status"]
        return order

    # ------------------------------------------------------------------ Update
    def update_customer(self, order):
        """Internal: save the customer details of a Pending order (call order.change_customer first)."""
        with self.connect() as conn:
            cursor = conn.execute(
                "UPDATE orders SET customer_name = ?, customer_contact = ?, customer_address = ? "
                "WHERE order_id = ? AND status = 'Pending'",
                (order.customer.name, order.customer.contact, order.customer.address,
                 order.order_id))
            if cursor.rowcount == 0:
                raise ValueError("Only Pending orders can be edited")

    def cancel(self, order):
        """Internal: mark a Pending order as Cancelled and put its items back into stock.
        order.cancel() is not needed first; the SQL itself only accepts Pending orders."""
        with self.connect() as conn:
            cursor = conn.execute(
                "UPDATE orders SET status = 'Cancelled' WHERE order_id = ? AND status = 'Pending'",
                (order.order_id,))
            if cursor.rowcount == 0:
                raise ValueError("Only Pending orders can be cancelled")
            for item in order.items:
                conn.execute("UPDATE products SET stock = stock + ? WHERE code = ?",
                             (item.quantity, item.code))
        order.status = "Cancelled"

    # ------------------------------------------------------------------ Delete
    def delete(self, order_id):
        """Internal: remove a Cancelled order (by its internal order_id) with its items and transaction."""
        with self.connect() as conn:
            conn.execute("DELETE FROM transactions WHERE order_id = ?", (order_id,))
            conn.execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))
            cursor = conn.execute("DELETE FROM orders WHERE order_id = ? AND status = 'Cancelled'",
                                  (order_id,))
            if cursor.rowcount == 0:  # nothing deleted: undo the two deletes above
                raise ValueError("Only Cancelled orders can be deleted")

    # --------------------------------------------------------------- Dashboard
    def dashboard(self):
        """Dashboard figures, calculated by SQL. Cancelled orders are excluded from sales."""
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
                "low_stock": [tuple(r) for r in conn.execute(
                    "SELECT name, stock FROM products WHERE stock <= ? ORDER BY stock",
                    (LOW_STOCK_THRESHOLD,))],
            }