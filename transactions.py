from database import OrderRepository, ProductRepository
from ordering import create_order


class OrderService:
    def __init__(self, products=None, orders=None):
        self.products = products or ProductRepository()
        self.orders = orders or OrderRepository()

    def start(self):
        """Create the database tables (and the sample products) if they do not exist yet."""
        self.products.initialize()

    # ------------------------------------------------------------------ Create
    def build_order(self, cart, order_type, payment_method, customer=None):
        """Check the cart and customer details and return an Order that is not saved yet."""
        if cart.is_empty():
            raise ValueError("Cart is empty")
        return create_order(order_type, cart.items, payment_method, customer)

    def validate_stock(self, order):
        """Check availability and stock for every line. The quantities of the same product
        are added up first, so the same drink in different sizes cannot exceed the stock."""
        requested = {}
        for item in order.items:
            requested[item.code] = requested.get(item.code, 0) + item.quantity
        for code, quantity in requested.items():
            product = self.products.find(code)
            name = next(item.name for item in order.items if item.code == code)
            if product is None:
                raise ValueError(f"Unknown product: {name}")
            if not product.available:
                raise ValueError(f"{product.name} is currently unavailable")
            if quantity > product.stock:
                raise ValueError(f"Insufficient stock for {product.name}")

    def place_order(self, order):
        """Save an order that was made by build_order. Returns the new Reference Number."""
        self.validate_stock(order)
        return self.orders.add(order)

    # -------------------------------------------------------------------- Read
    def find_receipt(self, reference_number):
        """The saved order with exactly this Reference Number (letters in any case).
        An empty and an unknown reference give the same message, so nothing is revealed."""
        reference_number = reference_number.strip().upper()
        order = self.orders.find_by_reference_number(reference_number) if reference_number else None
        if order is None:
            raise ValueError("Receipt not found. Check the Reference Number.")
        return order

    # --------------------------------------------------------------- Dashboard
    def dashboard(self):
        return self.orders.dashboard()


def build_receipt(order):
    """Return a printable receipt for an Order. The internal order_id and the contact
    number are not printed."""
    lines = [
        "KaPe Coffee Shop",
        "-" * 36,
        f"Reference: {order.reference_number}",
        f"Date:      {order.timestamp}",
        f"Type:      {order.order_type}",
        f"Name:      {order.customer.name}",
        f"Payment:   {order.payment_method} ({order.payment_status()})",
        f"Status:    {order.status}",
        "-" * 36,
    ]
    for item in order.items:
        lines.append(f"{item.quantity} x {item.name} ({item.options()})")
        lines.append(f"      @ {item.unit_price:.2f} = {item.subtotal:.2f}")
    lines.append("-" * 36)
    if order.delivery_fee():
        lines.append(f"Subtotal:     PHP {order.subtotal:.2f}")
        lines.append(f"Delivery fee: PHP {order.delivery_fee():.2f}")
    lines += [f"TOTAL: PHP {order.total:.2f}", "Thank you!"]
    return "\n".join(lines)
