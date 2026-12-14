<div align="center">

<img src="assets/kape_icon.png" width="110" alt="KaPe Logo">

# KaPe

**Fresh coffee, ordered your way.**

A desktop coffee shop ordering system where customers browse drinks, customize them, check out with VAT, and keep a receipt, as a guest or with an account.

![Python](https://img.shields.io/badge/Python-191B20?style=for-the-badge&logo=python&logoColor=F5C518)
![PyQt6](https://img.shields.io/badge/PyQt6-191B20?style=for-the-badge&logo=qt&logoColor=F5C518)
![SQLite](https://img.shields.io/badge/SQLite-191B20?style=for-the-badge&logo=sqlite&logoColor=F5C518)

[About](#about) · [Features](#features) · [Screenshots](#screenshots) · [Installation](#installation) · [Architecture](#system-architecture)

</div>

---

## About

**KaPe** is a Python-based desktop application for ordering coffee. Customers pick a drink, choose its size and temperature, add it to a cart, check out as In-Store, Online Pickup, or Online Delivery, and receive a receipt they can save as an image.

Every drink is made from a recipe of ingredients. When an ingredient runs out, the drinks that need it become unavailable. Customers never see a stock number.

Built with Python, PyQt6, and SQLite, KaPe keeps all of its data in a local database file.

This project was developed as an academic requirement for CS 26 – Software Development Fundamentals.

> KaPe is an independent academic project. Cash and GCash are recorded as selections only. The application does not connect to a payment gateway or an external delivery service.

---

## Features

### Accounts

- Register with a username, password, full name, contact number, and optional address
- Login and logout
- Continue as Guest without an account
- Forgot Password using the username and the saved contact number
- Real-time password requirements checklist
- Password visibility toggle
- Secure password hashing using PBKDF2-HMAC-SHA256 with a random salt

### Menu and Drinks

- Menu with a small image, name, short description, and price
- Product details window with the full description, lactose information, and allergens
- Size options: Small, Medium (+10), Large (+20)
- Temperature options that follow what each drink is served at
- Unavailable drinks are greyed out as "Currently unavailable" and cannot be selected

### Ordering and Checkout

- Cart with add, remove, and clear
- Order types: In-Store, Online Pickup, Online Delivery
- Payment selections: Cash and GCash
- Live price breakdown: base price, size extras, VAT (14%), delivery fee, and total
- Fixed PHP 100.00 delivery fee, only for Online Delivery
- Checkout confirmation that shows the full breakdown of the purchase
- Customer name, contact number, and delivery address validation

### Ingredients

- Every drink has a recipe of ingredients
- A drink is available only while every ingredient is enough for at least one drink
- The whole cart is checked before an order is saved
- Ingredients are used up by an order and returned when an order is cancelled
- One general message when ingredients are not enough, with no numbers shown

### Receipts

- Store-style receipt with the date, logo, Reference Number, items, totals, delivery address, and contact person
- Save the receipt as an image right after checkout
- Find a receipt with the unique Reference Number, as a guest or a customer
- Contact number and address are hidden when a receipt is found by Reference Number

### My Orders

- Logged-in customers see only their own orders
- Views: Most recent, Oldest, Cancelled
- Update customer details of a Pending order
- Cancel a Pending order
- Delete a Cancelled order
- Save the receipt of any opened order as an image

---

## Password Requirements

New accounts must satisfy the following requirements:

- 8–64 characters
- At least one uppercase letter (A-Z)
- At least one lowercase letter (a-z)
- At least one number (0-9)
- At least one special character
- No spaces
- Must not contain the username
- The confirm password must match

The registration and reset forms list every rule and mark it green when it is met and red when it is missing. The Register and Reset Password buttons stay disabled until all rules are green. Passwords are stored as salted hashes, never as plain text.

---

## Screenshots

### 01 / Welcome Screen

<img src="screenshots/login_window.png" alt="Login window">

The screen shown when the application starts, with the Log in form, the Forgot Password? link, Continue as Guest, and Sign Up.

### 02 / Registration

<img src="screenshots/register_window.png" alt="Registration window">

The registration form with every required field.

### 03 / Password Rules

<img src="screenshots/register_rules.png" alt="Password rules">

Each rule is green when it is met and red when it is missing. Register stays disabled until all are green.

### 04 / Reset Password

<img src="screenshots/reset_password_window.png" alt="Reset password window">

A user who forgot the password sets a new one with the username and the saved contact number.

### 05 / Registration Success

<img src="screenshots/register_sucess.png" alt="Registeration success">

The pop-up shown after a successful registration.

### 06 / New Order (Guest)

<img src="screenshots/new_order_guest.png" alt="New Order as a guest">

A guest sees "Guest" in the header, and My Orders is disabled.

### 07 / New Order (Logged In)

<img src="screenshots/new_order_logged_in.png" alt="New Order as a logged-in user">

A logged-in customer sees the username and a Log out button, and My Orders is enabled.

### 08 / New Order

<img src="screenshots/new_order_window.png" alt="New Order window">

The menu on the left, the order list and price breakdown with VAT on the right.

### 09 / Online Delivery

<img src="screenshots/order_delivery.png" alt="Online Delivery order">

The address field is enabled and the delivery fee of PHP 100.00 is added to the total.

### 10 / Unavailable Drink

<img src="screenshots/unavailable_drink.png" alt="Unavailable drink">

A drink that cannot be made is greyed out and cannot be selected.

### 11 / Product Details

<img src="screenshots/products_details.png" alt="Product details">

The full description, lactose information, and allergens of a drink.

### 12 / Checkout Confirmation

<img src="screenshots/checkout_confirmation.png" alt="Checkout confirmation">

The full breakdown of the purchase before the customer presses Place Order.

### 13 / Receipt

<img src="screenshots/checkout_receipt.png" alt="Checkout receipt">

The receipt shown after a successful checkout.

### 14 / Receipt Saved

<img src="screenshots/receipt_saved.png" alt="Receipt saved">

The pop-up shown after the receipt is saved as an image.

### 15 / My Orders

<img src="screenshots/my_orders_window.png" alt="My Orders">

The order history of a logged-in customer with one order selected.

### 16 / Order Updated

<img src="screenshots/order_updated.png" alt="Order updated">

The pop-up shown after the customer details of a Pending order are updated.

### 17 / Cancelled Order

<img src="screenshots/my_orders_cancelled.png" alt="Cancelled order">

Update Order and Cancel Order are disabled, and Delete Order is enabled.

### 18 / Find Receipt

<img src="screenshots/find_receipt_window.png" alt="Find Receipt">

A receipt found with a Reference Number. Contact number and address are hidden.

---

## Technology Stack

| Technology      | Purpose                            |
| --------------- | ---------------------------------- |
| Python          | Core programming language          |
| PyQt6           | Desktop graphical interface        |
| Qt Style Sheets | Interface styling                  |
| SQLite          | Local relational database          |
| sqlite3         | Database access from Python        |
| hashlib         | Password hashing                   |
| secrets         | Random salt and Reference Numbers  |
| hmac            | Safe password comparison           |
| Decimal         | VAT rounding                       |
| Visual Studio Code | Development environment         |
| Git / GitHub    | Version control and hosting        |

---

## System Architecture

```mermaid
flowchart TD
    A[Launch KaPe] --> B[Welcome Screen]

    B --> C[Sign Up]
    B --> D[Log in]
    B --> E[Continue as Guest]

    C --> F[Validate and hash password]
    F --> G[(SQLite Database)]
    D --> H[Verify credentials]
    H --> G

    H -->|Success| I[New Order]
    E --> I

    I --> J[Add drinks to cart]
    J --> K[Checkout confirmation]
    K --> L[Check ingredients]
    L --> G
    L --> M[Receipt]

    I --> N[Find Receipt]
    N --> G

    H -->|Logged in| O[My Orders]
    O --> P[Update]
    O --> Q[Cancel]
    O --> R[Delete]
    P --> G
    Q --> G
    R --> G
```

KaPe separates the interface, the ordering rules, the services, and the database into individual Python modules.

### System Components

| Component             | Responsibility                                          |
| --------------------- | ------------------------------------------------------- |
| Welcome screen        | Login, Sign Up, Forgot Password, and Continue as Guest  |
| New Order page        | Menu, cart, price breakdown, and checkout               |
| My Orders page        | A customer's own orders and the owner actions           |
| Find Receipt page     | Read-only receipt lookup by Reference Number            |
| Ordering classes      | Products, cart, customer, and the three order types     |
| Services              | Validation and ownership checks                         |
| Repositories          | All SQL, transactions, and ingredient handling          |

### Who Can Do What

| Action                                      | Guest | Logged-in customer     |
| ------------------------------------------- | ----- | ---------------------- |
| Place an order                              | Yes   | Yes, linked to account |
| View a receipt with a Reference Number      | Yes   | Yes                    |
| See My Orders                               | No    | Yes, own orders only   |
| Edit customer details                       | No    | Own Pending orders     |
| Cancel an order                             | No    | Own Pending orders     |
| Delete an order                             | No    | Own Cancelled orders   |
| Change an order of another account or guest | No    | No                     |

Ownership is checked in the service layer and again in the SQL statement.

---

## CRUD Operations

| Operation | Functionality                                         | Status    |
| --------- | ----------------------------------------------------- | --------- |
| Create    | Register an account; place an order with its items    | Completed |
| Read      | View menu, receipts, and My Orders                    | Completed |
| Update    | Edit customer details; cancel an order                | Completed |
| Delete    | Delete a Cancelled order with its items and transaction | Completed |

---

## Object-Oriented Programming

| Concept             | Implementation                                                                 |
| ------------------- | ------------------------------------------------------------------------------ |
| Classes and Objects | `Product`, `Cart`, `CartItem`, `Customer`, `Order`, `User`                     |
| Encapsulation       | `Cart` manages its items; `User` never holds a password; ownership in one place |
| Inheritance         | `InStoreOrder`, `PickupOrder`, `DeliveryOrder` extend `Order`; repositories extend `Repository` |
| Polymorphism        | `delivery_fee()` and `validate_customer()` behave differently per order type   |
| Abstraction         | `Repository.connect()` hides commit and rollback; services hide SQL and hashing |
| Modularity          | Separate Python modules for each screen and each layer                         |

---

## Database Design

KaPe uses SQLite to store accounts, products, ingredients, orders, and transactions locally.

### Tables

| Table                 | Purpose                                              |
| --------------------- | ---------------------------------------------------- |
| `users`               | Accounts with a salted password hash                 |
| `products`            | Drinks with price, description, lactose, allergens, temperatures |
| `ingredients`         | Amount on hand and reorder level of each ingredient  |
| `product_ingredients` | The recipe: amount of each ingredient per drink      |
| `orders`              | One row per order, with VAT, delivery fee, total, status |
| `order_items`         | The drinks in each order                             |
| `transactions`        | One payment record per order                         |

### Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    ORDERS ||--|| TRANSACTIONS : records
    PRODUCTS ||--o{ ORDER_ITEMS : "appears in"
    PRODUCTS ||--|{ PRODUCT_INGREDIENTS : "made from"
    INGREDIENTS ||--o{ PRODUCT_INGREDIENTS : "used in"

    USERS {
        INTEGER user_id PK
        TEXT username UK
        TEXT password_salt
        TEXT password_hash
        TEXT full_name
        TEXT contact
        TEXT address
    }

    PRODUCTS {
        TEXT code PK
        TEXT name
        REAL price
        TEXT description
        TEXT lactose
        TEXT allergens
        TEXT temperatures
    }

    INGREDIENTS {
        INTEGER ingredient_id PK
        TEXT name UK
        TEXT unit
        INTEGER quantity
        INTEGER reorder_level
    }

    PRODUCT_INGREDIENTS {
        TEXT product_code FK
        INTEGER ingredient_id FK
        INTEGER amount
    }

    ORDERS {
        INTEGER order_no PK
        TEXT order_id UK
        TEXT reference_number UK
        INTEGER user_id FK
        TEXT timestamp
        TEXT order_type
        REAL subtotal
        REAL vat
        REAL delivery_fee
        REAL total
        TEXT payment_method
        TEXT status
    }

    ORDER_ITEMS {
        INTEGER id PK
        TEXT order_id FK
        TEXT code FK
        TEXT size
        TEXT temperature
        REAL price
        INTEGER quantity
    }

    TRANSACTIONS {
        TEXT transaction_id PK
        TEXT order_id FK
        TEXT timestamp
        REAL amount
        TEXT payment_method
    }
```

### Ingredients and Recipes

| Ingredient    | Unit | Starting amount |
| ------------- | ---- | --------------: |
| Coffee beans  | g    | 2000 |
| Milk          | ml   | 6000 |
| Soy milk      | ml   | 3000 |
| Ice           | g    | 4000 |
| Cups          | pcs  | 100  |
| Syrup         | ml   | 600  |
| Chocolate     | ml   | 500  |
| Matcha powder | g    | 150  |

| Drink             | Ingredients used for one drink                          |
| ----------------- | ------------------------------------------------------- |
| Iced Coffee       | Coffee beans 18 g, Ice 150 g, Cups 1                    |
| Caffe Latte       | Coffee beans 18 g, Milk 200 ml, Cups 1                  |
| Cappuccino        | Coffee beans 18 g, Milk 150 ml, Cups 1                  |
| Caramel Macchiato | Coffee beans 18 g, Milk 200 ml, Syrup 30 ml, Cups 1     |
| Mocha             | Coffee beans 18 g, Milk 180 ml, Chocolate 30 ml, Cups 1 |
| Matcha Latte      | Matcha powder 4 g, Soy milk 220 ml, Cups 1              |

The number of drinks that can be made is calculated each time the menu loads, from the smallest `quantity / amount` among the drink's ingredients. A drink with 0 is unavailable.

### Order Statuses

| Status    | Description                                          |
| --------- | ---------------------------------------------------- |
| Pending   | A new order; details can be edited and it can be cancelled |
| Cancelled | A cancelled order; ingredients were returned; it can be deleted |

### Price Calculation

```text
Total = Subtotal + VAT (14% of the drinks) + Delivery fee
```

The delivery fee of PHP 100.00 applies only to Online Delivery and is not taxed.

### Data Integrity and Security

- Primary keys, foreign keys, and CHECK constraints
- Foreign-key enforcement on every connection
- Parameterized SQL queries
- Commit on success and rollback on any error
- Ingredient updates guarded by `WHERE quantity >= ?`
- Salted PBKDF2 password hashing
- Ownership checked in the service layer and in SQL
- Random, non-sequential Reference Numbers

The database file `kape.db` is created automatically on first launch.

---

## Project Structure

```text
KaPe_Application/
│
├── assets/
│   ├── kape_icon.png
│   ├── P001.png
│   ├── P002.png
│   ├── P003.png
│   ├── P004.png
│   ├── P005.png
│   └── P006.png
│
├── screenshots/
│   └── Application and test screenshots
│
├── main.py
├── ui.py
├── login_page.py
├── order_page.py
├── orders_page.py
├── receipt_page.py
├── receipts.py
├── ordering.py
├── accounts.py
├── transactions.py
├── database.py
│
├── CS26_Suizo_Lorence.md
├── KaPe_Test_Cases.docx
└── README.md
```

### Core Modules

| File               | Responsibility                                              |
| ------------------ | ----------------------------------------------------------- |
| `main.py`          | Main window, style sheet, navigation, and program entry     |
| `ui.py`            | Shared interface helpers and colors                         |
| `login_page.py`    | Login, Sign Up, Forgot Password, Continue as Guest          |
| `order_page.py`    | Menu, cart, price breakdown, checkout, product details      |
| `orders_page.py`   | My Orders                                                   |
| `receipt_page.py`  | Find Receipt                                                |
| `receipts.py`      | Receipt window, checkout confirmation, save as image        |
| `ordering.py`      | Product, cart, customer, order classes, VAT, delivery fee   |
| `accounts.py`      | User, password hashing, password rules                      |
| `transactions.py`  | Order and account services, receipt and breakdown HTML      |
| `database.py`      | Connection, repositories, schema, ingredients and recipes   |

### Product Images

The menu looks for `assets/<code>.png` for every drink. If that file is missing it uses `assets/kape_icon.png`, and if that is also missing it draws a colored square with the first letter of the drink.

| File       | Drink             |
| ---------- | ----------------- |
| `P001.png` | Iced Coffee       |
| `P002.png` | Caffe Latte       |
| `P003.png` | Cappuccino        |
| `P004.png` | Caramel Macchiato |
| `P005.png` | Mocha             |
| `P006.png` | Matcha Latte      |

---

## Installation

### Prerequisites

- Python 3.10 or later, compatible with PyQt6
- Git
- Windows desktop environment
- Visual Studio Code or another Python editor

### 1. Clone the Repository

```powershell
git clone https://github.com/Lorence-Suizo/KaPe_Application.git
cd KaPe_Application
```

### 2. Create a Virtual Environment

```powershell
py -m venv .venv
```

### 3. Activate the Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install PyQt6

```powershell
python -m pip install PyQt6
```

### 5. Run KaPe

```powershell
python main.py
```

The application creates its SQLite database and the sample drinks, ingredients, and recipes on first launch.

---

## Using KaPe

### Ordering as a Guest

1. Launch the application.
2. Click **Continue as Guest**.
3. Select a drink, a size, a temperature, and a quantity, then click **Add to Cart**.
4. Choose the order type and payment, and enter a name and contact number (and an address for delivery).
5. Click **Checkout**, review the breakdown, and click **Place Order**.
6. Save the receipt as an image, and keep the Reference Number.

### Ordering with an Account

1. Click **Sign Up**, complete the form, and register.
2. Log in with the new username.
3. Order as above. Your details are filled in for you.
4. Open **My Orders** to see, update, cancel, or delete your own orders.

### Finding a Receipt

1. Open **Find Receipt**.
2. Enter the Reference Number and click **Find Receipt**.

### Testing an Unavailable Drink

Set an ingredient to 0 directly in the database, then reopen New Order:

```sql
UPDATE ingredients SET quantity = 0 WHERE name = 'Milk';
```

---

## System Testing

Manual system testing was performed with 51 test cases. The steps of every case are in `KaPe_Test_Cases.docx`.

| Area                   | Test cases | What was tested                                                  | Status |
| ---------------------- | ---------- | ---------------------------------------------------------------- | ------ |
| Account management     | 12         | Register, password rules, login, guest, show password, reset, logout | Passed |
| Menu management        | 5          | Menu, product details, selecting a drink, temperatures, unavailable drinks | Passed |
| Order management       | 13         | Cart, checkout, VAT, delivery and pickup, customer validation    | Passed |
| Ingredient availability | 5         | Unavailable and restocked drinks, ingredient use, shared ingredients, cancel | Passed |
| Receipt management     | 6          | Receipt after checkout, save as image, find a receipt, reset     | Passed |
| My Orders              | 10         | List, filter, open, update, cancel, delete, privacy, save image  | Passed |

These results reflect manual developer testing.

**Test environment:** Python 3.13.14, PyQt 6.12.1, Windows 11, tested on December 13, 2026.

---

## Project Limitations

- Cash and GCash are recorded as selections only, with no payment gateway and no "PAID" mark.
- Online Pickup and Online Delivery have no delivery tracking or external service.
- Forgot Password checks the username and contact number, not an e-mailed code.
- There is no password change screen for a logged-in user, no account lockout, and no login attempt limit.
- The logged-in user is kept in memory only.
- An order placed as a guest has no owner, so nobody can edit, cancel, or delete it.
- Anyone with a Reference Number can view that receipt without the contact number and address.
- There is no staff or administrator role. Ingredients are changed directly in the database.
- The size of a drink does not change the amount of ingredients used.
- Money values are stored as `REAL`.
- The product images, descriptions, and ingredient amounts are sample data written for this project.

---

## Future Enhancements

- Payment gateway integration
- Delivery status tracking
- Password reset code sent by e-mail or SMS
- Customer notifications
- Real product photos
- An ingredient screen for staff and a staff role

---

## Developer

**Lorence G. Suizo**

CS 26 – Software Development Fundamentals

[![GitHub](https://img.shields.io/badge/GitHub-Lorence--Suizo-191B20?style=for-the-badge&logo=github&logoColor=F5C518)](https://github.com/Lorence-Suizo)

---

## References

- [Python Documentation](https://docs.python.org/3/)
- [sqlite3 — DB-API 2.0 interface for SQLite databases](https://docs.python.org/3/library/sqlite3.html)
- [hashlib](https://docs.python.org/3/library/hashlib.html)
- [secrets](https://docs.python.org/3/library/secrets.html)
- [hmac](https://docs.python.org/3/library/hmac.html)
- [PyQt6 Documentation](https://www.riverbankcomputing.com/static/Docs/PyQt6/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [SQLite Autoincrement](https://www.sqlite.org/autoinc.html)

---

<div align="center">

<img src="assets/kape_icon.png" width="65" alt="KaPe Logo">

**KaPe**

Fresh coffee, ordered your way.

Developed as an academic project · 2026

</div>
