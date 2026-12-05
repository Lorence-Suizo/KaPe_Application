# KaPe: Coffee Shop Ordering System

## Technical Documentation – CS 26 Exam 3 (Weeks 6–7)

## 1. Project Information

| Field | Details |
|---|---|
| Project title | KaPe: Customer-Facing Coffee Shop Ordering System |
| Student | Lorence G. Suizo |
| Course | CS 26 – Software Development Fundamentals |
| Course section | [Add course section] |
| Examination | Exam 3 – Technical Documentation |
| Development tools | Python 3, VS Code, SQLite (`sqlite3`), PyQt6 |
| Database file | `kape.db` |
| Submission date | December 4, 2026 |

## 2. System Overview, Objectives, and Requirements

### 2.1 Problem Description

Customers need a convenient way to browse coffee products, customize drinks, place orders, and receive an order receipt. Manual order recording can lead to incorrect totals, misplaced orders, and difficulty monitoring product stock. KaPe addresses these needs through a desktop ordering application developed with Python and PyQt6. SQLite stores product information, orders, order items, and transaction records.

The application supports In-Store, Online Pickup, and Online Delivery orders. It provides product selection, drink customization, cart management, checkout, and customer receipt retrieval. Customers can retrieve a saved receipt by entering the unique Reference Number printed on the receipt. The lookup does not ask for a second identifier or contact number.

The payment methods Cash and GCash are recorded as selections; the application does not connect to an actual payment gateway.

### 2.2 Intended Users

- **Customers:** Browse products, customize drinks, manage a cart, choose an order type and payment method, provide their name and contact number, check out, and retrieve their own receipt using one unique Reference Number. A delivery address is required only for Online Delivery.

KaPe has a customer-facing interface only. It does not provide a staff login, staff dashboard, or customer controls for editing, cancelling, or deleting saved orders. Customers can view receipt details but cannot modify stored order records. Stock updates, order-status processing, transaction recording, and reporting queries are internal program/database operations.

### 2.3 Objectives

1. Provide a desktop application that allows customers to place coffee shop orders.
2. Allow drinks to be customized by size and temperature.
3. Calculate item prices, order subtotals, delivery fees, and final totals.
4. Store product, order, order-item, and transaction records in an SQLite database.
5. Check and update product stock when an order is placed.
6. Allow customers to retrieve a saved receipt using one unique Reference Number.
7. Keep order maintenance and reporting operations inside the program/database layer rather than exposing them as customer controls.
8. Restrict the customer interface to read-only receipt retrieval; customers cannot edit, cancel, or delete saved orders.

### 2.4 Functional Requirements

| ID | Requirement | Implementation |
|---|---|---|
| FR-01 | Display products | Retrieve product code, name, price, and stock from SQLite and display orderable products. |
| FR-02 | Customize drinks | Allow customers to select Small, Medium, or Large and Hot or Iced. |
| FR-03 | Manage cart | Add items, remove a selected item, and clear the cart. |
| FR-04 | Select order type | Support In-Store, Online Pickup, and Online Delivery. |
| FR-05 | Select payment method | Provide Cash and GCash as payment selections. |
| FR-06 | Validate customer details | Require a customer name and valid contact number for every order; require an address for Online Delivery. |
| FR-07 | Checkout | Confirm the order, save the order and its items, record a transaction, and display a receipt. |
| FR-08 | Manage product stock | Check available stock and reduce stock after a successful order. |
| FR-09 | Retrieve own receipt | Search using the unique Reference Number generated when the order is saved. |
| FR-10 | Read-only customer access | Allow customers to view retrieved receipt details only; no edit, cancellation, or deletion controls are provided in the customer interface. |
| FR-11 | Internal reporting | Provide SQL queries for sales, order counts, best sellers, and low-stock products; these are not shown as a customer dashboard. |

**System limitation:** Cash and GCash are recorded as payment selections only. The application does not include payment-gateway integration. Online Pickup and Online Delivery are order types; the application does not include rider tracking or integration with an external delivery service.

### 2.5 Input–Process–Output

| Input | Process | Output |
|---|---|---|
| Product selection, size, temperature, and quantity | Find the product, validate the choices and stock, and add it to the cart | Cart row with options, quantity, and subtotal |
| Order type and payment method | Apply the selected order rules and determine the delivery fee | Order configuration |
| Customer name, contact number, and delivery address when applicable | Validate customer name/contact for every order and address for delivery | Accepted customer information or validation message |
| Cart contents | Build the order and check product availability and stock | Order ready for checkout or an error message |
| Checkout confirmation | Save the order, order items, and transaction; reduce stock | Unique Reference Number and receipt |
| Reference Number | Find the saved order using the supplied reference | Read-only receipt, or a not-found message |
| Internal stock/order processing | Apply order rules and update inventory/database records as required | Updated internal records; no customer editing controls |
| Internal reporting query | Execute SQL summary queries | Sales, order counts, best sellers, and low-stock information returned to the program |

