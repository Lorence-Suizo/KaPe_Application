"""storage.py - JSON file reading and writing shared by all modules."""

import json
import os

# KAPE_DATA_DIR lets the data files live somewhere else (used for testing).
BASE_DIR = os.environ.get("KAPE_DATA_DIR") or os.path.dirname(os.path.abspath(__file__))

PRODUCTS_FILE = os.path.join(BASE_DIR, "products.json")
ORDERS_FILE = os.path.join(BASE_DIR, "orders.json")
TRANSACTIONS_FILE = os.path.join(BASE_DIR, "transactions.json")

DEFAULT_PRODUCTS = [
    {"code": "P001", "name": "Iced Coffee", "price": 100.0, "stock": 20, "available": True},
    {"code": "P002", "name": "Caffe Latte", "price": 120.0, "stock": 20, "available": True},
    {"code": "P003", "name": "Cappuccino", "price": 120.0, "stock": 15, "available": True},
    {"code": "P004", "name": "Caramel Macchiato", "price": 140.0, "stock": 15, "available": True},
    {"code": "P005", "name": "Mocha", "price": 130.0, "stock": 12, "available": True},
    {"code": "P006", "name": "Matcha Latte", "price": 150.0, "stock": 10, "available": True},
]


class StorageError(Exception):
    """Raised when a data file is malformed or cannot be read/written."""


def save_data(filename, data):
    """Write data to a JSON file, creating or replacing it."""
    try:
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
    except OSError as error:
        raise StorageError(f"Could not write {os.path.basename(filename)}: {error}") from error


def load_data(filename):
    """Load records from a JSON file. A missing file returns an empty list.
    Malformed JSON is reported with a StorageError instead of being ignored."""
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError as error:
        raise StorageError(f"{os.path.basename(filename)} is malformed: {error}") from error
    except OSError as error:
        raise StorageError(f"Could not read {os.path.basename(filename)}: {error}") from error


def initialize_files():
    """Create any missing data files (products are seeded with sample items)."""
    if not os.path.exists(PRODUCTS_FILE):
        save_data(PRODUCTS_FILE, DEFAULT_PRODUCTS)
    if not os.path.exists(ORDERS_FILE):
        save_data(ORDERS_FILE, [])
    if not os.path.exists(TRANSACTIONS_FILE):
        save_data(TRANSACTIONS_FILE, [])


def next_id(records, key, prefix):
    """Return the next ID such as ORD-0004, based on the highest existing number."""
    highest = 0
    for record in records:
        number = str(record.get(key, "")).split("-")[-1]
        if number.isdigit() and int(number) > highest:
            highest = int(number)
    return f"{prefix}-{highest + 1:04d}"
