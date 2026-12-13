# KaPe: Coffee Shop Ordering System

## Technical Documentation – CS 26 Final Technical Documentation

## 1. Project Information

| Field | Details |
|---|---|
| Project title | KaPe: Customer-Facing Coffee Shop Ordering System |
| Student | Lorence G. Suizo |
| Course | CS 26 – Software Development Fundamentals |
| Examination | Final Technical Documentation |
| Development tools | Python 3, VS Code, SQLite (`sqlite3`), PyQt6 |
| Database file | `kape.db` |
| Submission date | December 13, 2026 |


## 2. System Overview, Objectives, and Requirements

### 2.1 Problem Description

Customers need a convenient way to browse coffee products, customize drinks, place orders, and receive an order receipt. Manual order recording can lead to incorrect totals, misplaced orders, and difficulty monitoring ingredients. KaPe addresses these needs through a desktop ordering application developed with Python and PyQt6. SQLite stores users, products, ingredients, orders, order items, and transaction records.

The application supports In-Store, Online Pickup, and Online Delivery orders. It provides product selection, drink customization, cart management, checkout with VAT, a receipt that can be saved as an image, and receipt retrieval. Customers can use the application in two ways:

- **As a guest:** place an order without an account and retrieve a receipt using the unique Reference Number shown on it. A guest can only view an order; a guest cannot change one.
- **As a logged-in customer:** place orders that are linked to the account, see a list of their own orders, and edit, cancel, or delete their own orders under the order rules.

The application has no staff or management side. There is no administrator account and no way to change another person's order. The payment methods Cash and GCash are recorded as selections; the application does not connect to an actual payment gateway. Customers never see how much of a product or ingredient is left; a drink that cannot be made is simply shown as unavailable.

### 2.2 Intended Users

| User | What the user can do |
|---|---|
| Guest | Browse products, customize drinks, manage a cart, place an order, and view a receipt using a Reference Number. |
| Logged-in customer | Everything a guest can do, plus register and log in, see **My Orders**, and edit, cancel, or delete their own orders. Customer details are pre-filled from the account. |

**Permission rules:**

| Action | Guest | Logged-in customer |
|---|---|---|
| Place an order | Yes | Yes (linked to the account) |
| View a receipt with a Reference Number | Yes | Yes |
| See the My Orders list | No | Yes (own orders only) |
| Edit customer details of an order | No | Own Pending orders only |
| Cancel an order | No | Own Pending orders only |
| Delete an order | No | Own Cancelled orders only |
| Change an order that belongs to another account | No | No |
| Change an order that was placed as a guest | No | No (the order has no owner) |

### 2.3 Objectives

1. Provide a desktop application that allows customers to place coffee shop orders with or without an account.
2. Allow drinks to be customized by size and temperature.
3. Calculate item prices, order subtotals, 14% VAT, delivery fees, and final totals.
4. Store user, product, ingredient, recipe, order, order-item, and transaction records in an SQLite database.
5. Make a drink unavailable when one of its ingredients runs out, and update the ingredients when an order is placed or cancelled.
6. Allow any user to retrieve a saved receipt using one unique Reference Number, and let a customer save it as an image.
7. Allow customers to register and log in with a password that is stored only as a salted hash.
8. Allow a logged-in customer to read, update, cancel, and delete only their own orders.
9. Keep guests read-only and enforce ownership in the service layer and in the SQL statements, not only in the GUI.


### 2.4 Functional Requirements

| ID | Requirement | Implementation |
|---|---|---|
| FR-01 | Display products | Show every drink with its image, name, short description, and price. A drink that cannot be made is shown greyed out as "Currently unavailable" and cannot be selected. No stock information is shown to the customer. |
| FR-02 | Customize drinks | Allow users to select Small, Medium, or Large and a temperature. A drink offers only the temperatures it is served at. |
| FR-03 | Manage cart | Add items, remove a selected item, and clear the cart. |
| FR-04 | Select order type | Support In-Store, Online Pickup, and Online Delivery. |
| FR-05 | Select payment method | Provide Cash and GCash as payment selections. |
| FR-06 | Validate customer details | Require a customer name and valid contact number for every order; require an address for Online Delivery. |
| FR-07 | Checkout | Show the full breakdown of the purchase for confirmation, save the order and its items, record a transaction, and display the receipt. |
| FR-08 | Manage ingredients | Every drink has a list of ingredients. Check that all ingredients are enough and reduce them after a successful order. A drink whose ingredient is at 0 becomes unavailable. |
| FR-09 | Retrieve a receipt | Any user can search using the unique Reference Number generated when the order is saved. |
| FR-10 | Register | Create an account with a unique username, a password typed twice (password and confirm password), a full name, a contact number, and an optional address. |
| FR-11 | Log in and log out | Verify the username and password; keep the logged-in user in memory until logout or exit. |
| FR-12 | Link orders to accounts | Save the logged-in user's identifier with the order; guest orders have no owner. |
| FR-13 | My Orders | A logged-in customer sees a list of their own orders, can switch the view between Most recent, Oldest, and Cancelled, and can open any of them. |
| FR-14 | Edit own order | Update the customer details of the user's own Pending order. |
| FR-15 | Cancel own order | Change the user's own Pending order to Cancelled and return its ingredients. |
| FR-16 | Delete own order | Delete the user's own Cancelled order with its items and transaction. |
| FR-17 | Guest is read-only | A guest can view a receipt but cannot edit, cancel, or delete any order. |
| FR-18 | Enforce ownership | Reject any change to an order that is not owned by the logged-in user, in the service layer and in the SQL statement. |
| FR-19 | Internal reporting | Provide SQL queries for sales, order counts, best sellers, and low ingredients; these are not shown as a screen. |
| FR-20 | Product details | Show a small image and a short description for each drink in the menu, and open a separate details window with the full description, lactose information, and allergens. |
| FR-21 | Price breakdown | Show the order list on its own side of the New Order screen, with the unit price and amount of each line and a summary of the drinks at base price, the size extras, VAT (14%), the delivery fee, and a highlighted total. |
| FR-22 | Live password rules | While the user types a password, show every password rule in the screen with a green mark when it is met and a red mark when it is missing, without a pop-up. |
| FR-23 | Forgot password | A user who forgot the password can set a new one by giving the username and the contact number saved on the account; the new password follows the same rules. |
| FR-24 | VAT | Add 14% VAT to the price of the drinks (not to the delivery fee) and show it on the order screen, the confirmation, and the receipt. |
| FR-25 | Save the receipt | Right after checkout the customer can save the receipt as an image. The same option is on Find Receipt and My Orders. |
| FR-26 | Information pop-ups | Confirm changes (order updated, cancelled, deleted, image saved, account created, password changed) with a pop-up instead of a status line. |

**System limitations:** Cash and GCash are recorded as payment selections only. There is no payment-gateway integration, rider tracking, or integration with an external delivery service. Forgot Password uses the saved contact number and not an e-mailed code. There is no staff or administrator role.

### 2.5 Input–Process–Output

| Input | Process | Output |
|---|---|---|
| Username, password, full name, contact number, address | Validate the values, create a salted hash of the password, and save the user | New account, or a validation message |
| Username and password | Find the user and compare the password hash | Logged-in user, or "Invalid username or password" |
| Product selection, size, temperature, and quantity | Find the product, validate the choices and the availability, and add it to the cart | Cart row with options, quantity, and subtotal |
| Order type and payment method | Apply the selected order rules, work out the 14% VAT, and determine the delivery fee | Order configuration and price breakdown |
| Customer name, contact number, and delivery address when applicable | Validate name and contact for every order and address for delivery | Accepted customer information or validation message |
| Cart contents and the current user (or guest) | Build the order, check availability and ingredients, and attach the owner | Order ready for checkout or an error message |
| Checkout confirmation (the full breakdown) | Save the order, order items, and transaction; use up the ingredients | Unique Reference Number and a receipt that can be saved as an image |
| Reference Number | Find the saved order using the supplied reference | Read-only receipt, or a not-found message |
| Logged-in user opens My Orders | Select the orders whose owner is the current user | List of the user's own orders |
| Edit, cancel, or delete request from a logged-in user | Check the order's owner and status, then apply the change in one transaction | Updated record and a pop-up, or a validation message |
| Internal reporting query | Execute SQL summary queries | Sales, order counts, best sellers, and low-ingredient information returned to the program |


## 3. OOP Design

### 3.1 Class Structure

```text
QWidget
├── KaPeWindow                         (main.py)
├── LoginPage                          (login_page.py)
├── OrderPage                          (order_page.py)
├── MyOrdersPage                       (orders_page.py)
└── ReceiptPage                        (receipt_page.py)

QDialog
├── ProductDialog                      (order_page.py)
└── ReceiptDialog                      (receipts.py)

Order
├── InStoreOrder                       (ordering.py)
├── PickupOrder                        (ordering.py)
└── DeliveryOrder                      (ordering.py)

Product                                (ordering.py)
Customer                               (ordering.py)
Cart
└── CartItem                           (ordering.py)

User                                   (accounts.py)
Checklist                              (login_page.py)

Repository                             (database.py)
├── ProductRepository
├── OrderRepository
└── UserRepository
Connection                             (database.py)

OrderService                           (transactions.py)
AccountService                         (transactions.py)
DatabaseError                          (database.py)
```

The window and the pages inherit from PyQt6's `QWidget`; the product details window and the receipt window inherit from `QDialog`. `InStoreOrder`, `PickupOrder`, and `DeliveryOrder` inherit from `Order`. The three repositories inherit from `Repository`. `OrderService` and `AccountService` coordinate operations between the GUI, the domain classes, and the repositories.

**Files.** The interface code is split by screen so that each file has one job:

| File | Contents |
|---|---|
| `main.py` | `KaPeWindow`, the style sheet, navigation, and the program entry. |
| `ui.py` | Shared helpers: `put()`, `label()`, `make_button()`, `make_table()`, `product_image()`, `fill_products()`, `ask()`, and the colors. |
| `login_page.py` | `LoginPage` (login, Sign Up, Forgot Password, Continue as Guest) and `Checklist` (the live password rule list). |
| `order_page.py` | `OrderPage` and `ProductDialog`. |
| `orders_page.py` | `MyOrdersPage`. |
| `receipt_page.py` | `ReceiptPage`. |
| `receipts.py` | `ReceiptDialog`, `confirm_order()`, and the save-as-image function. |
| `ordering.py` | Product, cart, customer, and order classes; VAT and delivery fee. |
| `accounts.py` | `User`, password hashing, and registration checks. |
| `transactions.py` | `OrderService`, `AccountService`, and the receipt and breakdown HTML. |
| `database.py` | Connection, repositories, and the schema. |

### 3.2 Class Responsibilities