## 3. OOP Design

### 3.1 Class Structure

The application separates the GUI, ordering/domain logic, service operations, and database access.

```text
QWidget
└── KaPeWindow                         (main.py)

Order
├── InStoreOrder                       (ordering.py)
├── PickupOrder                        (ordering.py)
└── DeliveryOrder                      (ordering.py)

Product                                (ordering.py)
Customer                               (ordering.py)
Cart
└── CartItem                           (ordering.py)

Repository                             (database.py)
├── ProductRepository
└── OrderRepository

OrderService                           (transactions.py)
DatabaseError                          (database.py)
```

`KaPeWindow` inherits from PyQt6's `QWidget`. `InStoreOrder`, `PickupOrder`, and `DeliveryOrder` inherit from `Order`. `ProductRepository` and `OrderRepository` inherit from `Repository`. `OrderService` coordinates ordering operations between the GUI, domain classes, and repositories.

### 3.2 Class Responsibilities

| Class | File | Key attributes / methods | Responsibility |
|---|---|---|---|
| `KaPeWindow` | `main.py` | `service`, `cart`; `build_order_page()`, `build_receipt_page()`, `checkout()`, `find_receipt()` | Creates the customer interface, checkout, and read-only receipt retrieval. |
| `Product` | `ordering.py` | `code`, `name`, `price`, `stock`, `available`; `is_orderable()` | Represents a coffee product and determines whether it can be ordered. |
| `Customer` | `ordering.py` | `name`, `contact`, `address` | Stores customer details for order processing; the contact number is not used as a receipt-lookup credential or printed on the receipt. |
| `CartItem` | `ordering.py` | `code`, `name`, `unit_price`, `quantity`, `size`, `temperature`; `subtotal`, `options()` | Represents one customized cart/order line. |
| `Cart` | `ordering.py` | `items`, `subtotal`; `add()`, `remove()`, `clear()`, `is_empty()` | Stores and manages items before checkout. |
| `Order` | `ordering.py` | `items`, `payment_method`, `customer`, `status`, `reference_number`, `timestamp`; `total`, `delivery_fee()`, `cancel()` | Stores common order information and behavior. |
| `InStoreOrder` | `ordering.py` | `order_type` | Represents an in-store order with no delivery fee. |
| `PickupOrder` | `ordering.py` | `order_type` | Represents an online pickup order with no delivery fee. |
| `DeliveryOrder` | `ordering.py` | `order_type`, delivery charge | Represents an online delivery order with a PHP 50 delivery fee. |
| `OrderService` | `transactions.py` | `products`, `orders`; `build_order()`, `validate_stock()`, `place_order()`, `find_receipt(reference_number)` | Coordinates order validation and repository operations. |
| `Repository` | `database.py` | `_path`; `connect()`, `create_schema()` | Provides shared SQLite connection and schema functionality. |
| `ProductRepository` | `database.py` | `initialize()`, `all()`, `find()` | Initializes sample products and retrieves product information. |
| `OrderRepository` | `database.py` | `add()`, `find()`, internal maintenance methods, `dashboard()` | Performs order-related database operations and internal reports. |
| `DatabaseError` | `database.py` | Custom exception | Represents database access or operation errors. |

### 3.3 Classes, Constructors, and Objects

A class defines the attributes and methods of an object. The `__init__()` method initializes an object's attributes when it is created.

The `Product` class represents a product retrieved from the database:

```python
class Product:
    def __init__(self, code, name, price, stock, available=True):
        self.code = code
        self.name = name
        self.price = price
        self.stock = stock
        self.available = available

    def is_orderable(self):
        return self.available and self.stock > 0
```

A `Product` object contains the product code, name, price, stock quantity, and availability.

The `OrderService` constructor also creates or receives repository objects:

```python
class OrderService:
    def __init__(self, products=None, orders=None):
        self.products = products or ProductRepository()
        self.orders = orders or OrderRepository()
```

When `OrderService()` is created without arguments, it creates a `ProductRepository` object and an `OrderRepository` object. The main window creates the service using `self.service = OrderService()`.

### 3.4 Encapsulation

Encapsulation groups data and the operations that use it inside a class. The `Cart` class stores cart items and provides methods for adding, removing, and clearing them. The GUI does not need to implement the cart calculations itself.

```python
class Cart:
    def __init__(self):
        self.items = []

    def add(self, product, size, temperature, quantity):
        # Validates and adds a customized CartItem.
        ...

    def remove(self, index):
        ...

    def clear(self):
        self.items.clear()
```

The `Repository` class also stores the database path in `_path` and centralizes connection handling in `connect()`. These methods keep database operations organized and reduce repeated code.

### 3.5 Inheritance

