"""
KaPe Coffee Shop System (console version).
"""

from ordering import (DRINK_SIZES, ORDER_TYPES, PAYMENT_METHODS, SIZE_EXTRA, TEMPERATURES,
                      add_to_cart, calculate_delivery_fee, calculate_grand_total,
                      calculate_total, describe_item, display_products, find_product,
                      remove_from_cart, validate_customer)
from storage import (ORDERS_FILE, PRODUCTS_FILE, TRANSACTIONS_FILE, StorageError,
                     initialize_files, load_data)
from transactions import build_receipt, process_transaction

LINE = "=" * 60
LOW_STOCK_THRESHOLD = 5


# ---------------------------------------------------------------- input helpers
def ask(prompt):
    """Read one line of input without surrounding spaces."""
    return input(prompt).strip()


def ask_int(prompt, error="Enter a whole number."):
    """Keep asking until the user enters a whole number."""
    while True:
        try:
            return int(ask(prompt))
        except ValueError:
            print(f"Invalid entry: {error}")


def choose(title, options, labels=None):
    """Show a numbered list and return the option the user picks."""
    labels = labels or options
    print(title)
    for number, label in enumerate(labels, 1):
        print(f"  [{number}] {label}")
    while True:
        number = ask_int("Select: ")
        if 1 <= number <= len(options):
            return options[number - 1]
        print(f"Invalid entry: choose a number from 1 to {len(options)}.")


def confirm(prompt):
    return ask(f"{prompt} (y/n): ").lower() == "y"


def run_menu(title, actions, back_label="Back"):
    """Show a menu until the user picks 0. actions is a list of (label, function).
    Errors raised by an action are printed and the menu is shown again."""
    while True:
        print(f"\n{LINE}\n{title}\n{LINE}")
        for number, (label, _) in enumerate(actions, 1):
            print(f"[{number}] {label}")
        print(f"[0] {back_label}")
        choice = ask("Select: ")
        if choice == "0":
            return
        if choice.isdigit() and 1 <= int(choice) <= len(actions):
            try:
                actions[int(choice) - 1][1]()
            except ValueError as error:
                print(f"\nError: {error}")
        else:
            print("Invalid choice. Pick a number from the menu.")


# ------------------------------------------------------------------- ordering
def prompt_customer(order_type):
    """Ask for customer details until they pass validation."""
    print("\nCustomer details")
    while True:
        customer = {
            "name": ask("  Name: "),
            "contact": ask("  Contact number: "),
            "address": ask("  Delivery address: ") if order_type == "Online Delivery" else "",
        }
        try:
            validate_customer(order_type, customer)
            return customer
        except ValueError as error:
            print(f"Invalid entry: {error}")


def ordering_menu():
    cart = []

    def view_menu():
        print()
        display_products(load_data(PRODUCTS_FILE))

    def view_cart():
        if not cart:
            print("\nYour cart is empty.")
            return
        print(f"\n{'#':<4}{'Item':<22}{'Options':<16}{'Qty':>4}{'Subtotal':>11}")
        for number, item in enumerate(cart, 1):
            print(f"{number:<4}{item['name']:<22}{describe_item(item):<16}{item['quantity']:>4}"
                  f"{item['price'] * item['quantity']:>11.2f}")
        print(f"{'Subtotal:':>47}{calculate_total(cart):>11.2f}")

    def add_item():
        products = load_data(PRODUCTS_FILE)
        view_menu()
        product = find_product(products, ask("\nProduct code: ").upper())
        if product is None:
            raise ValueError("Product code not found")
        size_labels = []
        for size in DRINK_SIZES:
            if SIZE_EXTRA[size]:
                size_labels.append(f"{size} (+{SIZE_EXTRA[size]:.0f})")
            else:
                size_labels.append(size)
        size = choose("Size:", DRINK_SIZES, size_labels)
        temperature = choose("Temperature:", TEMPERATURES)
        try:
            quantity = int(ask("Quantity: "))
        except ValueError:
            raise ValueError("Quantity must be a whole number") from None
        add_to_cart(cart, product, {"size": size, "temperature": temperature}, quantity)
        print(f"Added {quantity} x {product['name']} to the cart.")

    def remove_item():
        view_cart()
        if cart:
            number = ask_int("Item number to remove: ")
            remove_from_cart(cart, number - 1)
            print("Item removed.")

    def checkout():
        if not cart:
            raise ValueError("Cart is empty")
        products = load_data(PRODUCTS_FILE)
        view_cart()
        order_type = choose("\nOrder type:", ORDER_TYPES)
        customer = {}
        if order_type != "In-Store":
            customer = prompt_customer(order_type)
        payment = choose("\nPayment method:", PAYMENT_METHODS)

        print(f"\nSubtotal:     PHP {calculate_total(cart):.2f}")
        print(f"Delivery fee: PHP {calculate_delivery_fee(order_type):.2f}")
        print(f"TOTAL:        PHP {calculate_grand_total(cart, order_type):.2f}")
        if not confirm("Place this order?"):
            print("Order not placed. Your cart is kept.")
            return

        process_transaction(cart, payment, products, order_type, customer)
        cart.clear()
        print(f"\n{LINE}\n{build_receipt(load_data(TRANSACTIONS_FILE)[-1])}\n{LINE}")

    run_menu("Customer Ordering", [
        ("View menu", view_menu),
        ("Add item to cart", add_item),
        ("Remove item from cart", remove_item),
        ("View cart", view_cart),
        ("Checkout", checkout),
    ], back_label="Back to main menu")
    if cart:
        print("Your unfinished cart was cleared.")