| Class | File | Key attributes / methods | Responsibility |
|---|---|---|---|
| `KaPeWindow` | `main.py` | `order_service`, `account_service`, `user`, `cart`, `pages`, `gate`, `in_app`; `show_gate()`, `show_page()`, `enter_app()`, `login_changed()`, `say()` | Holds the pages, the navigation, the current user (or guest), and the shared cart. `say()` shows an information pop-up. |
| `LoginPage` | `login_page.py` | `show_view()`, `toggle_password()`, `update_register_rules()`, `update_reset_rules()`, `reset()`, `login()`, `register()`, `reset_password()`, `guest()` | Welcome screen: shows the login form; shows the registration form only after Sign Up is clicked and the reset form only after Forgot Password? is clicked; checks the password rules while typing; or continues as a guest. |
| `Checklist` | `login_page.py` | `rows`; `widgets()`, `show()` | Draws the password rules and marks each one green or red. |
| `OrderPage` | `order_page.py` | `load_products()`, `load_cart()`, `selected_product()`, `product_changed()`, `pick_product()`, `checkout()` | Product selection, cart, price breakdown, and checkout. |
| `ProductDialog` | `order_page.py` | | Shows the full description, lactose information, and allergens of a drink. |
| `MyOrdersPage` | `orders_page.py` | `load_orders()`, `open_order()`, `update_customer()`, `cancel_order()`, `delete_order()`, `save_image()` | Lists the user's own orders (with a view filter) and applies owner actions. |
| `ReceiptPage` | `receipt_page.py` | `find_receipt()`, `reset()`, `save_image()` | Read-only receipt lookup by Reference Number; shows the receipt in the page and in a pop-up. |
| `ReceiptDialog` | `receipts.py` | `save_it()` | The receipt window with Save as Image and Close. |
| `Product` | `ordering.py` | `code`, `name`, `price`, `servings`, `description`, `lactose`, `allergens`, `temperatures`; `is_orderable()`, `summary()`, `lactose_free()`, `price_for()` | Represents a coffee product. `servings` is how many of the drink the current ingredients can make; it is never shown to the customer. |
| `Customer` | `ordering.py` | `name`, `contact`, `address`; `has_valid_contact()` | Stores customer details for an order. |
| `CartItem` | `ordering.py` | `code`, `name`, `unit_price`, `quantity`, `size`, `temperature`; `subtotal()`, `options()`, `extra_total()` | Represents one customized cart/order line. |
| `Cart` | `ordering.py` | `items`; `subtotal()`, `extras_total()`, `quantity_of()`, `add()`, `remove()`, `clear()`, `is_empty()` | Stores and manages items before checkout. |
| `Order` | `ordering.py` | `items`, `payment_method`, `customer`, `status`, `user_id`, `order_id`, `reference_number`, `timestamp`; `subtotal()`, `vat()`, `total()`, `delivery_fee()`, `validate_customer()`, `change_customer()`, `cancel()`, `ensure_deletable()` | Stores common order information and rules. |
| `InStoreOrder` | `ordering.py` | `order_type` | Represents an in-store order with no delivery fee. |
| `PickupOrder` | `ordering.py` | `order_type` | Represents an online pickup order with no delivery fee. |
| `DeliveryOrder` | `ordering.py` | `order_type`, `delivery_charge`; `validate_customer()` | Represents an online delivery order with a fixed PHP 100 delivery fee and a required address. |
| `User` | `accounts.py` | `user_id`, `username`, `full_name`, `contact`, `address`; `customer()` | Represents a logged-in customer. It never holds the password or its hash. |
| `OrderService` | `transactions.py` | `products`, `orders`; `start()`, `build_order()`, `validate_stock()`, `place_order()`, `find_receipt()`, `orders_of()`, `change_customer()`, `cancel_order()`, `delete_order()`, `dashboard()` | Coordinates validation, ownership checks, and repository operations for orders. |
| `AccountService` | `transactions.py` | `users`; `register()`, `login()`, `reset_password()` | Validates registration, login, and password reset and returns a `User`. |
| `Repository` | `database.py` | `_path`; `connect()`, `create_schema()` | Provides shared SQLite connection and schema functionality. |
| `Connection` | `database.py` | `__enter__()`, `__exit__()` | Opens the database, commits on success, rolls back on error, and always closes. |
| `ProductRepository` | `database.py` | `initialize()`, `all()`, `find()`, `recipe()`, `ingredient_levels()`, `can_make()` | Loads the sample products, ingredients, and recipes; works out how many of each drink can be made; checks a whole cart against the ingredients. |
| `OrderRepository` | `database.py` | `add()`, `find_by_reference_number()`, `list_for_user()`, `update_customer()`, `cancel()`, `delete()`, `dashboard()` | Performs order-related database operations and internal reports. |
| `UserRepository` | `database.py` | `add()`, `find_credentials()`, `update_password()` | Saves users and retrieves a user with the stored salt and hash. |
| `DatabaseError` | `database.py` | Custom exception | Represents database access or operation errors. |


### 3.3 Classes, Constructors, and Objects

A class defines the attributes and methods of an object. The `__init__()` method initializes an object's attributes when it is created.

The `Product` class represents a product retrieved from the database:


```python
class Product:
    def __init__(self, code, name, price, servings, description="", lactose="", allergens="",
                 temperatures="Hot,Iced"):
        self.code = code
        self.name = name
        self.price = price
        self.servings = servings
        self.description = description
        self.lactose = lactose
        self.allergens = allergens
        self.temperatures = tuple(t.strip() for t in temperatures.split(",") if t.strip()) \
            or TEMPERATURES

    def is_orderable(self):
        return self.servings > 0

    def price_for(self, size):
        return self.price + SIZE_EXTRA[size]
```

`servings` is not a column in the database. `ProductRepository` calculates it from the ingredients each time the products are loaded (section 4.1), so the product and its availability can never disagree. The GUI only asks `is_orderable()`; it never shows the number.

The `User` class represents a customer who has logged in:

```python
class User:
    def __init__(self, user_id, username, full_name, contact, address=""):
        self.user_id = user_id
        self.username = username
        self.full_name = full_name
        self.contact = contact
        self.address = address

    def customer(self):
        return Customer(self.full_name, self.contact, self.address)
```

`customer()` is used to pre-fill the customer fields on the order page for a logged-in user.

The service constructors create or receive repository objects:

```python
class OrderService:
    def __init__(self, products=None, orders=None):
        self.products = products or ProductRepository()
        self.orders = orders or OrderRepository()


class AccountService:
    def __init__(self, users=None):
        self.users = users or UserRepository()
```

When a service is created without arguments, it creates its own repository objects. The main window creates `self.order_service = OrderService()` and `self.account_service = AccountService()`. The tests, or a different database file, can pass other repository objects.


### 3.4 Encapsulation

Encapsulation groups data and the operations that use it inside a class and controls how that data is changed. KaPe applies it in four places.

**The cart.** The `Cart` class stores cart items and provides methods for adding, removing, and clearing them. The GUI does not calculate cart totals itself.

```python
class Cart:
    def __init__(self):
        self.items = []

    def subtotal(self):
        return sum(item.subtotal() for item in self.items)

    def add(self, product, size, temperature, quantity):
        ...

    def remove(self, index):
        ...

    def clear(self):
        self.items.clear()
```

**The database connection.** The `Repository` class stores the database path in `_path` and centralizes connection handling in `connect()`.

**Passwords.** The password is handled only by `accounts.py` and the services. A `User` object never contains the password or its hash, so the logged-in user object that the GUI keeps cannot leak it. The salt and hash are read from the database only inside `AccountService.login()`.

**Ownership.** The rule "only the owner may change an order" is written once, in `OrderService`, and not in each button handler:

```python
def check_owner(self, user, order):
    if user is None:
        raise ValueError("Log in to change an order")
    if order.user_id != user.user_id:
        raise ValueError("You can only change your own orders")
```

Every change method calls `check_owner()` before it touches the database.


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

    def validate_customer(self):
        super().validate_customer()
        if not self.customer.address:
            raise ValueError("Delivery address is required for Online Delivery")
```

The child classes reuse the common order data and behavior from `Order`. `DeliveryOrder` specializes the base class by setting a delivery charge and by adding an address check to `validate_customer()`.

The repository classes inherit shared connection behavior from `Repository`:

```python
class ProductRepository(Repository):
    ...


class OrderRepository(Repository):
    ...


class UserRepository(Repository):
    ...
```

The main window and every page inherit from `QWidget`, so they reuse PyQt6's window behavior.

### 3.6 Polymorphism and Abstraction

Polymorphism allows the same method call to produce behavior based on the object's actual class. KaPe's order subclasses use the inherited `delivery_fee()` method, while the delivery subclass supplies a different `delivery_charge` value:

```python
class Order:
    delivery_charge = 0.0

    def delivery_fee(self):
        return self.delivery_charge

    def vat(self):
        return vat_on(self.subtotal())

    def total(self):
        return round(self.subtotal() + self.vat() + self.delivery_fee(), 2)