Inheritance allows a child class to reuse attributes and methods from a parent class. KaPe uses `Order` as the base class for its three order types:

```python
class InStoreOrder(Order):
    order_type = "In-Store"


class PickupOrder(Order):
    order_type = "Online Pickup"


class DeliveryOrder(Order):
    order_type = "Online Delivery"
    delivery_charge = DELIVERY_FEE
```

The child classes reuse the common order data and behavior from `Order`. `DeliveryOrder` specializes the base class by setting a delivery charge.

The repository classes also inherit shared connection behavior from `Repository`:

```python
class ProductRepository(Repository):
    ...


class OrderRepository(Repository):
    ...
```

### 3.6 Polymorphism and Abstraction

Polymorphism allows the same method to produce behavior based on the object's actual class. KaPe's order subclasses use the inherited `delivery_fee()` method, while the delivery subclass supplies a different `delivery_charge` value:

```python
class Order:
    delivery_charge = 0.0

    def delivery_fee(self):
        return self.delivery_charge


class DeliveryOrder(Order):
    delivery_charge = DELIVERY_FEE
```

Calling `delivery_fee()` on an in-store or pickup order returns zero, while calling it on a delivery order returns the configured delivery fee.

The `Order` class provides common behavior shared by all order types. Its `order_type` property is specialized by the concrete order subclasses.

The `Repository` base class provides shared connection behavior for its child repositories. This is an example of abstraction at the database layer because the child repositories can use the common connection method without repeating the connection setup.

## 4. SQLite Database Design

### 4.1 Database Overview

**Database system:** SQLite  
**Database file:** `kape.db`  
**Python module:** `sqlite3`  
**Database path:** The `DB_FILE` constant places the database in the same directory as `database.py`.

The database stores product information, customer order details, the items included in each order, and transaction records. The schema is created using `CREATE TABLE IF NOT EXISTS` statements. Foreign-key enforcement is enabled whenever a connection is opened.

```text
products (1) ──────── (many) order_items (many) ──────── (1) orders
                                                              |
                                                              |
                                                           (1) |
                                                              |
                                                           (many)
                                                          transactions
```

A product can appear in multiple order-item records. An order can contain multiple order items and has a related transaction record.

The database uses two separate identifiers for an order:

- **`order_id`:** Internal identifier used by the database to connect related order records. It is not displayed on the customer receipt.
- **`reference_number`:** Unique customer-facing identifier printed on the receipt and entered by the customer when retrieving a receipt.

The Reference Number is not intended to replace internal database relationships. It is the customer-facing lookup value, while the internal order identifier remains for database management.

### 4.2 Data Dictionary

**Table: `products`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| `code` | TEXT | PRIMARY KEY | Unique product code. |
| `name` | TEXT | NOT NULL | Product name. |
| `price` | REAL | NOT NULL, CHECK price >= 0 | Base product price. |
| `stock` | INTEGER | NOT NULL, CHECK stock >= 0 | Available product quantity. |
| `available` | INTEGER | NOT NULL, DEFAULT 1 | Indicates whether the product is available. |

**Table: `orders`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| `order_no` | INTEGER | PRIMARY KEY AUTOINCREMENT | Numeric order record identifier. |
| `order_id` | TEXT | NOT NULL, UNIQUE | Internal order identifier used for database management and relationships. |
| `reference_number` | TEXT | NOT NULL, UNIQUE | Unique customer-facing lookup code generated randomly at checkout. |
| `timestamp` | TEXT | NOT NULL | Date and time when the order is saved. |
| `order_type` | TEXT | NOT NULL | In-Store, Online Pickup, or Online Delivery. |
| `customer_name` | TEXT | NOT NULL, DEFAULT '' | Customer name. |
| `customer_contact` | TEXT | NOT NULL, DEFAULT '' | Customer contact number retained for order processing; not used for receipt lookup. |
| `customer_address` | TEXT | NOT NULL, DEFAULT '' | Customer delivery address, when applicable. |
| `subtotal` | REAL | NOT NULL | Total price before delivery fee. |
| `delivery_fee` | REAL | NOT NULL | Delivery fee applied to the order. |
| `total` | REAL | NOT NULL | Final order amount. |
| `payment_method` | TEXT | NOT NULL | Selected payment method. |
| `payment_status` | TEXT | NOT NULL | Payment status returned by the order logic. |
| `status` | TEXT | NOT NULL, DEFAULT 'Pending' | Current order status. |

**Table: `order_items`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique order-item row. |
| `order_id` | TEXT | NOT NULL, FOREIGN KEY to `orders.order_id` | Internal order identifier associated with the item. |
| `code` | TEXT | NOT NULL, FOREIGN KEY to `products.code` | Product code. |
| `name` | TEXT | NOT NULL | Product name saved with the order item. |
| `size` | TEXT | NOT NULL | Selected drink size. |
| `temperature` | TEXT | NOT NULL | Selected drink temperature. |
| `price` | REAL | NOT NULL | Unit price saved for the item. |
| `quantity` | INTEGER | NOT NULL, CHECK quantity > 0 | Number of units ordered. |