# ------------------------------------------------------------------ dashboard
def show_dashboard():
    products = load_data(PRODUCTS_FILE)
    orders = load_data(ORDERS_FILE)
    transactions = load_data(TRANSACTIONS_FILE)

    # Cancelled orders are excluded from sales figures.
    cancelled = {o["order_id"] for o in orders if o.get("status") == "Cancelled"}
    valid = [t for t in transactions if t["order_id"] not in cancelled]

    sold = {}
    channels = {order_type: [0, 0.0] for order_type in ORDER_TYPES}
    for transaction in valid:
        for item in transaction["items"]:
            sold[item["name"]] = sold.get(item["name"], 0) + item["quantity"]
        order_type = transaction.get("order_type", "In-Store")
        if order_type in channels:
            channels[order_type][0] += 1
            channels[order_type][1] += transaction["total"]

    total_sales = sum(t["total"] for t in valid)
    completed_orders = sum(1 for o in orders if o.get("status") == "Completed")
    online_orders = sum(1 for o in orders
                        if o.get("order_type", "In-Store") != "In-Store"
                        and o.get("status") != "Cancelled")
    recent = list(reversed(transactions))[:10]
    best_sellers = sorted(sold.items(), key=lambda pair: pair[1], reverse=True)[:5]
    low_stock = [p for p in products if p["stock"] <= LOW_STOCK_THRESHOLD]

    print(f"\n{LINE}\nDashboard\n{LINE}")
    print(f"Total sales:      PHP {total_sales:.2f}")
    print(f"Completed orders: {completed_orders}")
    print(f"Online orders:    {online_orders}")
    print(f"Total products:   {len(products)}")

    print("\nSales by order type")
    for name, (count, total) in channels.items():
        print(f"  {name:<17}{count:>4} order(s)   PHP {total:>9.2f}")

    print("\nRecent transactions")
    if not recent:
        print("  None yet.")
    for t in recent:
        print(f"  {t['order_id']}  {t['timestamp']}  {t.get('order_type', 'In-Store'):<16}"
              f"PHP {t['total']:>8.2f}  {t['payment_method']}")

    print("\nBest-selling products")
    if not best_sellers:
        print("  None yet.")
    for name, count in best_sellers:
        print(f"  {name:<22}{count} sold")

    print(f"\nLow-stock products (stock of {LOW_STOCK_THRESHOLD} or less)")
    if not low_stock:
        print("  None.")
    for p in low_stock:
        print(f"  {p['name']:<22}{p['stock']} left")


# ----------------------------------------------------------------------- main
def main():
    try:
        initialize_files()
    except StorageError as error:
        print(f"Error: {error}")
        return
    try:
        run_menu("KaPe Coffee Shop", [
            ("Customer Ordering", ordering_menu),
            ("Dashboard", show_dashboard),
        ], back_label="Exit")
    except (EOFError, KeyboardInterrupt):
        print()
    print("Thank you for using KaPe. Goodbye!")


if __name__ == "__main__":
    main()