```

Calling `delivery_fee()` on an in-store or pickup order returns zero, while calling it on a delivery order returns the fixed PHP 100 fee. VAT is worked out from the drinks only, so the delivery fee is not taxed. `validate_customer()` is a second example: the same call checks only the name and contact number on an in-store or pickup order, but also checks the address on a delivery order. The service does not need to know which kind of order it has.

`vat_on()` uses `Decimal` with `ROUND_HALF_UP` so that the VAT is rounded to the centavo the same way a receipt would round it:

```python
def vat_on(amount):
    vat = Decimal(str(amount)) * Decimal(str(VAT_RATE))
    return float(vat.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
```

The `Order` class provides the common behavior shared by all order types, so the rest of the program can treat every order in the same way.

The `Repository` base class is an example of abstraction at the database layer. The child repositories use `connect()` to run SQL without repeating how a connection is opened, committed, rolled back, and closed. Likewise, the services hide SQL and password hashing from the GUI: a page calls `login()` or `cancel_order()` and does not know how they work.

## 4. SQLite Database Design

### 4.1 Database Overview

**Database system:** SQLite  
**Database file:** `kape.db`  
**Python module:** `sqlite3`  
**Database path:** The `DB_FILE` constant places the database in the same directory as `database.py`.


The database stores users, product information, the ingredients of each product, customer order details, the items included in each order, and transaction records. The schema is created using `CREATE TABLE IF NOT EXISTS` statements. Foreign-key enforcement is enabled whenever a connection is opened.

```text
users (1) ──────── (many) orders (1) ──────── (many) order_items (many) ──────── (1) products
                             |                                                         |
                          (1) |                                              (many)    | (1)
                             |                                          product_ingredients
                          (many)                                                 | (many)
                         transactions                                            |
                                                                              (1) |
                                                                          ingredients
```

A user can own many orders. An order may have no owner when it was placed as a guest. An order contains one or more order items and has a related transaction record. A product can appear in multiple order-item records.

**Ingredients and availability.** A product does not store a quantity. Instead, `product_ingredients` is the recipe of the product: one row for each ingredient with the amount used for one drink. `ingredients` holds the amount on hand. The number of drinks that can be made is calculated by the product query:

```sql
SELECT p.code, p.name, p.price, p.description, p.lactose, p.allergens, p.temperatures,
       COALESCE((SELECT MIN(i.quantity / r.amount)
                 FROM product_ingredients r
                 JOIN ingredients i ON i.ingredient_id = r.ingredient_id
                 WHERE r.product_code = p.code), 0) AS servings
FROM products p
```

For each ingredient of the drink, `quantity / amount` is the number of drinks that ingredient alone could make. The smallest of these is the number of drinks that can really be made. If any ingredient is 0, the result is 0 and the drink is unavailable. A product without a recipe also has 0 servings.

The sample ingredients are deliberately simple:

| Ingredient | Unit | Starting amount | Reorder level |
|---|---|---:|---:|
| Coffee beans | g | 2000 | 200 |
| Milk | ml | 6000 | 800 |
| Soy milk | ml | 3000 | 400 |
| Ice | g | 4000 | 500 |
| Cups | pcs | 100 | 15 |
| Syrup | ml | 600 | 80 |
| Chocolate | ml | 500 | 60 |
| Matcha powder | g | 150 | 20 |

| Drink | Ingredients used for one drink |
|---|---|
| Dark Coffee | Coffee beans 18 g, Cups 1 |
| Caffe Latte | Coffee beans 18 g, Milk 200 ml, Cups 1 |
| Cappuccino | Coffee beans 18 g, Milk 150 ml, Cups 1 |
| Caramel Macchiato | Coffee beans 18 g, Milk 200 ml, Syrup 30 ml, Cups 1 |
| Mocha | Coffee beans 18 g, Milk 180 ml, Chocolate 30 ml, Cups 1 |
| Matcha Latte | Matcha powder 4 g, Soy milk 220 ml, Cups 1 |

The Matcha Latte uses soy milk, so it stays available when the milk runs out and it is shown as lactose-free. The size of a drink does not change the amounts; this is a simplification.

The database uses three identifiers:

- **`user_id`:** Identifies an account. Orders store it in `orders.user_id`; it is empty (`NULL`) for guest orders.
- **`order_id`:** Internal identifier used by the database to connect related order records. It is not displayed on the receipt.
- **`reference_number`:** Unique, random, customer-facing identifier shown on the receipt and entered to retrieve a receipt.

**Internal order numbers.** `orders.order_no` is `AUTOINCREMENT`. SQLite keeps the highest number ever issued in its own table, `sqlite_sequence`, and `OrderRepository.add()` reads it to build the next `order_id`. Using that table, rather than the largest `order_no` that still exists, prevents a number from being reused after the newest order is deleted. Reusing a number would attach an old order's items and transaction to a new order.

### 4.2 Data Dictionary

**Table: `users`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| `user_id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique account identifier. |
| `username` | TEXT | NOT NULL, UNIQUE, COLLATE NOCASE | Login name; "Ana" and "ana" are the same name. |
| `password_salt` | TEXT | NOT NULL | Random value generated for this account. |
| `password_hash` | TEXT | NOT NULL | PBKDF2-HMAC-SHA256 hash of the password and salt. The password itself is never stored. |
| `full_name` | TEXT | NOT NULL | Customer name used to pre-fill orders. |
| `contact` | TEXT | NOT NULL | Contact number used to pre-fill orders. |
| `address` | TEXT | NOT NULL, DEFAULT '' | Optional default delivery address. |

**Table: `products`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| `code` | TEXT | PRIMARY KEY | Unique product code (used inside the program; the customer sees the name). |
| `name` | TEXT | NOT NULL | Product name. |
| `price` | REAL | NOT NULL, CHECK price >= 0 | Base product price. |
| `description` | TEXT | NOT NULL, DEFAULT '' | Full description of the drink; the first sentence is shown in the menu. |
| `lactose` | TEXT | NOT NULL, DEFAULT '' | Lactose information, for example `Lactose-free (no milk)` or `Contains lactose (milk)`. |
| `allergens` | TEXT | NOT NULL, DEFAULT '' | Allergens in the drink, for example `Milk`. |
| `temperatures` | TEXT | NOT NULL, DEFAULT 'Hot,Iced' | Temperatures the drink is served at, for example `Iced` or `Hot,Iced`. |

**Table: `ingredients`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| `ingredient_id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique ingredient identifier. |
| `name` | TEXT | NOT NULL, UNIQUE | Ingredient name, for example `Soy milk`. |
| `unit` | TEXT | NOT NULL | Unit of measure: g, ml, or pcs. |
| `quantity` | INTEGER | NOT NULL, CHECK quantity >= 0 | Amount on hand. |
| `reorder_level` | INTEGER | NOT NULL, DEFAULT 0 | Level at or below which the ingredient is reported as low. |

**Table: `product_ingredients`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| `product_code` | TEXT | NOT NULL, FOREIGN KEY to `products.code` | The drink. |
| `ingredient_id` | INTEGER | NOT NULL, FOREIGN KEY to `ingredients.ingredient_id` | The ingredient used. |
| `amount` | INTEGER | NOT NULL, CHECK amount > 0 | Amount of the ingredient used for one drink. |

The primary key is (`product_code`, `ingredient_id`), so an ingredient appears once in a recipe.

**Table: `orders`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| `order_no` | INTEGER | PRIMARY KEY AUTOINCREMENT | Numeric order record identifier. |
| `order_id` | TEXT | NOT NULL, UNIQUE | Internal order identifier used for relationships. |
| `reference_number` | TEXT | NOT NULL, UNIQUE | Unique customer-facing lookup code generated randomly at checkout. |
| `user_id` | INTEGER | FOREIGN KEY to `users.user_id`, may be NULL | Owner of the order; NULL for a guest order. |
| `timestamp` | TEXT | NOT NULL | Date and time when the order is saved. |
| `order_type` | TEXT | NOT NULL | In-Store, Online Pickup, or Online Delivery. |
| `customer_name` | TEXT | NOT NULL, DEFAULT '' | Customer name. |
| `customer_contact` | TEXT | NOT NULL, DEFAULT '' | Customer contact number retained for order processing. |
| `customer_address` | TEXT | NOT NULL, DEFAULT '' | Customer delivery address, when applicable. |
| `subtotal` | REAL | NOT NULL | Price of the drinks before VAT and delivery fee. |
| `vat` | REAL | NOT NULL | 14% VAT on the subtotal. |
| `delivery_fee` | REAL | NOT NULL | Delivery fee applied to the order. |
| `total` | REAL | NOT NULL | Final order amount: subtotal + VAT + delivery fee. |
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
| `price` | REAL | NOT NULL | Unit price saved for the item (including the size extra). |
| `quantity` | INTEGER | NOT NULL, CHECK quantity > 0 | Number of units ordered. |

**Table: `transactions`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| `transaction_id` | TEXT | PRIMARY KEY | Unique transaction identifier. |
| `order_id` | TEXT | NOT NULL, FOREIGN KEY to `orders.order_id` | Internal order identifier associated with the transaction. |
| `timestamp` | TEXT | NOT NULL | Transaction date and time. |
| `amount` | REAL | NOT NULL | Transaction amount. |
| `payment_method` | TEXT | NOT NULL | Payment method used. |

The internal report lists every ingredient whose quantity is equal to or below its `reorder_level` as a low ingredient. This result is not displayed in the GUI.

`sqlite_sequence` is an additional table that SQLite creates and maintains by itself for `AUTOINCREMENT` tables. It is not part of the `SCHEMA` string.

### 4.3 Creating Tables

The schema is stored in the `SCHEMA` string in `database.py` and is executed by `create_schema()`.

```sql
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
```

The `CREATE TABLE IF NOT EXISTS` statement prevents an error when the database setup runs again and the tables already exist.

### 4.4 CRUD Operations

CRUD stands for Create, Read, Update, and Delete. These operations are available to logged-in customers for their own orders, so no management side is needed.

| Operation | Method | Who can use it | Application feature |
|---|---|---|---|
| Create | `UserRepository.add(username, salt, password_hash, full_name, contact, address)` | Anyone | Registers an account. |
| Create | `OrderRepository.add(order)` | Guest or logged-in | Saves an order, its items, and its transaction. |
| Read | `ProductRepository.all()`, `find(code)`, `recipe(code)`, `ingredient_levels()` | Guest or logged-in | Retrieves product records with their availability, recipes, and ingredient levels. |
| Read | `OrderRepository.find_by_reference_number(reference_number)` | Guest or logged-in | Retrieves an order and its items for a receipt. |
| Read | `OrderRepository.list_for_user(user_id)` | Logged-in | Retrieves the user's own orders for My Orders. |
| Read | `UserRepository.find_credentials(username)` | Login only | Retrieves a user with the stored salt and hash. |
| Update | `OrderRepository.update_customer(order, user_id)` | Owner | Updates the customer details of a Pending order. |
| Update | `OrderRepository.cancel(order, user_id)` | Owner | Changes a Pending order to Cancelled and returns the ingredients. |
| Delete | `OrderRepository.delete(order_id, user_id)` | Owner | Deletes a Cancelled order and its related records. |

Example parameterized SQL for using up an ingredient:

```python
conn.execute(
    """
    UPDATE ingredients
    SET quantity = quantity - ?
    WHERE ingredient_id = ? AND quantity >= ?
    """,
    (amount, ingredient_id, amount)
)
```

The question-mark placeholders keep the SQL command separate from the values being supplied. This helps prevent SQL injection and handles values safely.

**Ownership is checked twice.** `OrderService` calls `check_owner()` before any change. The SQL statement also contains the owner, so a mistake in one layer cannot change another user's order:

```python
cursor = conn.execute(
    """
    UPDATE orders
    SET status = 'Cancelled'
    WHERE order_id = ? AND user_id = ? AND status = 'Pending'
    """,
    (order.order_id, user_id)
)
if cursor.rowcount == 0:
    raise ValueError("Only your own Pending orders can be cancelled")
```

A guest order has `user_id = NULL`. In SQL, `user_id = ?` is never true for NULL, so no account can match a guest order.

### 4.5 Transaction Handling

Placing an order involves multiple database operations. The system must save the order, insert its order items, use up the ingredients, and record the transaction. Cancelling an order also involves several operations: the status change and the return of the ingredients of every item. Deleting removes the transaction, the items, and the order.

All the operations of one action must succeed together. If an operation fails, the database rolls back the incomplete changes to prevent an order from being partially saved or the ingredients from being incorrectly updated.

The rollback is performed by the `Connection` class, which every repository method uses in a `with` statement:

```python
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
```

If the block finishes normally, the changes are committed. If an exception occurs, the changes are rolled back. The connection is always closed. SQLite errors are converted into `DatabaseError`; other errors, such as a `ValueError` for not enough ingredients, pass through unchanged.


The `OrderRepository.add()` method performs all order-saving operations within one connection:

```python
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
```

**Explanation:** The method generates a unique Reference Number and the next internal `order_id`, then saves the main order record with its owner (`NULL` for a guest), its VAT, and its total. For each ordered item it looks up the recipe of the drink and subtracts every ingredient (amount in the recipe multiplied by the quantity ordered). If any ingredient is not enough, it raises `NOT_ENOUGH` and everything done so far is rolled back. After the items, it records the transaction. The check and the update happen in one SQL statement (`WHERE quantity >= ?`), so two customers cannot both take the last of an ingredient.

Before `add()` is called, `OrderService.validate_stock()` calls `ProductRepository.can_make()`, which adds up the ingredients needed by the whole cart and compares them with what is on hand. This catches two different drinks that share the same last cup or the last of the milk. The customer sees only one general message, `Sorry, we don't have enough ingredients for this order. Please reduce the quantities or remove a drink.`, and never the numbers.

The cancel operation returns the ingredients in the same transaction as the status change:

```python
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
```

Because the status change updates only a Pending order, a second cancel finds no row and raises an error before any ingredient is returned. Ingredients therefore cannot be returned twice.

### 4.6 Database Error Handling

The database module defines `DatabaseError` and converts SQLite errors into this custom exception. Each button handler in the GUI that can fail uses its own `try`/`except (ValueError, DatabaseError)` block and shows the message with `QMessageBox.warning()`.

Possible database errors include:

- `sqlite3.IntegrityError` – Occurs when a constraint is violated, for example a duplicate username.
- `sqlite3.OperationalError` – May occur when the database file cannot be opened or an SQL statement cannot be completed.
- `sqlite3.DatabaseError` – General database-related error.

Validation errors are handled by the service layer and shown as user-friendly messages. An unknown or empty Reference Number gives the same message, `Receipt not found. Check the Reference Number.`, so the message does not reveal which references exist. A failed login always gives `Invalid username or password`, whether the username or the password was wrong. Internal database identifiers are not shown in messages.


## 5. PyQt GUI Design and Integration

The graphical interface is built on top of the account, ownership, and database layers. This section describes the final interface.

### 5.1 Screen Layout

`KaPeWindow` inherits from `QWidget`. The window has a fixed size of 1200 x 720 pixels (`setFixedSize`), and every widget is placed at a fixed x, y, width, and height with `setGeometry`; no layout managers are used, so the user cannot resize the window. The welcome screen is a fixed 1000 x 720 area centered on a dark backdrop that covers the whole window. After the welcome screen, the window contains:

- a **header bar** that shows the shop name, the current status (`Guest` or `Logged in as <username>`), and the buttons Log in / Register or Log out;
- a **navigation row** with the buttons New Order, My Orders, and Find Receipt;
- a `QStackedWidget` that shows one page at a time.

There is no status line. Changes are confirmed with an information pop-up (`KaPeWindow.say()`), for example "Order details updated", "Order cancelled", "Order deleted", "Receipt image saved", "Account created. Log in with your new username.", and "Password changed. Log in with your new password."

The window uses a single style sheet (colors, fonts, button styles, table styles) so that every page has the same appearance.

**Welcome screen (shown first):** a dark coffee-colored screen, styled after a mobile login screen, in a 1000 x 720 area. The form elements are centered at x = 320 with a width of 360 pixels. There are no Google or Apple sign-in buttons and no "Remember me". The logo area shows `assets/kape_icon.png` when that file exists; otherwise a "K" badge is drawn.

![Login window](screenshots/login_window.png)

*login_window.png:* The default screen when the application starts. It shows the Log in form, the Forgot Password? link, the Continue as Guest button, and the Sign Up link.

| Element | x | y | Width | Height |
|---|---|---|---|---|
| Badge "K" | 455 | 36 | 90 | 90 |
| Username box | 320 | 306 | 360 | 42 |
| Password box | 320 | 360 | 290 | 42 |
| Forgot Password? link | 520 | 404 | 160 | 20 |
| Log in button | 320 | 432 | 360 | 46 |
| Continue as Guest button | 320 | 526 | 360 | 46 |
| Sign Up link | 528 | 594 | 100 | 28 |

The registration form is not shown on the welcome screen. It appears only after the user clicks **Sign Up**, and it replaces the login form. It has a password box and a **Confirm password** box, and the password rules are listed on the right side of the form.

![Registration window](screenshots/register_window.png)

*register_window.png:* The registration form with all required fields: username, password, confirm password, full name, contact number, and the optional address.

Each rule is shown as text in the screen, not in a pop-up. A rule that is met starts with a check mark and is green; a rule that is missing starts with a cross and is red. All eight rules are visible at the same time and update after every typed character, including when the username or the confirm password changes. The **Register** button stays disabled until all eight rules are green.

![Password rules](screenshots/register_rules.png)

*register_rules.png:* The registration form with the password rules. Each rule is green when it is met and red when it is missing, and Register stays disabled until all rules are green.

The **Forgot Password?** link opens a reset form in the same place. The user enters the username and the contact number saved on the account, then a new password and its confirmation. The same eight rules are listed and updated while typing, and the **Reset Password** button stays disabled until all are green. **Back to Log in** returns to the login form.

![Reset password window](screenshots/reset_password_window.png)

*reset_password_window.png:* The Reset Password form with the username, contact number, new password, and the password rules.

The **Log in** link switches back to the login form. Each password box has its own Show/Hide button. The application opens on this screen, and the header buttons and the navigation row stay hidden until the user logs in or chooses Continue as Guest. Registering or resetting a password does not log the user in; it returns to the login form, fills in the username, and shows a pop-up. The password rules are listed in section 6.3.

![Registration success](screenshots/register_success.png)

*register_success.png:* The pop-up shown after a successful registration. The user returns to the login form with the new username filled in.

**Header and navigation (after the welcome screen):**

For a logged-in user the header reads `Logged in as ana` with a `[Log out]` button, and My Orders is enabled. For a guest, My Orders is disabled and its label reads "My Orders (log in)". A guest can press Log in or Register in the header to return to the welcome screen; the cart is kept. Log out also returns to the welcome screen. Every login or logout also resets the Find Receipt page to its empty state, so a receipt found as a guest is not left on the screen for the next account.

![New Order (logged in)](screenshots/new_order_logged_in.png)

*new_order_logged_in.png:* The New Order page after logging in. The header shows the username and the Log out button, and My Orders is enabled.

![New Order (guest)](screenshots/new_order_guest.png)

*new_order_guest.png:* The New Order page after choosing Continue as Guest. The header shows Guest, and My Orders is disabled because a guest has no order history.

**New Order page:** the page is split into two columns. The menu is on the left. The order list and the price breakdown are on the right, and the breakdown is the largest and most highlighted part of the screen.

| Area | x | y | Width | Height |
|---|---|---|---|---|
| Menu table (image, name, short description, price) | 0 | 28 | 600 | 418 |
| Drink, size, temperature, quantity, Add to Cart | 0 | 472 | 600 | 30 |
| Order list table | 620 | 28 | 540 | 150 |
| Remove and Clear Cart buttons | 620 | 184 | 230 | 30 |
| Price breakdown box | 620 | 222 | 540 | 154 |
| Order type and payment boxes | 620 | 402 | 540 | 30 |
| Customer name and contact boxes | 620 | 458 | 540 | 30 |
| Address box | 620 | 514 | 390 | 30 |
| Checkout button | 1020 | 512 | 140 | 34 |

The breakdown box lists the drinks at their base price, the size extras, VAT(14%), and the delivery fee (a fixed PHP 100.00 only for Online Delivery), then the total in large bold text. The amounts above the line always add up to the total. The Unit column of the order list already includes the size extra, so Amount is Unit multiplied by Qty. For a logged-in user, name, contact, and address are pre-filled from the account and can be changed for this order.

![New Order window](screenshots/new_order_window.png)

*new_order_window.png:* The New Order page with the menu, the order list, the price breakdown with VAT, and the total.

![Online Delivery order](screenshots/order_delivery.png)

*order_delivery.png:* The New Order page with Online Delivery selected. The address field is enabled and the delivery fee of PHP 100.00 is added to the total.

**What the customer cannot see.** The menu has no stock column and no quantity appears anywhere in the customer's screens or messages. A drink that cannot be made is still listed, but its cells are greyed out, its description reads "Currently unavailable", and its cells have no item flags (`Qt.ItemFlag.NoItemFlags`), so it cannot be clicked or selected. It is also left out of the Drink box, so it cannot be added to the cart.

![Unavailable drink](screenshots/unavailable_drink.png)

*unavailable_drink.png:* A drink that cannot be made is greyed out and its description reads Currently unavailable. It cannot be selected or ordered.

**Product images and details.** Each menu row shows a small image (52 x 52 pixels) and the first sentence of the description. The program looks for `assets/<code>.png` (for example `assets/P002.png`); if there is none, it uses `assets/kape_icon.png`; if that is also missing, it draws a colored square with the first letter of the drink. Selecting a drink and pressing **View Details**, or double-clicking the row, opens a separate details window (`ProductDialog`) with a larger image, the name, the price and size extras, the temperatures served, the full description, the lactose information (green for lactose-free, red when it contains lactose), and the allergens. It shows no stock information.

![Product details](screenshots/product_details.png)

*product_details.png:* The product details window showing the price, temperatures, description, lactose information, and allergens of a drink.

**Temperatures.** Each drink lists the temperatures it is served at in the `temperatures` column. When a drink is selected, the temperature box offers only those choices: Iced Coffee offers only Iced and Cappuccino offers only Hot. `Cart.add()` repeats the check, so a wrong temperature is rejected even without the GUI.

**Checkout confirmation and receipt.** Pressing **Checkout** does not show only a total. It opens a confirmation pop-up (`confirm_order()`) with the full breakdown of the purchase in the style of the receipt: each item with its size, temperature, and amount, then Total Price, VAT(14%), Delivery Charges, and Grand Total, with the buttons **Place Order** and **Back**. After **Place Order**, the order is saved and the receipt window (`ReceiptDialog`, 500 x 670) opens. The receipt window has **Save as Image** and **Close**.

![Checkout confirmation](screenshots/checkout_confirmation.png)

*checkout_confirmation.png:* The confirmation pop-up with the full breakdown of the order, shown before the customer presses Place Order.

The receipt follows the layout of a store receipt: brown bars at the top and bottom, the date, the logo, the title, the reference, a shaded block with the items, the totals, and the delivery address and contact person at the bottom. It is built as HTML by `build_receipt_html()` in `transactions.py`, shown in a `QTextEdit`, and saved as a PNG by drawing the same `QTextDocument` onto a `QPixmap`. There is no "PAID" stamp, because the payment is only recorded and not verified by a gateway. The receipt for a cancelled order says "This order was cancelled".

![Checkout receipt](screenshots/checkout_receipt.png)

*checkout_receipt.png:* The receipt window after a successful checkout, showing the Reference Number and the order details.

![Receipt saved](screenshots/receipt_saved.png)

*receipt_saved.png:* The pop-up shown after the receipt is saved as an image, with the path of the saved file.

**My Orders page (logged-in only):** the order list is on the left and the selected order is on the right.

| Area | x | y | Width | Height |
|---|---|---|---|---|
| View filter box | 50 | 2 | 200 | 32 |
| Receipt box | 620 | 0 | 540 | 330 |
| Name and contact boxes | 620 | 358 | 540 | 30 |
| Address box | 620 | 414 | 540 | 30 |
| Update, Cancel, and Delete buttons | 620 | 458 | 540 | 36 |
| Save Receipt as Image button | 620 | 506 | 540 | 36 |

The view filter has three choices: **Most recent** (newest first), **Oldest** (oldest first), and **Cancelled** (only cancelled orders). The buttons follow the order rules: Update Order and Cancel Order are enabled only for a Pending order, and Delete Order is enabled only for a Cancelled order. The service still checks the rules if a button is used incorrectly. The receipt on this page shows the contact number and address, because the user owns the order.

![My Orders window](screenshots/my_orders_window.png)

*my_orders_window.png:* The order history of a logged-in user with one order selected. Its receipt and customer details are shown on the right.

![Cancelled order](screenshots/my_orders_cancelled.png)

*my_orders_cancelled.png:* A cancelled order in My Orders. Update Order and Cancel Order are disabled and Delete Order is enabled.

![Order updated](screenshots/order_updated.png)

*order_updated.png:* The pop-up shown after the customer details of a Pending order are updated.

**Find Receipt page (guest or logged-in):**

When a receipt is found, it is shown in the receipt area of the page and also in the receipt window, which has the Save as Image button. This page never has edit, cancel, or delete buttons. A logged-in owner who wants to change an order opens it from My Orders. A receipt found here for any order hides the contact number and the delivery address, because anyone who has the Reference Number can view it.

![Find Receipt window](screenshots/find_receipt_window.png)

*find_receipt_window.png:* The Find Receipt page after entering a valid Reference Number. This page works for guests and for logged-in users.


### 5.2 GUI Components

| PyQt component | Purpose |
|---|---|
| `QWidget` | Provides the main window and each page. |
| `QStackedWidget` | Shows one page at a time. |
| `setGeometry`, `setFixedSize` | Place every widget at a fixed x, y, width, and height in a window of fixed size. |
| `QLabel` | Displays field names, section labels, the header status, product images, and the password rule lines. |
| `QDialog` | Shows the product details window and the receipt window. |
| `QPixmap`, `QPainter`, `QIcon` | Draw and show the product images and render the receipt as an image. |
| `QTextDocument` | Holds the receipt HTML so it can be drawn into an image. |
| `QFileDialog` | Lets the customer choose where to save the receipt image. |
| `QLineEdit` | Accepts the Reference Number, username, password (hidden), customer name, contact number, and address. |
| `QComboBox` | Allows selection of drink, size, temperature, order type, payment method, and the My Orders view. |
| `QSpinBox` | Accepts the item quantity. |
| `QPushButton` | Performs user actions such as Add to Cart, Checkout, Log in, Register, Log out, Find Receipt, Update, Cancel, Delete, and Save as Image. |
| `QTableWidget` | Displays products, cart items, and the user's orders. |
| `QTableWidgetItem` | Holds the text displayed in table cells; its flags are cleared for an unavailable drink. |
| `QTextEdit` | Displays receipts in read-only mode. |
| `QMessageBox` | Displays warnings, confirmations, the checkout breakdown, and information pop-ups. |

### 5.3 Signals, Slots, and Event Handling

PyQt signals and slots connect a user action to a method. The source connects the widgets in this pattern:

```python
self.tbl_products.cellClicked.connect(self.pick_product)
self.tbl_products.cellDoubleClicked.connect(self.double_clicked)
self.btn_details.clicked.connect(self.open_details)
self.cmb_product.currentIndexChanged.connect(self.product_changed)
self.txt_reg_pass.textChanged.connect(self.update_register_rules)
self.btn_forgot.clicked.connect(lambda: self.show_view("reset"))
self.btn_add.clicked.connect(self.add_item)
self.btn_checkout.clicked.connect(self.checkout)
self.btn_find.clicked.connect(self.find_receipt)
self.btn_image.clicked.connect(self.save_image)
self.btn_login.clicked.connect(self.login)
self.btn_register.clicked.connect(self.register)
self.tbl_orders.cellClicked.connect(self.open_order)
self.btn_cancel.clicked.connect(self.cancel_order)
self.cmb_type.currentTextChanged.connect(self.order_type_changed)
```

When a user clicks a product row, `pick_product()` is called; it ignores a drink that is unavailable. Choosing a drink calls `product_changed()`, which fills the temperature box with the temperatures of that drink. Changing the order type calls `order_type_changed()`, which enables or disables the address field and updates the delivery fee in the breakdown. A successful login or logout makes `KaPeWindow` update the header, enable or disable My Orders, pre-fill or clear the customer fields on the order page, and reset the Find Receipt page.

### 5.4 Integration Workflow

**Guest workflow**

1. The application starts and creates the `KaPeWindow` object, which creates an `OrderService` and an `AccountService`, initializes the database (including the sample products, ingredients, and recipes), and shows the welcome screen.
2. The guest chooses Continue as Guest on the welcome screen. The header shows `Guest`. The guest selects available drinks, sizes, temperatures, and quantities, and adds them to the cart.
3. The guest chooses an order type and payment method and enters a name and contact number (and an address for delivery).
4. Checkout builds the order with no owner and shows the breakdown for confirmation. After the guest presses Place Order, the service checks the ingredients and saves everything in one transaction.
5. The receipt window opens. The guest can save it as an image right away, and can enter the Reference Number later on the Find Receipt page to view the order, read-only.

**Logged-in workflow**

1. The user registers (once) and logs in. `AccountService.login()` returns a `User`, which `KaPeWindow` keeps in memory.
2. The header shows `Logged in as <username>`. The order page pre-fills the customer details from the account.
3. Checkout builds the order with the user as owner and saves it as above.
4. On My Orders, `OrderService.orders_of(user, view)` lists the user's orders in the chosen view. Selecting one shows its receipt and details.
5. Update Order, Cancel Order, and Delete Order call the matching `OrderService` method with the current user. The service checks the owner and the status, and the repository applies the change in one transaction. A pop-up confirms the change.
6. Log out clears the user from memory and returns to the welcome screen.

Internal reporting is handled by program/database methods and has no screen.

## 6. Implemented System Functions

The following table lists the main functions and methods of the application and its supporting layers. All of them are implemented in the final source code.

| Function / method | Responsibility | Layer |
|---|---|---|
| `KaPeWindow.__init__()` | Creates the services, cart, pages, and navigation. | PyQt GUI |
| `KaPeWindow.show_gate()` / `enter_app()` | Show the welcome screen; enter the application as a guest or as a user. | PyQt GUI |
| `KaPeWindow.login_changed()` | Updates the header, navigation, pre-filled fields, and the Find Receipt page after login or logout. | PyQt GUI |
| `KaPeWindow.say()` | Shows an information pop-up after a change. | PyQt GUI |
| `OrderPage.load_products()` | Retrieves all products and shows them; unavailable ones are greyed out and left out of the Drink box. | GUI / repository |
| `OrderPage.product_changed()` | Offers only the temperatures of the selected drink. | GUI |
| `OrderPage.load_cart()` | Refreshes the order list and the price breakdown (base price, size extras, VAT, delivery fee, total). | GUI / ordering logic |
| `OrderPage.open_details()` | Opens the product details window for the selected drink. | GUI |
| `OrderPage.checkout()` | Builds the order, shows the breakdown for confirmation, saves, and shows the receipt window. | GUI / service |
| `product_image()` / `fill_products()` | Load or draw the product image and fill the menu rows. | GUI |
| `confirm_order()` | Shows the full breakdown of the purchase with Place Order and Back. | GUI |
| `ReceiptDialog` | The receipt window with Save as Image and Close. | GUI |
| `receipt_document()` / `receipt_pixmap()` | Build the receipt as a `QTextDocument` and draw it into an image. | GUI |
| `save_receipt_image()` | Save the receipt as a PNG chosen by the user. | GUI |
| `LoginPage.login()` / `register()` / `guest()` | Collect the values and call `AccountService`, or enter as a guest. | GUI |
| `LoginPage.show_view()` | Show the login form, the registration form (only after Sign Up is clicked), or the reset form (only after Forgot Password? is clicked). | GUI |
| `LoginPage.update_register_rules()` / `update_reset_rules()` | Mark each password rule green or red while the user types and enable or disable the button. | GUI |
| `LoginPage.reset_password()` | Collects the reset values and calls `AccountService`. | GUI |
| `MyOrdersPage.load_orders()` | Lists the user's own orders in the chosen view. | GUI / service |
| `MyOrdersPage.update_customer()` / `cancel_order()` / `delete_order()` | Apply the owner actions after confirmation. | GUI / service |
| `MyOrdersPage.save_image()` | Save the receipt of the opened order as an image. | GUI |
| `ReceiptPage.find_receipt()` | Retrieves a receipt by Reference Number and shows it read-only in the page and in the receipt window. | GUI / service |
| `ReceiptPage.reset()` | Clears the search box and the receipt. | GUI |
| `Cart.add()` / `remove()` / `clear()` | Manage the cart with validation (availability, temperature, quantity). | Ordering logic |
| `Cart.extras_total()` | Adds up the size extras of all cart lines. | Ordering logic |
| `Order.validate_customer()` | Checks name and contact for every order; `DeliveryOrder` also checks the address. | Ordering logic (polymorphic) |
| `Order.vat()` / `total()` | Work out the 14% VAT on the drinks and the final total. | Ordering logic |
| `Order.change_customer()` / `cancel()` / `ensure_deletable()` | Apply the status rules for Pending and Cancelled orders. | Ordering logic |
| `password_checks()` | Returns every password rule with a met / not met value. | Accounts logic |
| `check_password_strength()` / `check_confirmation()` | Reject a password that misses any rule or does not match its confirmation. | Accounts logic |
| `hash_password()` / `verify_password()` | Create and check a salted PBKDF2 hash. | Accounts logic |
| `User.customer()` | Converts account details to a `Customer`. | Accounts logic |
| `AccountService.register()` | Validates the registration values (including the confirmation) and saves the user. | Service |
| `AccountService.reset_password()` | Checks the username and contact number, validates the new password, and saves a new salt and hash. | Service |
| `AccountService.login()` | Finds the user and verifies the password. | Service |
| `OrderService.build_order()` | Creates the correct order object after checking the cart and sets the owner. | Service / ordering logic |
| `OrderService.validate_stock()` | Checks that every product exists, is available, and that the whole cart can be made from the ingredients. | Service |
| `OrderService.place_order()` | Validates the ingredients and saves the order. | Service |
| `OrderService.find_receipt()` | Validates the Reference Number and retrieves the order. | Service |
| `OrderService.orders_of()` | Returns the orders of one user in one of the three views. | Service |
| `OrderService.check_owner()` | Rejects a change by a guest or by another user. | Service |
| `OrderService.change_customer()` / `cancel_order()` / `delete_order()` | Check ownership and rules, then call the repository. | Service |
| `build_breakdown_html()` | Formats the purchase breakdown shown in the checkout confirmation. | Service |
| `build_receipt_html()` | Formats the order as the receipt; hides the contact and address when the receipt is looked up by Reference Number. | Service |
| `ProductRepository.initialize()` | Creates the tables and loads the sample products, ingredients, and recipes. | Database |
| `ProductRepository.all()` / `find()` | Load products with the number of drinks that can be made. | Database |
| `ProductRepository.can_make()` | Checks a whole cart against the ingredients. | Database |
| `OrderRepository.add()` | Saves the order, items, and transaction and uses up the ingredients. | Database |
| `OrderRepository.find_by_reference_number()` | Retrieves an order and its items. | Database |
| `OrderRepository.list_for_user()` | Retrieves the user's orders. | Database |
| `OrderRepository.update_customer()` / `cancel()` / `delete()` | Apply owner changes in one transaction; cancelling returns the ingredients. | Database |
| `OrderRepository.dashboard()` | Calculates sales, order counts, best sellers, and low ingredients for internal use. | Internal database/reporting |
| `UserRepository.add()` / `find_credentials()` / `update_password()` | Save a user; read a user with the salt and hash; replace the salt and hash. | Database |

### 6.1 Product and Cart Management

The order page displays a small image, the name with a short description, and the price of every drink. The customer never sees how much is left. The user selects a drink, drink size, temperature, and quantity. The `Cart` class validates the selection: the drink must be available, the temperature must be one the drink is served at, and the requested quantity, including what is already in the cart, must not exceed the number of drinks that can be made. When it does, the message is `Sorry, we can't make that many <drink> right now`, with no numbers. The cart merges lines when the product and customization are identical.

The user can remove a selected cart row or clear the cart. The subtotal is calculated from each cart item's unit price multiplied by its quantity. The breakdown box separates this subtotal into the base prices and the size extras, adds the VAT and the delivery fee, and gives the total.

The size options add the following amount to the product's base price:

| Size | Additional amount |
|---|---:|
| Small | PHP 0.00 |
| Medium | PHP 10.00 |
| Large | PHP 20.00 |

**Availability from ingredients.** A drink can be ordered only while every ingredient in its recipe is enough for at least one drink. When an ingredient reaches 0, every drink that needs it turns grey and cannot be selected. When the ingredient is restocked, the drinks become available again the next time the menu is loaded. A cart is checked as a whole before an order is saved, so two drinks that need the same last ingredient cannot both be ordered.

### 6.2 Order Types, Customer Details, Payment, and VAT

The application supports three order types: In-Store, Online Pickup, and Online Delivery. It provides Cash and GCash as payment selections.

A customer name and valid contact number are required for every order. Online Delivery also requires a delivery address. The contact number validation accepts 10 to 12 digits after spaces, hyphens, and a leading plus sign are removed.

Only Online Delivery adds the fixed PHP 100.00 delivery fee. Cash and GCash are recorded as selected payment methods. The application does not verify or process payments through an external payment gateway; the receipt identifies the payment status as `Recorded - Not Gateway Verified`.

**VAT.** A 14% VAT (`VAT_RATE = 0.14`) is added to the subtotal of the drinks, including size extras. The delivery fee is not taxed. The result is rounded to the centavo (half up), and the total is:

```text
Total = Subtotal + VAT + Delivery fee
```

For example, two Large Iced Coffee (PHP 120.00 each) have a subtotal of PHP 240.00 and a VAT of PHP 33.60, so the total is PHP 273.60 for In-Store or Pickup and PHP 373.60 for Online Delivery.

### 6.3 Accounts and Passwords

**Registration rules**

| Field | Rule |
|---|---|
| Username | 3 to 20 characters; letters, digits, and underscore only; not already used (the comparison ignores upper/lower case). |
| Password | 8 to 64 characters with at least one uppercase letter, one lowercase letter, one digit, and one special character (any character that is not a letter or digit); no spaces; must not contain the username (ignoring upper/lower case). The rules are listed by `password_checks()` in `accounts.py`, which the screen uses to mark each rule green or red while the user types, and `check_password_strength()` rejects the password if any rule is missing. |
| Confirm password | Must be identical to the password (`check_confirmation()`). |
| Full name | Required. |
| Contact number | Same rule as an order: 10 to 12 digits after removing spaces, hyphens, and a leading plus sign. |
| Address | Optional. |

**How passwords are stored.** The application never stores or compares plain passwords.

1. Registration creates a random salt with `secrets.token_hex(16)`.
2. The hash is `hashlib.pbkdf2_hmac("sha256", password, salt, iterations)` with 200,000 iterations, saved as hexadecimal text.
3. Login reads the salt and hash for the username, computes the hash of the typed password with the same salt, and compares the two values with `hmac.compare_digest()`.

The salt makes two accounts with the same password have different hashes. The large number of iterations makes guessing passwords slow. All three functions are in Python's standard library, so no extra package is needed.

If the username does not exist, `login()` still reports `Invalid username or password`, the same message as a wrong password.

**Forgot password.** The system has no e-mail or SMS service, so `AccountService.reset_password()` identifies the user with the username and the contact number saved at registration (spaces, hyphens, and a leading plus sign are ignored). If either does not match, the message is `Username and contact number do not match an account`, the same for an unknown username and a wrong number. If they match, the new password must follow the rules in this section and its confirmation, and a new random salt and hash replace the old ones. The user is not logged in afterward. A contact number is not a secret, so this is a simplified identity check for a school project; a real system would send a one-time link or code.

### 6.4 Ownership and Access Rules

An order can be changed only when all conditions are true:

1. A user is logged in.
2. `order.user_id` equals the logged-in user's `user_id`.
3. The status allows the action: Update Order and Cancel Order need `Pending`; Delete Order needs `Cancelled`.

Conditions 1 and 2 are checked in `OrderService.check_owner()` and again by the SQL statement. Condition 3 is checked by the `Order` class and again by the SQL statement. Guests have no `user` object, so they fail condition 1. Guest orders have no owner, so they fail condition 2 for everyone.

The GUI also hides or disables the buttons, but this is only a convenience. The rules do not depend on the GUI.

### 6.5 Checkout, Receipt, and Saving

Pressing Checkout asks `OrderService` to build an order for the guest or the current user. It then shows a confirmation pop-up with the **full breakdown of the purchase** and nothing else: each item with its size, temperature, and amount, Total Price, VAT(14%), Delivery Charges, and Grand Total. If the user presses **Place Order**, the service checks that the ingredients are enough and saves the order through `OrderRepository`. **Back** returns to the order screen with the cart unchanged.

The repository inserts the order, its order items, and its transaction record, then uses up the ingredients. These operations are performed within one database connection so a failure rolls back all the database changes.

After a successful checkout, the receipt window opens at once. The customer can press **Save as Image** to save a PNG. Cancelling the file dialog does nothing.

The receipt displays:

- Date and time
- The logo and the title "Thank you for placing the order"
- Reference Number
- Each item with quantity, size, temperature, unit price, and amount
- Payment selection and status, and the order status
- Total Price, VAT(14%), Delivery Charges, and Grand Total
- The delivery address (or the order type) and the contact person with the contact number

The internal `order_id` is never shown on the receipt. The contact number and the delivery address are shown only to the person who just placed the order and to the owner on My Orders. When a receipt is found by Reference Number on the Find Receipt page, they are hidden, because anyone who has the Reference Number can view it. All customer text is escaped before it is placed in the receipt HTML, so a name such as `<b>x</b>` is shown as text.

### 6.6 Receipt Lookup and My Orders

The Find Receipt page contains one input field labelled Reference Number and a Find Receipt button. During checkout, the application generates a unique, random, non-sequential Reference Number. An empty or unknown reference produces a not-found message without displaying order details. Save Receipt as Image is enabled only while a receipt is shown.

```text
User enters Reference Number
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
(contact and address hidden)
```

My Orders is the other way to reach an order. It does not use a Reference Number: it lists the orders whose `user_id` is the current user's. The View box chooses **Most recent** (newest first), **Oldest** (oldest first), or **Cancelled** (only cancelled orders). A user therefore sees only their own orders, and a guest sees none.

**Identifier distinction:**

| Identifier | Purpose | Customer visibility |
|---|---|---|
| `user_id` | Identifies an account and the owner of an order. | Not displayed |
| `order_id` | Internal database reference used to connect orders with order items and transactions. | Not displayed |
| `reference_number` | Unique identifier used to retrieve a receipt. | Shown on the receipt and entered in Find Receipt |

### 6.7 Internal Reporting and Ingredient Monitoring

The database includes an internal reporting method that can return total sales excluding cancelled orders, completed-order count, online-order count, total product count, sales by order type, recent transactions, best sellers, and low ingredients. These calculations are available through `OrderRepository.dashboard()` and `OrderService.dashboard()` but are not displayed in the interface, because KaPe has no management side.

An ingredient is reported as low when its quantity is equal to or below its `reorder_level` in the `ingredients` table. `ProductRepository.recipe()` and `ingredient_levels()` return the recipe of a drink and the level of every ingredient. To test an unavailable drink, set an ingredient to 0 directly in the database, for example `UPDATE ingredients SET quantity = 0 WHERE name = 'Milk'`.

## 7. Testing, Debugging, and Results

### 7.1 Test Environment

- Python version: 3.13.14
- PyQt version: 6.12.1
- Operating system: Windows 11
- Database: `kape.db`
- Test date: December 13, 2026

### 7.2 Test Matrix

| Test ID | Feature / Scenario | Input or precondition | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| T01 | Register a new account | User is on the login screen: Click "Sign Up"; Enter username, full name, contact number and address; Enter a password that meets all 8 rules; Enter the same password in Confirm Password; Click "Register" | All rule lines turn green and "Register" becomes enabled. Pop-up: "Account created. Log in with your new username." The login screen appears with the username filled in. | All rule lines turned green and Register became enabled. The pop-up "Account created. Log in with your new username." appeared and the login screen showed the username. | Pass |
| T02 | Register with a password that misses rules | User is on the Sign Up form: Enter valid account details; Enter the password "short" | Every rule that is not met is shown in red at the same time. "Register" stays disabled. | Every rule that was not met was shown in red and Register stayed disabled. | Pass |
| T03 | Register with a different confirm password | User is on the Sign Up form: Enter valid account details and a valid password; Enter a different password in Confirm Password | The match line turns red. "Register" stays disabled. | The match line turned red and Register stayed disabled. | Pass |
| T04 | Register with a password that contains the username | User is on the Sign Up form: Enter username "ana_1"; Enter the password "Ana_1#Pass1" | The "does not contain the username" rule turns red. "Register" stays disabled. | The "does not contain the username" rule turned red and Register stayed disabled. | Pass |
| T05 | Register with a username that is already taken | An account with the same username exists: Click "Sign Up"; Enter the existing username (any capitalization) and other valid details; Click "Register" | Warning pop-up: "Username is already taken". No account is created. | The warning "Username is already taken" appeared and no account was created. | Pass |
| T06 | Log in | An account exists: Enter username and password; Click "Log in" | The New Order screen opens. The header shows "Logged in as <username>", "My Orders" is enabled and "Log out" is visible. The order form is filled with the account's name, contact and address. | The New Order screen opened. The header showed "Logged in as <username>", My Orders was enabled, Log out was visible, and the order form was filled with the account's details. | Pass |
| T07 | Log in with a wrong password | An account exists: Enter the username; Enter a wrong password; Click "Log in" | Warning pop-up: "Invalid username or password". The user stays on the login screen. | The warning "Invalid username or password" appeared and the user stayed on the login screen. | Pass |
| T08 | Continue as guest | User is on the login screen: Click "Continue as Guest" | The New Order screen opens with the header "Guest". "My Orders" is disabled and shows "My Orders (log in)". | The New Order screen opened with the header "Guest". My Orders was disabled and showed "My Orders (log in)". | Pass |
| T09 | Show the password | User is on the login screen: Type a password; Click "Show" | The password characters become visible. | The password characters became visible. | Pass |
| T10 | Reset a forgotten password | An account exists: Click "Forgot Password?"; Enter the username and the registered contact number; Enter a new password that meets all rules and confirm it; Click "Reset Password" | Pop-up: "Password changed. Log in with your new password." The old password no longer works and the new password logs in. | The pop-up "Password changed. Log in with your new password." appeared. The old password was rejected and the new password logged in. | Pass |
| T11 | Reset a password with a wrong contact number | An account exists: Click "Forgot Password?"; Enter the username and a different contact number; Enter a valid new password and confirm it; Click "Reset Password" | Warning pop-up: "Username and contact number do not match an account". The password is not changed. | The warning "Username and contact number do not match an account" appeared and the password was not changed. | Pass |
| T12 | Log out | User is logged in: Click "Log out" | The login screen appears. The order form and cart are cleared. | The login screen appeared. The order form and the cart were cleared. | Pass |
| T13 | View the menu | User is on the New Order screen: Look at the menu on the left side | All 6 drinks are listed with image, name, short description and price. No stock column or quantity is shown. | All 6 drinks were listed with image, name, short description and price. No stock column or quantity was shown. | Pass |
| T14 | View product details | User is on the New Order screen: Click a drink in the menu; Click "View Details" (or double-click the drink) | A details window shows the image, name, price, temperatures served, description, lactose information and allergens. No stock information is shown. | The details window showed the image, name, price, temperatures, description, lactose information and allergens, with no stock information. | Pass |
| T15 | Select a drink from the menu | User is on the New Order screen: Click a drink row in the menu | The drink becomes the selected drink in the order form. | The clicked drink became the selected drink in the order form. | Pass |
| T16 | Temperature options follow the drink | User is on the New Order screen: Select "Iced Coffee"; Select "Cappuccino"; Select "Caffe Latte" | Iced Coffee offers only Iced. Cappuccino offers only Hot. Caffe Latte offers Hot and Iced. | Iced Coffee offered only Iced, Cappuccino offered only Hot, and Caffe Latte offered Hot and Iced. | Pass |
| T17 | Select an unavailable drink | An ingredient of a drink is used up: Look at the menu; Click the unavailable drink | The drink is shown greyed out as "Currently unavailable". It cannot be selected and is not in the drink list. | The drink was greyed out as "Currently unavailable". It could not be selected and was not in the drink list. | Pass |
| T18 | Add a drink to the cart | User is on the New Order screen: Select "Iced Coffee", size "Large", temperature "Iced"; Set quantity to 2; Click "Add to Cart" | The drink is added to the cart (unit 120.00, amount 240.00). The breakdown shows base price 200.00, size extras 40.00, VAT(14%) 33.60, delivery 0.00 and total 273.60. | The drink was added to the cart (unit 120.00, amount 240.00). The breakdown showed base price 200.00, size extras 40.00, VAT(14%) 33.60, delivery 0.00 and total 273.60. | Pass |
| T19 | Remove an item from the cart | The cart has an item: Click the item in the cart; Click "Remove" | The item is removed and the breakdown updates. | The item was removed and the breakdown updated. | Pass |
| T20 | Clear the cart | The cart has items: Click "Clear Cart" | The cart is empty and the breakdown shows 0.00. | The cart was empty and the breakdown showed 0.00. | Pass |
| T21 | Add more drinks than the shop can make | User is on the New Order screen: Select a drink; Set a very large quantity (for example 99); Click "Add to Cart" | Warning pop-up: "Sorry, we can't make that many <drink> right now". No quantity or stock number is shown. The cart is unchanged. | The warning "Sorry, we can't make that many <drink> right now" appeared. No quantity or stock number was shown and the cart was unchanged. | Pass |
| T22 | Remove without selecting an item | The cart has an item: Click "Remove" without selecting an item | Warning pop-up: "Select an item to remove". | The warning "Select an item to remove" appeared. | Pass |
| T23 | Checkout with an empty cart | The cart is empty: Click "Checkout" | Warning pop-up: "Cart is empty". | The warning "Cart is empty" appeared. | Pass |
| T24 | Checkout an In-Store order | The cart has an item: Select order type "In-Store" and payment "Cash"; Enter customer name and a valid contact number; Click "Checkout"; Review the confirmation and click "Place Order" | The confirmation pop-up shows the full breakdown: items, Total Price, VAT(14%), Delivery Charges and Grand Total. After "Place Order" the receipt window opens. The cart is cleared. The form is cleared for a guest; for a logged-in user it is refilled with the account's name, contact and address. | The confirmation pop-up showed the full breakdown: items, Total Price, VAT(14%), Delivery Charges and Grand Total. After Place Order the receipt window opened and the cart was cleared. The form was cleared for a guest and refilled with the account's details for a logged-in user. | Pass |
| T25 | Go back from the checkout confirmation | The cart has an item: Fill in the customer details; Click "Checkout"; Click "Back" in the confirmation | No order is placed. The cart and the form stay unchanged. | No order was placed. The cart and the form stayed unchanged. | Pass |
| T26 | Order with Online Delivery | The cart has an item: Select order type "Online Delivery"; Enter name, contact number and address; Click "Checkout" | The delivery fee is a fixed PHP 100.00 and the address field is enabled. The Grand Total is subtotal + VAT + 100.00 (for example 240.00 + 33.60 + 100.00 = 373.60). | The delivery fee was PHP 100.00 and the address field was enabled. The Grand Total was subtotal + VAT + 100.00 (240.00 + 33.60 + 100.00 = 373.60). | Pass |
| T27 | Order with Online Pickup | The cart has an item: Select order type "Online Pickup"; Enter name and contact number; Click "Checkout" and "Place Order" | The order is placed with a delivery fee of 0.00. No address is required. | The order was placed with a delivery fee of 0.00 and no address was required. | Pass |
| T28 | Checkout without a customer name | The cart has an item: Leave the customer name blank; Enter a contact number; Click "Checkout" | Warning pop-up: "Customer name is required". | The warning "Customer name is required" appeared. | Pass |
| T29 | Checkout with an invalid contact number | The cart has an item: Enter a name; Enter the contact number "123"; Click "Checkout" | Warning pop-up: "Enter a valid contact number (10 to 12 digits)". | The warning "Enter a valid contact number (10 to 12 digits)" appeared. | Pass |
| T30 | Delivery order without an address | The cart has an item: Select "Online Delivery"; Enter name and contact number; Leave the address blank; Click "Checkout" | Warning pop-up: "Delivery address is required for Online Delivery". | The warning "Delivery address is required for Online Delivery" appeared. | Pass |
| T31 | Drink becomes unavailable when an ingredient is 0 | An ingredient used by a drink is set to 0 in the database (for example Milk): Open the New Order screen | Every drink that needs the ingredient is shown as "Currently unavailable" and cannot be selected. Drinks that do not need it (Iced Coffee) stay available. | Every drink that needs the ingredient was shown as "Currently unavailable" and could not be selected. Drinks that do not need it (Iced Coffee) stayed available. | Pass |
| T32 | Drink is available again after restocking | A drink is unavailable: Set the missing ingredient back to a positive amount in the database; Open the New Order screen | The drink is shown normally and can be selected. | The drink was shown normally and could be selected. | Pass |
| T33 | Placing an order uses up ingredients | A drink is available: Place an order for 2 drinks | The order is placed. The ingredients of the drink are reduced in the database. The customer sees no stock numbers. | The order was placed and the ingredients of the drink were reduced in the database. The customer saw no stock numbers. | Pass |
| T34 | Order drinks that share the last ingredient | Only one cup is left: Add two different drinks to the cart; Click "Checkout" and "Place Order" | Warning pop-up: "Sorry, we don't have enough ingredients for this order. Please reduce the quantities or remove a drink." No order is placed and nothing is deducted. | The warning "Sorry, we don't have enough ingredients for this order. Please reduce the quantities or remove a drink." appeared. No order was placed and nothing was deducted. | Pass |
| T35 | Cancelling an order returns the ingredients | User is logged in and has a Pending order: Open My Orders and select the order; Click "Cancel Order" and confirm | The order becomes Cancelled and the ingredients are added back, so the drink can be ordered again. | The order became Cancelled and the ingredients were added back, so the drink could be ordered again. | Pass |
| T36 | View the receipt after checkout | An order was just placed: Place an order; Look at the receipt window | The receipt shows the date, "Thank you for placing the order", the reference ID, each item with size and temperature, Total Price, VAT(14%), Delivery Charges, Grand Total, delivery address and contact person. | The receipt showed the date, "Thank you for placing the order", the reference ID, each item with size and temperature, Total Price, VAT(14%), Delivery Charges, Grand Total, delivery address and contact person. | Pass |
| T37 | Save the receipt as an image | The receipt window is open: Click "Save as Image"; Choose a folder and file name; Click "Save" | A PNG file is saved. Pop-up: "Receipt image saved:" with the file path. | A PNG file was saved and the pop-up "Receipt image saved:" with the file path appeared. | Pass |
| T38 | Cancel saving the image | The receipt window is open: Click "Save as Image"; Cancel the file dialog | No file is created and no pop-up is shown. | No file was created and no pop-up was shown. | Pass |
| T39 | Find a receipt by reference number | A receipt exists: Open "Find Receipt"; Enter the reference number; Click "Find Receipt" | The receipt is shown in a pop-up and on the page. The contact number and address are hidden. "Save Receipt as Image" is enabled. | The receipt was shown in a pop-up and on the page. The contact number and address were hidden and Save Receipt as Image was enabled. | Pass |
| T40 | Find a receipt that does not exist | User is on the Find Receipt page: Enter "nonsense"; Click "Find Receipt" | Warning pop-up: "Receipt not found. Check the Reference Number." The save button stays disabled. | The warning "Receipt not found. Check the Reference Number." appeared and the save button stayed disabled. | Pass |
| T41 | Find Receipt resets when the account changes | A receipt is shown on the Find Receipt page: Log in or log out; Open "Find Receipt" | The search box and receipt are cleared and the save button is disabled. | The search box and receipt were cleared and the save button was disabled. | Pass |
| T42 | View my orders | User is logged in and has placed orders: Click "My Orders" | Only the orders of this account are listed with reference, date, type, total and status. | Only the orders of this account were listed with reference, date, type, total and status. | Pass |
| T43 | Filter my orders | User is logged in and has placed orders: Click "My Orders"; Choose "Most recent", "Oldest" and "Cancelled" in turn | Most recent lists newest first. Oldest lists oldest first. Cancelled lists only cancelled orders. | Most recent listed newest first, Oldest listed oldest first, and Cancelled listed only cancelled orders. | Pass |
| T44 | Open an order | User is logged in and has an order: Click an order in the list | The full receipt is shown with contact and address. The name, contact and address fields are filled in. | The full receipt was shown with contact and address, and the name, contact and address fields were filled in. | Pass |
| T45 | Update order details | A Pending order is selected: Change the customer name and address; Click "Update Order" | Pop-up: "Order details updated". The receipt shows the new details. | The pop-up "Order details updated" appeared and the receipt showed the new details. | Pass |
| T46 | Update with an empty name | A Pending order is selected: Clear the customer name; Click "Update Order" | Warning pop-up: "Customer name is required". The order is not changed. | The warning "Customer name is required" appeared and the order was not changed. | Pass |
| T47 | Cancel an order | A Pending order is selected: Click "Cancel Order"; Confirm "Cancel this order?" | Pop-up: "Order cancelled". The status becomes Cancelled. "Update Order" and "Cancel Order" are disabled and "Delete Order" is enabled. | The pop-up "Order cancelled" appeared. The status became Cancelled, Update Order and Cancel Order were disabled, and Delete Order was enabled. | Pass |
| T48 | Delete a cancelled order | A Cancelled order is selected: Click "Delete Order"; Confirm "Delete this order?" | Pop-up: "Order deleted". The order is removed from the list. | The pop-up "Order deleted" appeared and the order was removed from the list. | Pass |
| T49 | Cancel without selecting an order | User is logged in: Click "Cancel Order" without selecting an order | The "Cancel Order" button is disabled and cannot be clicked until an order is selected. | The Cancel Order button was disabled and could not be clicked until an order was selected. | Pass |
| T50 | Another user cannot see my orders | Two accounts exist and the first has orders: Log in with the second account; Click "My Orders" | The list is empty. Orders of the first account are not shown. | The list was empty. Orders of the first account were not shown. | Pass |
| T51 | Save an order receipt as an image | An order is selected in My Orders: Click "Save Receipt as Image" and choose a file | A PNG is saved with the pop-up "Receipt image saved:". | A PNG was saved and the pop-up "Receipt image saved:" appeared. | Pass |

### 7.3 Screenshot Evidence

The following screenshots are saved in the `screenshots` folder. The screenshots of the normal screens are in section 5.1.

**Login and registration tests**

- Duplicate Account (T05) — the error shown when registering with a username that already exists.

![Duplicate account](screenshots/test_duplicate_account.png)

- Invalid Registration (T02 to T04) — the validation error shown for missing or invalid registration details.

![Invalid registration](screenshots/test_invalid_registration.png)

- Login Failure (T07) — the message shown after entering a wrong username or password.

![Login failure](screenshots/test_login_failure.png)

**Validation and error tests**

- Not Enough Ingredients (T21 and T34) — the warning shown when the ingredients are not enough.

![Not enough ingredients](screenshots/test_not_enough_ingredients.png)

- Invalid Customer (T28 to T30) — the validation message shown for incomplete customer details.

![Invalid customer](screenshots/test_invalid_customer.png)

- Receipt Not Found (T40) — the warning shown when the Reference Number does not exist.

![Receipt not found](screenshots/test_receipt_not_found.png)

**Database evidence**

- Database Orders (T33) — the saved order records and their order items.

![Database orders](screenshots/test_database_orders.png)

- Database Ingredients (T33) — the ingredient quantities after an order.

![Database ingredients](screenshots/test_database_ingredients.png)

- Database Transactions (T33) — the saved transaction record of an order.

![Database transactions](screenshots/test_database_transactions.png)

- Users Table (T01) — the registered users with a password salt and hash instead of a plain-text password.

![Users table](screenshots/test_users_table.png)

## 8. Conclusion and Limitations

KaPe is a coffee shop ordering application developed using Python, PyQt6, and SQLite. The application is organized into GUI, ordering and account, service, and database layers. Guests can browse products, customize drinks, manage a cart, check out, save a receipt as an image, and view a read-only receipt with one unique Reference Number. Logged-in customers can also see their own orders and read, update, cancel, and delete them, which provides the full CRUD cycle without a management side.

Drink availability follows the ingredients: each drink has a recipe, the amounts are used up by orders and returned by cancellations, and a drink whose ingredient runs out becomes unavailable without the customer ever seeing a stock number. The price includes a 14% VAT and a fixed delivery fee, and the breakdown is shown on the order screen, in the checkout confirmation, and on the receipt.

The design protects order data in three ways: passwords are stored only as salted hashes, the receipt and error messages do not expose internal identifiers or contact details to a person who only has a Reference Number, and ownership is checked in both the service layer and the SQL statements.

The database design uses primary keys, foreign keys, constraints, parameterized SQL statements, and commit/rollback handling. The ordering classes represent the different order types, while the repositories handle user, product, ingredient, and order records.

**Limitations:**

- Cash and GCash are recorded as payment selections only; there is no payment gateway integration, so the receipt has no "PAID" mark.
- Online Pickup and Online Delivery do not include external service integration or live delivery tracking.
- Forgot Password checks only the username and the contact number, which is weaker than an e-mailed code; there is no password change screen for a logged-in user, no account lockout, and no limit on login attempts.
- The logged-in user is kept in memory only; closing the application logs the user out.
- An order placed as a guest has no owner, so no one can edit, cancel, or delete it.
- Anyone who has a Reference Number can view that receipt (without the contact number and address), because lookup does not require a login.
- There is no staff or administrator role, so internal reports and ingredient levels cannot be viewed or changed from the interface; ingredients are changed directly in the database.
- The size of a drink does not change the amount of ingredients used.
- VAT is added on top of the listed prices and is not applied to the delivery fee.
- Money values are stored as `REAL`, which is acceptable for this prototype but not for a real payment system.

Future improvements may include payment gateway integration, delivery status tracking, a reset code sent by e-mail or SMS, customer notifications, real product photos, an ingredient screen for staff, and a staff role. These are possible enhancements and are not claimed as completed features.

## 9. References

- Python Software Foundation. *Python Documentation*. https://docs.python.org/3/
- Python Software Foundation. *sqlite3 — DB-API 2.0 interface for SQLite databases*. https://docs.python.org/3/library/sqlite3.html
- Python Software Foundation. *hashlib — Secure hashes and message digests*. https://docs.python.org/3/library/hashlib.html
- Python Software Foundation. *secrets — Generate secure random numbers for managing secrets*. https://docs.python.org/3/library/secrets.html
- Python Software Foundation. *hmac — Keyed-hashing for message authentication*. https://docs.python.org/3/library/hmac.html
- Riverbank Computing. *PyQt6 Documentation*. https://www.riverbankcomputing.com/static/Docs/PyQt6/
- SQLite. *SQLite Documentation*. https://www.sqlite.org/docs.html
- SQLite. *SQLite Autoincrement*. https://www.sqlite.org/autoinc.html

## Appendix A. Example Project Layout

```text
KaPe/
├── main.py                 # KaPeWindow, style sheet, navigation, program entry
├── ui.py                   # shared interface helpers and colors
├── login_page.py           # LoginPage (login, Sign Up, Forgot Password, guest), Checklist
├── order_page.py           # OrderPage, ProductDialog
├── orders_page.py          # MyOrdersPage
├── receipt_page.py         # ReceiptPage
├── receipts.py             # ReceiptDialog, confirm_order, save-as-image
├── ordering.py             # Product, Cart, Customer, Order classes, VAT
├── accounts.py             # User, password hashing, registration checks
├── transactions.py         # OrderService, AccountService, receipt and breakdown HTML
├── database.py             # Connection, repositories, schema, ingredients and recipes
├── assets/
│   └── kape_icon.png       # logo and default product image (optional <code>.png per drink)
├── kape.db                 # created/initialized by the application
└── screenshots/
    ├── login_window.png
    ├── register_window.png
    ├── register_rules.png
    ├── reset_password_window.png
    ├── register_success.png
    ├── new_order_logged_in.png
    ├── new_order_guest.png
    ├── new_order_window.png
    ├── order_delivery.png
    ├── unavailable_drink.png
    ├── product_details.png
    ├── checkout_confirmation.png
    ├── checkout_receipt.png
    ├── receipt_saved.png
    ├── my_orders_window.png
    ├── my_orders_cancelled.png
    ├── order_updated.png
    ├── find_receipt_window.png
    ├── test_duplicate_account.png
    ├── test_invalid_registration.png
    ├── test_login_failure.png
    ├── test_not_enough_ingredients.png
    ├── test_invalid_customer.png
    ├── test_receipt_not_found.png
    ├── test_database_orders.png
    ├── test_database_ingredients.png
    ├── test_database_transactions.png
    └── test_users_table.png
```