**Table: `transactions`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| `transaction_id` | TEXT | PRIMARY KEY | Unique transaction identifier. |
| `order_id` | TEXT | NOT NULL, FOREIGN KEY to `orders.order_id` | Internal order identifier associated with the transaction. |
| `timestamp` | TEXT | NOT NULL | Transaction date and time. |
| `amount` | REAL | NOT NULL | Transaction amount. |
| `payment_method` | TEXT | NOT NULL | Payment method used. |

The database also defines `LOW_STOCK_THRESHOLD = 5`. Products with stock equal to or below five are included in the low-stock result returned by the internal reporting query. This result is not displayed in the customer-facing GUI.

### 4.3 Creating Tables

The schema is stored in the `SCHEMA` string in `database.py` and is executed by `create_schema()`.

The following schema illustrates the intended separation between the internal order identifier and the customer-facing Reference Number:

```sql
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
```

The `CREATE TABLE IF NOT EXISTS` statement prevents an error when the database setup runs again and the tables already exist.

The `order_id` field remains the internal relationship key. The `reference_number` field is separately stored and uniquely identifies the receipt for customer lookup.

**Important implementation note:** The database schema and repository code must use the same identifier structure. If the existing database still uses a different structure, the required schema migration must be completed before the revised design can be considered implemented.

### 4.4 CRUD Operations

CRUD stands for Create, Read, Update, and Delete. These operations allow the application to manage stored records.

The customer-facing interface does not expose every database operation. Internal repository methods can still support database maintenance and the required CRUD operations without giving customers edit, cancellation, or deletion controls.

| Operation | Example method / SQL | Application feature |
|---|---|---|
| Create | `OrderRepository.add(order)` | Saves an order, its items, and its transaction. |
| Read | `ProductRepository.all()` | Retrieves product records. |
| Read | `ProductRepository.find(code)` | Finds a product using its code. |
| Read | `OrderRepository.find_by_reference_number(reference_number)` | Retrieves an order and its items using the customer-facing Reference Number. |
| Update | `OrderRepository.update_customer(order)` | Updates customer details through an internal database operation. |
| Update | `OrderRepository.cancel(order)` | Changes an eligible order to Cancelled and restores stock. |
| Delete | `OrderRepository.delete(order_id)` | Deletes an eligible order and its related records through an internal database operation. |

Example parameterized SQL for reducing product stock:

```python
conn.execute(
    """
    UPDATE products
    SET stock = stock - ?
    WHERE code = ? AND stock >= ?
    """,
    (item.quantity, item.code, item.quantity)
)
```

The question-mark placeholders keep the SQL command separate from the values being supplied. This helps prevent SQL injection and handles values safely.

The customer interface does not provide controls for updating, cancelling, or deleting saved orders. These operations remain internal and must not be connected to customer-facing buttons.

### 4.5 Transaction Handling

Placing an order involves multiple database operations. The system must save the order, insert its order items, update the product stock, and record the transaction.

All these operations must succeed together. If an operation fails, the database should roll back the incomplete changes to prevent an order from being partially saved or product stock from being incorrectly updated.

The `OrderRepository.add()` method performs these operations within one database transaction:

```python
import secrets
from datetime import datetime

def add(self, order):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    customer = order.customer

    with self.connect() as conn:
        while True:
            reference_number = f"KAPE-{secrets.token_hex(12).upper()}"

            exists = conn.execute(
                "SELECT 1 FROM orders WHERE reference_number = ?",
                (reference_number,)
            ).fetchone()

            if exists is None:
                break

        conn.execute(
            """INSERT INTO orders
               (reference_number, timestamp, order_type, customer_name,
                customer_contact, customer_address, subtotal, delivery_fee,
                total, payment_method, payment_status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                reference_number, timestamp, order.order_type,
                customer.name, customer.contact, customer.address,
                order.subtotal, order.delivery_fee(), order.total,
                order.payment_method, order.payment_status()
            )
        )

        for item in order.items:
            conn.execute(
                """INSERT INTO order_items
                   (reference_number, code, name, size, temperature,
                    price, quantity)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    reference_number, item.code, item.name,
                    item.size, item.temperature,
                    item.unit_price, item.quantity
                )
            )

            cursor = conn.execute(
                """UPDATE products
                   SET stock = stock - ?
                   WHERE code = ? AND stock >= ?""",
                (item.quantity, item.code, item.quantity)
            )

            if cursor.rowcount == 0:
                raise ValueError(f"Insufficient stock for {item.name}")

        conn.execute(
            """INSERT INTO transactions
               (transaction_id, reference_number, timestamp,
                amount, payment_method)
               VALUES (?, ?, ?, ?, ?)""",
            (
                f"TXN-{reference_number}", reference_number,
                timestamp, order.total, order.payment_method
            )
        )

    order.reference_number = reference_number
    order.timestamp = timestamp
    return reference_number
```

