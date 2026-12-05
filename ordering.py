DRINK_SIZES = ("Small", "Medium", "Large")
TEMPERATURES = ("Hot", "Iced")
PAYMENT_METHODS = ("Cash", "GCash")
ORDER_TYPES = ("In-Store", "Online Pickup", "Online Delivery")

# Flat fee added to Online Delivery orders.
DELIVERY_FEE = 50.0

# Extra charge added to the base price for each size.
SIZE_EXTRA = {"Small": 0.0, "Medium": 10.0, "Large": 20.0}


class Product:
    """A menu item read from the products table."""

    def __init__(self, code, name, price, stock, available=True):
        self.code = code
        self.name = name
        self.price = price
        self.stock = stock
        self.available = available

    def price_for(self, size):
        """Base price plus the extra charge for the chosen size."""
        return self.price + SIZE_EXTRA[size]

    def is_orderable(self):
        return self.available and self.stock > 0


class CartItem:
    """One line of a cart: a drink with its size, temperature and quantity."""

    def __init__(self, code, name, unit_price, quantity, size, temperature):
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")
        self.code = code
        self.name = name
        self.unit_price = unit_price
        self.quantity = quantity
        self.size = size
        self.temperature = temperature

    @property
    def subtotal(self):
        return self.unit_price * self.quantity

    def options(self):
        """Short text such as 'Large / Iced'."""
        return f"{self.size} / {self.temperature}"


class Cart:
    """The customer's cart. It keeps the items and the rules for changing them,
    so the window does not have to calculate anything itself."""

    def __init__(self):
        self.items = []

    def is_empty(self):
        return not self.items

    @property
    def subtotal(self):
        return sum(item.subtotal for item in self.items)

    def quantity_of(self, code):
        """Total quantity of a product already in the cart (across sizes and temperatures)."""
        return sum(item.quantity for item in self.items if item.code == code)

    def add(self, product, size, temperature, quantity):
        """Add a customized product. Raises ValueError for invalid choices, quantities or stock."""
        if product is None:
            raise ValueError("No product selected")
        if not product.available:
            raise ValueError(f"{product.name} is currently unavailable")
        if size not in DRINK_SIZES:
            raise ValueError("Invalid drink size")
        if temperature not in TEMPERATURES:
            raise ValueError("Invalid temperature")
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")
        if self.quantity_of(product.code) + quantity > product.stock:
            raise ValueError(f"Insufficient stock for {product.name} (available: {product.stock})")

        # Merge with an identical line already in the cart.
        for item in self.items:
            if (item.code, item.size, item.temperature) == (product.code, size, temperature):
                item.quantity += quantity
                return
        self.items.append(CartItem(product.code, product.name, product.price_for(size),
                                   quantity, size, temperature))

    def remove(self, index):
        """Remove the cart line at the given position."""
        if not 0 <= index < len(self.items):
            raise ValueError("Select an item to remove")
        del self.items[index]

    def clear(self):
        self.items.clear()


class Customer:
    """The name, contact number and (for delivery) address of the person ordering."""

    def __init__(self, name="", contact="", address=""):
        self.name = name.strip()
        self.contact = contact.strip()
        self.address = address.strip()

    def contact_digits(self):
        """The contact number without spaces, dashes and a leading plus sign."""
        return self.contact.replace(" ", "").replace("-", "").lstrip("+")

    def has_valid_contact(self):
        digits = self.contact_digits()
        return digits.isdigit() and 10 <= len(digits) <= 12


class Order:
    """Base class of all orders. It holds what every order has (items, payment, customer,
    status) and the rules that are the same for every type. The rules that differ
    (delivery fee, customer checks) are overridden or configured in the subclasses."""

    order_type = ""
    delivery_charge = 0.0

    def __init__(self, items, payment_method, customer=None):
        if payment_method not in PAYMENT_METHODS:
            raise ValueError("Select a valid payment method")
        self.items = tuple(items)
        self.payment_method = payment_method
        self.customer = customer or Customer()
        self.order_id = None          # internal database identifier, set when the order is saved
        self.reference_number = None  # customer-facing lookup code, set when the order is saved
        self.timestamp = None         # set when the order is saved
        self.status = "Pending"
        self.validate_customer()

    def delivery_fee(self):
        return self.delivery_charge

    def validate_customer(self):
        """Every order needs a name and a valid contact number."""
        if not self.customer.name:
            raise ValueError("Customer name is required")
        if not self.customer.has_valid_contact():
            raise ValueError("Enter a valid contact number (10 to 12 digits)")

    def payment_status(self):
        """Cash and GCash are only recorded; no payment gateway checks them."""
        return "Recorded - Not Gateway Verified"

    @property
    def subtotal(self):
        return sum(item.subtotal for item in self.items)

    @property
    def total(self):
        return self.subtotal + self.delivery_fee()

    def change_customer(self, customer):
        """Replace the customer details of a Pending order (the old details are kept if the
        new ones are invalid)."""
        if self.status != "Pending":
            raise ValueError(f"Only Pending orders can be edited (this order is {self.status})")
        old = self.customer
        self.customer = customer
        try:
            self.validate_customer()
        except ValueError:
            self.customer = old
            raise

    def cancel(self):
        if self.status != "Pending":
            raise ValueError(f"Only Pending orders can be cancelled (this order is {self.status})")
        self.status = "Cancelled"

    def ensure_deletable(self):
        if self.status != "Cancelled":
            raise ValueError("Only Cancelled orders can be deleted")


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


ORDER_CLASSES = {cls.order_type: cls for cls in (InStoreOrder, PickupOrder, DeliveryOrder)}


def create_order(order_type, items, payment_method, customer=None):
    """Create the right kind of Order for the chosen order type."""
    if order_type not in ORDER_CLASSES:
        raise ValueError("Invalid order type")
    return ORDER_CLASSES[order_type](items, payment_method, customer)
