# KaPe: Coffee Shop Ordering System

A customer-facing desktop application for ordering coffee, built with Python, PyQt6, and SQLite. Customers can order as a guest or with an account, check out with VAT, and get a receipt with a unique Reference Number. Drink availability follows the ingredients in stock.

Developed as the final project for CS 26 – Software Development Fundamentals by Lorence G. Suizo.

Features

Accounts
Register, log in, log out, or continue as a guest
Live password checklist (8 to 64 characters, upper and lower case, digit, special character, no spaces, no username)
Passwords are stored as a salted PBKDF2-SHA256 hash, never as plain text
Reset a forgotten password with the username and the contact number on the account

Ordering
Menu with images, short descriptions, and prices
Drink details with lactose and allergen information
Sizes (Small, Medium +10, Large +20) and Hot or Iced, depending on the drink
Cart with a full price breakdown: base price, size extras, 14% VAT, delivery fee, and total
Order types: In-Store, Online Pickup, and Online Delivery (fixed PHP 100.00 fee)
Payment is recorded as Cash or GCash (not verified by a payment gateway)
Confirmation pop-up with the full breakdown before the order is placed

Ingredients
Each drink has a recipe, and availability is calculated from the ingredients on hand
A drink that cannot be made shows as "Currently unavailable"
Customers never see stock numbers
Orders are saved in one database transaction, and cancelling an order returns its ingredients

Receipts and orders
Every order gets a unique, random Reference Number
Anyone can look up a receipt on the Find Receipt page (contact number and address are hidden)
Receipts can be saved as an image
Logged-in users have a My Orders page to view, update, cancel, and delete their own orders

Requirements
Python 3.10 or newer
PyQt6
bash
pip install PyQt6
Run
bash
python main.py

The SQLite database (kape.db) and the sample products, ingredients, and recipes are created automatically on the first run.

Project structure
text
KaPe/
├── main.py             # Main window, navigation, and style sheet
├── login_page.py       # Login, registration, and password reset
├── order_page.py       # Menu, cart, and checkout
├── orders_page.py      # My Orders page
├── receipt_page.py     # Find Receipt page
├── receipts.py         # Receipt window, confirmation, and save as image
├── ordering.py         # Product, Cart, Customer, and Order classes, VAT
├── accounts.py         # User, password hashing, and registration checks
├── transactions.py     # OrderService, AccountService, and receipt HTML
├── database.py         # Connection, repositories, schema, and sample data
├── ui.py               # Shared PyQt helpers
├── assets/             # Logo and product images
└── screenshots/        # Screenshots used in the documentation

Design notes
The code is split into GUI, ordering and account logic, service, and database layers.
Order types use inheritance (InStoreOrder, PickupOrder, DeliveryOrder), and the delivery order adds its own fee and address rule.
Users can only change their own orders, and only Pending orders can be edited or cancelled. Only Cancelled orders can be deleted.
All customer text is escaped before it is placed in the receipt HTML.

Limitations
There is no staff or administrator role, so ingredients are changed directly in the database.
Payments are only recorded, not processed.
Money values are stored as REAL, which is fine for a prototype but not for a real payment system.
Product images, descriptions, and ingredient amounts are sample data.