**Explanation:** The method generates a unique Reference Number and saves the main order record. It then inserts each ordered item and deducts the corresponding quantity from the product stock. After processing the items, it records the transaction.

The operations are performed using `self.connect()`, which manages the database transaction. If all operations succeed, the changes are committed. If an exception occurs, the connection context rolls back the incomplete changes and closes the connection. This ensures that the order, its items, transaction record, and stock updates remain consistent.



### 4.6 Database Error Handling

The database module defines `DatabaseError` and converts SQLite errors into this custom exception. The `safe` decorator in `main.py` catches `ValueError` and `DatabaseError` and displays the message using a `QMessageBox.warning()` dialog.

Possible database errors include:

- `sqlite3.IntegrityError` – Occurs when a database constraint is violated.
- `sqlite3.OperationalError` – May occur when a database operation or SQL statement cannot be completed.
- `sqlite3.DatabaseError` – General database-related error.

Validation errors such as an empty Reference Number or an unknown Reference Number should be handled by the service layer and displayed as user-friendly messages. Internal database identifiers should not be exposed in customer-facing error messages.

## 5. PyQt GUI Design and Integration

### 5.1 Screen Layout

The main window is created by the `KaPeWindow` class, which inherits from `QWidget`. It has a fixed size of 640 × 780 pixels and contains a `QTabWidget` with two customer-facing tabs: New Order and Find Receipt.

**New Order tab:**

```text
+--------------------------------------------------+
| KaPe Coffee Shop                                 |
+--------------------------------------------------+
| Product table: Code | Name | Price | Stock       |
|                                                  |
| Product Code: [________]                         |
| Size: [Medium v]   Temperature: [Iced v]          |
| Quantity: [1]     [Add to Cart]                   |
|                                                  |
| [cart table: Item | Options | Qty | Subtotal]     |
| [Remove] [Clear Cart]                            |
|                                                  |
| Subtotal + Delivery Fee = Grand Total             |
|                                                  |
| Order Type: [In-Store v]                          |
| Payment:    [Cash v]                              |
| Customer Name: [____________]                    |
| Contact Number: [____________]                   |
| Delivery Address: [________________________]     |
|                                                  |
|                    [Checkout]                    |
+--------------------------------------------------+
```

**Find Receipt tab:**

```text
+--------------------------------------------------+
| Find Receipt                                     |
+--------------------------------------------------+
| Reference Number: [___________________________]  |
|                         [Find Receipt]           |
|                                                  |
| Receipt:                                         |
| [read-only receipt area]                         |
|                                                  |
+--------------------------------------------------+
```

The customer interface has no Dashboard, Update Customer, Cancel Order, or Delete Order buttons. The Find Receipt tab contains only the Reference Number input and a read-only receipt area.

The contact number remains an order-detail field on the New Order tab but is not requested during receipt retrieval.

**Screenshot placeholders:**

- `![New Order Window](screenshots/new_order_window.png)`
- `![Find Receipt Window](screenshots/find_receipt_window.png)`
- `![Checkout Receipt](screenshots/checkout_receipt.png)`
- `![Receipt Lookup](screenshots/order_lookup.png)`
- `![Database Records](screenshots/database_records.png)`

### 5.2 GUI Components

| PyQt component | Purpose |
|---|---|
| `QWidget` | Provides the main application window. |
| `QTabWidget` | Separates the New Order and Find Receipt screens. |
| `QLabel` | Displays field names and section labels. |
| `QLineEdit` | Accepts product codes, Reference Number, customer name, contact number, and delivery address. |
| `QComboBox` | Allows selection of drink size, temperature, order type, and payment method. |
| `QSpinBox` | Accepts the item quantity. |
| `QPushButton` | Performs customer actions such as Add to Cart, Remove, Clear Cart, Checkout, and Find Receipt. |
| `QTableWidget` | Displays products and cart items. |
| `QTableWidgetItem` | Holds the text displayed in table cells. |
| `QTextEdit` | Displays the retrieved receipt in read-only mode. |
| `QMessageBox` | Displays warnings, checkout confirmation, and receipt messages. |

### 5.3 Signals, Slots, and Event Handling

PyQt signals and slots connect a user action to a method. The product table and buttons are connected to their corresponding handlers.

The source includes connections in this pattern:

```python
self.tbl_products.cellClicked.connect(self.pick_product)
self.btn_add.clicked.connect(self.add_item)
self.btn_checkout.clicked.connect(self.checkout)
self.btn_find.clicked.connect(self.find_receipt)
self.cmb_type.currentTextChanged.connect(self.order_type_changed)
```

