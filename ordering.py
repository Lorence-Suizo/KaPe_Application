from decimal import ROUND_HALF_UP, Decimal

DRINK_SIZES = ("Small", "Medium", "Large")
TEMPERATURES = ("Hot", "Iced")
PAYMENT_METHODS = ("Cash", "GCash")
ORDER_TYPES = ("In-Store", "Online Pickup", "Online Delivery")

DELIVERY_FEE = 100.0
VAT_RATE = 0.14

SIZE_EXTRA = {"Small": 0.0, "Medium": 10.0, "Large": 20.0}


def vat_on(amount):
    vat = Decimal(str(amount)) * Decimal(str(VAT_RATE))
    return float(vat.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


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

    def summary(self):
        if not self.description:
            return ""
        first = self.description.split(". ")[0]
        return first if first.endswith(".") else first + "."

    def lactose_free(self):
        return self.lactose.lower().startswith("lactose-free")

    def price_for(self, size):
        return self.price + SIZE_EXTRA[size]

    def is_orderable(self):
        return self.servings > 0


class CartItem:
    def __init__(self, code, name, unit_price, quantity, size, temperature):
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")
        self.code = code
        self.name = name
        self.unit_price = unit_price
        self.quantity = quantity
        self.size = size
        self.temperature = temperature

    def subtotal(self):
        return self.unit_price * self.quantity

    def options(self):
        return f"{self.size} / {self.temperature}"

    def extra_total(self):
        return SIZE_EXTRA[self.size] * self.quantity


class Cart:
    def __init__(self):
        self.items = []

    def is_empty(self):
        return not self.items

    def subtotal(self):
        return sum(item.subtotal() for item in self.items)

    def extras_total(self):
        return sum(item.extra_total() for item in self.items)

    def quantity_of(self, code):
        return sum(item.quantity for item in self.items if item.code == code)

    def add(self, product, size, temperature, quantity):
        if product is None:
            raise ValueError("No product selected")
        if not product.is_orderable():
            raise ValueError(f"{product.name} is currently unavailable")
        if size not in DRINK_SIZES:
            raise ValueError("Invalid drink size")
        if temperature not in TEMPERATURES:
            raise ValueError("Invalid temperature")
        if temperature not in product.temperatures:
            raise ValueError(f"{product.name} is only available "
                             f"{' or '.join(product.temperatures).lower()}")
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")
        if self.quantity_of(product.code) + quantity > product.servings:
            raise ValueError(f"Sorry, we can't make that many {product.name} right now")

        for item in self.items:
            if (item.code, item.size, item.temperature) == (product.code, size, temperature):
                item.quantity += quantity
                return
        self.items.append(CartItem(product.code, product.name, product.price_for(size),
                                   quantity, size, temperature))

    def remove(self, index):
        if not 0 <= index < len(self.items):
            raise ValueError("Select an item to remove")
        del self.items[index]

    def clear(self):
        self.items.clear()


class Customer:
    def __init__(self, name="", contact="", address=""):
        self.name = name.strip()
        self.contact = contact.strip()
        self.address = address.strip()

    def contact_digits(self):
        return self.contact.replace(" ", "").replace("-", "").lstrip("+")

    def has_valid_contact(self):
        digits = self.contact_digits()
        return digits.isdigit() and 10 <= len(digits) <= 12


class Order:
    order_type = ""
    delivery_charge = 0.0

    def __init__(self, items, payment_method, customer=None, user_id=None):
        if payment_method not in PAYMENT_METHODS:
            raise ValueError("Select a valid payment method")
        self.items = tuple(items)
        self.payment_method = payment_method
        self.customer = customer or Customer()
        self.user_id = user_id
        self.order_id = None
        self.reference_number = None
        self.timestamp = None
        self.status = "Pending"
        self.validate_customer()

    def delivery_fee(self):
        return self.delivery_charge

    def validate_customer(self):
        if not self.customer.name:
            raise ValueError("Customer name is required")
        if not self.customer.has_valid_contact():
            raise ValueError("Enter a valid contact number (10 to 12 digits)")

    def payment_status(self):
        return "Recorded - Not Gateway Verified"

    def subtotal(self):
        return sum(item.subtotal() for item in self.items)

    def vat(self):
        return vat_on(self.subtotal())

    def total(self):
        return round(self.subtotal() + self.vat() + self.delivery_fee(), 2)

    def change_customer(self, customer):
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


def create_order(order_type, items, payment_method, customer=None, user_id=None):
    if order_type not in ORDER_CLASSES:
        raise ValueError("Invalid order type")
    return ORDER_CLASSES[order_type](items, payment_method, customer, user_id)