When a customer clicks a product row, `pick_product()` is called. Clicking Add to Cart calls `add_item()`. Changing the order type calls `order_type_changed()`, which enables or disables customer fields depending on the selected order type.

### 5.4 Integration Workflow

1. The application starts and creates the `KaPeWindow` object.
2. `KaPeWindow` creates an `OrderService` object and calls `start()` to initialize the database and sample products.
3. The New Order tab requests product records through the product repository.
4. The customer selects a product, drink size, temperature, and quantity, then adds it to the cart.
5. The customer selects an order type and payment method and enters a name and contact number. A delivery address is also required for Online Delivery.
6. The customer clicks Checkout. The GUI asks the service to build an order and displays a confirmation dialog.
7. If the customer confirms, the service validates product availability and stock.
8. The repository saves the order, its items, and its transaction and updates stock within a database transaction.
9. The GUI clears the cart, refreshes the product list, and displays the receipt.
10. The customer can use Find Receipt by entering the single Reference Number printed on the checkout receipt. The application retrieves the matching saved order and displays its receipt in read-only form.

Internal order-status changes, record maintenance, and reporting are handled by program/database methods. They are not exposed as separate customer-facing management screens.

## 6. Implemented System Functions

The following table describes the main functions and methods intended for the customer-facing application and its supporting layers. Each function must be checked against the final source code before it is reported as implemented.

| Function / method | Responsibility | Layer |
|---|---|---|
| `KaPeWindow.__init__()` | Initializes the service, cart, window, and tabs. | PyQt GUI |
| `load_products()` | Retrieves orderable products and displays them. | GUI / repository |
| `load_cart()` | Refreshes cart rows and displays subtotal, delivery fee, and total. | GUI / ordering logic |
| `order_type_changed()` | Enables or disables the delivery-address field based on the order type. | GUI |
| `Cart.add()` | Validates and adds a customized product to the cart. | Ordering logic |
| `Cart.remove()` | Removes a selected cart item. | Ordering logic |
| `OrderService.build_order()` | Creates the correct order object after checking the cart. | Service / ordering logic |
| `OrderService.validate_stock()` | Checks product existence, availability, and requested stock. | Service |
| `OrderService.place_order()` | Validates stock and saves the order. | Service |
| `OrderRepository.add()` | Saves the order, order items, and transaction and reduces stock. | Database |
| `OrderService.find_receipt(reference_number)` | Validates the Reference Number and retrieves the matching saved order for receipt display. | Service |
| `OrderRepository.find_by_reference_number()` | Retrieves an order and its items using the customer-facing Reference Number. | Database |
| `build_receipt()` | Formats order information into receipt text. | Service |
| `OrderRepository.dashboard()` | Calculates sales, order counts, best sellers, and low-stock results for internal use. | Internal database/reporting |

### 6.1 Product and Cart Management

The Order tab displays product code, name, price, and stock. The customer selects a product, drink size, temperature, and quantity. The `Cart` class validates the selection and checks whether the requested quantity exceeds the available stock. It also merges cart lines when the product and customization are identical.

The customer can remove a selected cart row or clear the cart. The displayed subtotal is calculated from each cart item's unit price multiplied by its quantity.

The size options add the following amount to the product's base price:

| Size | Additional amount |
|---|---:|
| Small | PHP 0.00 |
| Medium | PHP 10.00 |
| Large | PHP 20.00 |

### 6.2 Order Types, Customer Details, and Payment

The application supports three order types: In-Store, Online Pickup, and Online Delivery. It provides Cash and GCash as payment selections.

A customer name and valid contact number are required for every order for order processing and customer communication. Receipt lookup uses a separate Reference Number. Online Delivery also requires a delivery address.

The contact number validation accepts 10 to 12 digits after spaces, hyphens, and a leading plus sign are removed. This contact number is stored for order processing and is not used to retrieve the receipt.

Only Online Delivery adds the configured PHP 50.00 delivery fee. Cash and GCash are recorded as selected payment methods. The application does not verify or process payments through an external payment gateway; the receipt identifies the payment status as `Recorded - Not Gateway Verified`.

### 6.3 Checkout and Receipt

The checkout handler asks `OrderService` to build an order. It displays a confirmation dialog before saving. If the customer confirms, the service validates the requested quantities against current product stock and saves the order through `OrderRepository`.

The repository inserts the order, its order items, and its transaction record, then decreases product stock. These operations are performed within one database connection context so a failure rolls back the database changes.

The receipt displays:

- Reference Number
- Date and time
- Order type
- Customer name
- Payment selection
- Order status
- Item names and options
- Quantities and prices
- Delivery fee when applicable
- Final total

The internal `order_id` is not printed on the receipt. The customer contact number is also not printed on the receipt. Receipt retrieval uses only the Reference Number and is read-only.

### 6.4 Order Lookup and Internal Order Processing

The customer-facing Find Receipt tab contains one input field labelled Reference Number and a Find Receipt button.

During checkout, the application generates a unique, random, non-sequential Reference Number. The customer enters that reference to retrieve the saved receipt. The lookup does not request a second identifier or contact number.

The lookup process follows this structure:

```text
Customer enters Reference Number
              |
              v
Validate Reference Number input
              |
              v
Search the orders table by reference_number
              |
       +------+------+
       |             |
     Found         Not Found
       |             |
       v             v
Retrieve order   Show not-found
and order items  message
       |
       v
Display read-only receipt
```

An empty or unknown reference produces a not-found message without displaying order details.

The retrieved receipt is read-only. Customers cannot edit customer details, change order status, cancel an order, or delete records. Database-level update and delete methods may remain available for internal CRUD requirements, but they are not connected to the customer-facing interface.

**Identifier distinction:**

| Identifier | Purpose | Customer visibility |
|---|---|---|
| `order_id` | Internal database reference used to connect orders with order items and transactions. | Not displayed |
| `reference_number` | Unique identifier used by customers to retrieve their receipts. | Printed on the receipt and entered in Find Receipt |

### 6.5 Internal Reporting and Stock Monitoring

The database includes an internal reporting method that can return total sales excluding cancelled orders, completed-order count, online-order count, total product count, sales by order type, recent transactions, best sellers, and low-stock products.

These calculations are available through `OrderRepository.dashboard()` and `OrderService.dashboard()` but are not displayed in the customer-facing interface.

The low-stock query uses `LOW_STOCK_THRESHOLD`, which is set to five in `database.py`. Products with stock of five or fewer are included in the low-stock result.

## 7. Testing, Debugging, and Results

### 7.1 Test Environment

- Python version: [Record installed version]
- PyQt version: [Record installed version]
- Operating system: [Record actual system]
- Database: `kape.db`
- Test date: [Record actual date]

### 7.2 Test Matrix

The following test cases describe the expected behavior of KaPe. No tests have been performed for this documentation. The actual result and status must be updated only after running each test.

| Test ID | Feature / Scenario | Input or precondition | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| T01 | Application launch | Run the KaPe application | The New Order and Find Receipt tabs are displayed | Not tested | Not tested |
| T02 | Product display | Open the New Order tab | Available coffee products and their details are displayed | Not tested | Not tested |
| T03 | Add item to cart | Select a valid product, size, temperature, and quantity | The selected item appears in the cart | Not tested | Not tested |
| T04 | Cart stock validation | Request more units than the available stock | The cart rejects the quantity and displays a validation message | Not tested | Not tested |
| T05 | Successful order creation | Complete checkout using valid order information | The order is saved and an order receipt is displayed | Not tested | Not tested |
| T06 | Stock reduction | Place an order containing one or more products | Product stock decreases according to the ordered quantities | Not tested | Not tested |
| T07 | Reference Number receipt retrieval | Enter a valid Reference Number printed on a saved receipt | The matching read-only receipt is displayed without exposing the customer contact number or internal order ID | Not tested | Not tested |
| T08 | Empty checkout | Attempt checkout with an empty cart | Checkout is rejected with a validation message | Not tested | Not tested |
| T09 | Online customer validation | Submit an online order with missing or invalid customer details | The order is rejected with a validation message | Not tested | Not tested |
| T10 | Invalid receipt lookup | Enter an empty or unknown Reference Number | A not-found message is displayed and receipt details remain hidden | Not tested | Not tested |
| T11 | Online Pickup order | Create an Online Pickup order | The order is saved without an additional delivery fee | Not tested | Not tested |
| T12 | Online Delivery order | Create an Online Delivery order with valid customer details and address | The order is saved with the applicable delivery fee | Not tested | Not tested |
| T13 | In-Store order | Create an In-Store order with customer name and contact number | The order is saved with the customer details and no delivery address requirement | Not tested | Not tested |
| T14 | Payment method selection | Select Cash or GCash during checkout | The selected payment method is recorded with the order | Not tested | Not tested |
| T15 | Database persistence | Close and reopen the application after saving an order | Previously saved order records remain available | Not tested | Not tested |
| T16 | Internal order relationship | Save an order with multiple items and a transaction | Related records reference the correct internal `order_id` | Not tested | Not tested |
| T17 | Reference Number uniqueness | Save multiple orders | Each saved order receives a different Reference Number | Not tested | Not tested |

### 7.3 Screenshot Evidence

The following screenshots should be captured during actual testing:

- `screenshots/new_order_window.png` — customer-facing New Order tab.
- `screenshots/find_receipt_window.png` — Find Receipt tab before searching.
- `screenshots/checkout_receipt.png` — receipt displayed after a successful checkout.
- `screenshots/order_lookup.png` — read-only receipt retrieved using one Reference Number.
- `screenshots/test_insufficient_stock.png` — warning for insufficient product stock.
- `screenshots/test_invalid_customer.png` — validation message for incomplete online customer details.
- `screenshots/test_database_records.png` — saved order, order items, transaction, and updated product stock in SQLite.

### 7.4 Debugging and Verification

**Issue 1: Insufficient Product Stock**

**Problem:** A customer may attempt to add or order a quantity greater than the available product stock.

**Investigation:** Check the product's available stock before accepting the requested quantity and before saving the order.

**Correction:** Add stock validation to prevent an order from exceeding the available quantity.

**Verification:** Run the order process using a quantity greater than the available stock. Confirm that the order is rejected and the product stock remains unchanged.

**Testing status:** Not tested.

**Issue 2: Incomplete Order Saving**

**Problem:** An order may be saved incompletely if an error occurs while saving the order and its related order items or updating product stock.

**Investigation:** Review the database operations used when creating an order and check whether all related changes are handled together.

**Correction:** Use an SQLite transaction so that the order, order items, transaction record, and stock changes are committed together or rolled back if an operation fails.

**Verification:** Simulate a database error during order creation. Check that incomplete order records are not saved and that product stock remains consistent.

**Testing status:** Not tested.

**Issue 3: Cancelled Order Record in the Database**

**Problem:** When an order is cancelled through an internal database operation, the order record should remain in the database with its status changed to `Cancelled`. Removing the order record immediately would make it difficult to review the cancellation history.

**Investigation:** Review the `OrderRepository.cancel()` method and the `orders` table. Check whether the cancellation operation updates the existing order status instead of deleting the order record.

**Correction:** Update the order status from `Pending` to `Cancelled`. The cancellation operation should also restore the product stock associated with the cancelled order, where applicable.

Example SQL operation:

```sql
UPDATE orders
SET status = 'Cancelled'
WHERE order_id = ?
  AND status = 'Pending';
```

**Verification:** Inspect the order record and confirm that its status is `Cancelled`. Check that the order record remains in the database and that the related product stock has been restored.

**Testing status:** Not tested.

**No tests were run.**

## 8. Conclusion and Limitations

KaPe is a customer-facing coffee shop ordering application developed using Python, PyQt6, and SQLite. The application is organized into GUI, ordering, service, and database layers. Customers can browse products, customize drinks, manage a cart, select an order type and payment method, check out, and retrieve their own read-only receipt using one unique Reference Number.

The customer interface does not expose internal database identifiers or provide controls for editing, cancelling, or deleting saved orders. The internal `order_id` is used for database relationships, while the `reference_number` is printed on the receipt and used for customer receipt retrieval.

The database design uses primary keys, foreign keys, constraints, parameterized SQL statements, and commit/rollback handling. The ordering classes represent the different order types, while the repositories handle product and order records.

**Limitations:**

- Cash and GCash are recorded as payment selections only; there is no payment gateway integration.
- Online Pickup and Online Delivery do not include external service integration or live delivery tracking.
- Customers have read-only receipt retrieval and cannot edit, cancel, or delete saved orders through the customer interface.
- The Reference Number lookup must use the customer-facing `reference_number`, not the internal `order_id`.
- The internal `order_id` must remain available for database relationships.
- Internal order maintenance and reporting methods are not presented as customer-facing controls.
- The PyQt6 GUI still needs to be launched and tested in the final project environment.
- The screenshot placeholders must be replaced with actual evidence.
- Test environment details and submission information must be completed.
- The revised database identifier structure must be aligned with the actual source code before the system is considered fully updated.

Future improvements may include payment gateway integration, delivery status tracking, customer notifications, and additional customer ordering features. These are possible enhancements and are not claimed as completed features.

## 9. References

- Python Software Foundation. *Python Documentation*. https://docs.python.org/3/
- Python Software Foundation. *sqlite3 — DB-API 2.0 interface for SQLite databases*. https://docs.python.org/3/library/sqlite3.html
- Riverbank Computing. *PyQt6 Documentation*. https://www.riverbankcomputing.com/static/Docs/PyQt6/
- SQLite. *SQLite Documentation*. https://www.sqlite.org/docs.html
- [Add other references actually used during development.]

## Appendix A. Example Project Layout

```text
KaPe/
├── main.py
├── ordering.py
├── transactions.py
├── database.py
├── kape.db                 # created or initialized by the application
└── screenshots/
    ├── new_order_window.png
    ├── find_receipt_window.png
    ├── checkout_receipt.png
    ├── order_lookup.png
    ├── test_insufficient_stock.png
    ├── test_invalid_customer.png
    └── test_database_records.png
```