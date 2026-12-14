from decimal import ROUND_HALF_UP, Decimal


# DEFINE AVAILABLE DRINK SIZES, TEMPERATURES, PAYMENT METHODS, AND ORDER TYPES
DRINK_SIZES = ("Small", "Medium", "Large")
TEMPERATURES = ("Hot", "Iced")
PAYMENT_METHODS = ("Cash", "GCash")
ORDER_TYPES = ("In-Store", "Online Pickup", "Online Delivery")
ORDER_STATUSES = ("Pending", "Cancelled")

# DEFINE DELIVERY FEE AND VAT RATE
DELIVERY_FEE = 100.0
VAT_RATE = 0.14

# DEFINE ADDITIONAL PRICE FOR EACH DRINK SIZE
SIZE_EXTRA = {"Small": 0.0, "Medium": 10.0, "Large": 20.0}


# CALCULATE VAT WITH TWO DECIMAL PLACES
# DECIMAL IS USED INSTEAD OF FLOAT BECAUSE FLOATS CANNOT STORE VALUES LIKE 0.14 EXACTLY,
# AND PYTHON'S round() USES BANKER'S ROUNDING (HALF TO EVEN). ROUND_HALF_UP GIVES THE
# CENTAVO A CUSTOMER WOULD EXPECT ON A RECEIPT (E.g. 0.005 BECOMES 0.01, NOT 0.00).
def vat_on(amount):
    vat = Decimal(str(amount)) * Decimal(str(VAT_RATE))
    return float(vat.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


# PRODUCT INFORMATION AND PRICE MANAGEMENT
class Product:
    """A drink on the menu, with its price, details and servings that can still be made."""

    # INITIALIZE PRODUCT INFORMATION
    def __init__(self, code, name, price, servings, description="", lactose="", allergens="",
                 temperatures="Hot,Iced"):
        self.code = code
        self.name = name
        self.price = price
        self.servings = servings
        self.description = description
        self.lactose = lactose
        self.allergens = allergens

        # CONVERT AVAILABLE TEMPERATURES INTO A TUPLE
        self.temperatures = tuple(t.strip() for t in temperatures.split(",") if t.strip()) \
            or TEMPERATURES

    # GET THE FIRST SENTENCE OF THE PRODUCT DESCRIPTION
    def summary(self):
        if not self.description:
            return ""
        first = self.description.split(". ")[0]
        return first if first.endswith(".") else first + "."

    # CHECK IF THE PRODUCT IS LACTOSE-FREE
    def lactose_free(self):
        return self.lactose.lower().startswith("lactose-free")

    # GET PRODUCT PRICE BASED ON SELECTED SIZE
    def price_for(self, size):
        return self.price + SIZE_EXTRA[size]

    # CHECK IF THE PRODUCT HAS AVAILABLE SERVINGS
    def is_orderable(self):
        return self.servings > 0


# INDIVIDUAL ITEM STORED IN THE CART
class CartItem:
    """One line in the cart: a drink with its size, temperature and quantity."""

    # INITIALIZE CART ITEM INFORMATION
    def __init__(self, code, name, unit_price, quantity, size, temperature):

        # PREVENT ZERO OR NEGATIVE QUANTITIES
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")

        self.code = code
        self.name = name
        self.unit_price = unit_price
        self.quantity = quantity
        self.size = size
        self.temperature = temperature

    # CALCULATE TOTAL PRICE FOR THIS CART ITEM
    def subtotal(self):
        return self.unit_price * self.quantity

    # GET SELECTED SIZE AND TEMPERATURE
    def options(self):
        return f"{self.size} / {self.temperature}"

    # CALCULATE TOTAL SIZE EXTRAS FOR THIS ITEM
    def extra_total(self):
        return SIZE_EXTRA[self.size] * self.quantity


# SHOPPING CART MANAGEMENT
class Cart:
    """The customer's shopping cart. Items change only through add(), remove() and clear()."""

    # INITIALIZE EMPTY CART
    # THE ITEM LIST IS PRIVATE (_items) SO OTHER CODE CANNOT ADD, REMOVE OR REORDER ITEMS
    # DIRECTLY. add(), remove() AND clear() ARE THE ONLY WAYS TO CHANGE THE CART, AND THEY
    # KEEP THE STOCK AND QUANTITY RULES IN ONE PLACE.
    def __init__(self):
        self._items = []

    # READ-ONLY VIEW OF THE CART ITEMS (A TUPLE, SO CALLERS CANNOT MODIFY THE LIST)
    @property
    def items(self):
        return tuple(self._items)

    # CHECK IF THE CART HAS NO ITEMS
    def is_empty(self):
        return not self._items

    # CALCULATE TOTAL PRICE OF ALL CART ITEMS
    def subtotal(self):
        return sum(item.subtotal() for item in self._items)

    # CALCULATE TOTAL SIZE EXTRAS FOR ALL CART ITEMS
    def extras_total(self):
        return sum(item.extra_total() for item in self._items)

    # GET TOTAL QUANTITY OF A SPECIFIC PRODUCT IN THE CART
    def quantity_of(self, code):
        return sum(item.quantity for item in self._items if item.code == code)

    # ADD A PRODUCT TO THE CART
    def add(self, product, size, temperature, quantity):

        # CHECK IF A PRODUCT IS SELECTED
        if product is None:
            raise ValueError("No product selected")

        # CHECK IF THE PRODUCT HAS AVAILABLE SERVINGS
        if not product.is_orderable():
            raise ValueError(f"{product.name} is currently unavailable")

        # VALIDATE SELECTED DRINK SIZE
        if size not in DRINK_SIZES:
            raise ValueError("Invalid drink size")

        # VALIDATE SELECTED TEMPERATURE
        if temperature not in TEMPERATURES:
            raise ValueError("Invalid temperature")

        # CHECK IF THE PRODUCT SUPPORTS THE SELECTED TEMPERATURE
        if temperature not in product.temperatures:
            raise ValueError(f"{product.name} is only available "
                             f"{' or '.join(product.temperatures).lower()}")

        # VALIDATE SELECTED QUANTITY
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")

        # PREVENT ADDING MORE ITEMS THAN THE AVAILABLE SERVINGS
        if self.quantity_of(product.code) + quantity > product.servings:
            raise ValueError(f"Sorry, we can't make that many {product.name} right now")

        # CHECK IF THE SAME PRODUCT WITH THE SAME OPTIONS IS ALREADY IN THE CART
        for item in self._items:
            if (item.code, item.size, item.temperature) == (product.code, size, temperature):
                item.quantity += quantity
                return

        # ADD A NEW CART ITEM IF NO MATCHING ITEM EXISTS
        self._items.append(CartItem(product.code, product.name, product.price_for(size),
                                   quantity, size, temperature))

    # REMOVE A SELECTED ITEM FROM THE CART
    def remove(self, index):

        # CHECK IF THE SELECTED CART INDEX IS VALID
        if not 0 <= index < len(self._items):
            raise ValueError("Select an item to remove")

        del self._items[index]

    # REMOVE ALL ITEMS FROM THE CART
    def clear(self):
        self._items.clear()


# CUSTOMER INFORMATION AND CONTACT VALIDATION
class Customer:
    """Customer name, contact number and address, with contact validation."""

    # INITIALIZE CUSTOMER DETAILS
    def __init__(self, name="", contact="", address=""):
        self.name = name.strip()
        self.contact = contact.strip()
        self.address = address.strip()

    # REMOVE SPACES, HYPHENS, AND LEADING PLUS SIGN FROM CONTACT NUMBER
    def contact_digits(self):
        return self.contact.replace(" ", "").replace("-", "").lstrip("+")

    # CHECK IF CONTACT NUMBER CONTAINS 10 TO 12 DIGITS
    def has_valid_contact(self):
        digits = self.contact_digits()
        return digits.isdigit() and 10 <= len(digits) <= 12


# BASE ORDER INFORMATION AND ORDER MANAGEMENT
class Order:
    """BASE (ABSTRACT) ORDER CLASS.

    Holds everything the three order types share: items, payment, customer, totals,
    and the Pending -> Cancelled life cycle. The subclasses InStoreOrder, PickupOrder
    and DeliveryOrder only override what differs (order_type, delivery_charge and the
    delivery-address check), so code elsewhere can treat any order the same way.
    """
    order_type = ""
    delivery_charge = 0.0

    # INITIALIZE ORDER INFORMATION
    def __init__(self, items, payment_method, customer=None, user_id=None):

        # VALIDATE SELECTED PAYMENT METHOD
        if payment_method not in PAYMENT_METHODS:
            raise ValueError("Select a valid payment method")

        self.items = tuple(items)
        self.payment_method = payment_method
        self.customer = customer or Customer()
        self.user_id = user_id
        self.order_id = None
        self.reference_number = None
        self.timestamp = None
        self._status = "Pending"

        # VALIDATE CUSTOMER INFORMATION
        self.validate_customer()

    # READ-ONLY ORDER STATUS
    # THE STATUS IS PRIVATE (_status) SO IT CAN ONLY CHANGE THROUGH cancel() OR
    # load_status(), NEVER BY A DIRECT ASSIGNMENT FROM OUTSIDE THE CLASS
    @property
    def status(self):
        return self._status

    # RESTORE THE SAVED STATUS WHEN AN ORDER IS REBUILT FROM THE DATABASE
    def load_status(self, status):
        if status not in ORDER_STATUSES:
            raise ValueError(f"Unknown order status: {status}")
        self._status = status

    # GET DELIVERY CHARGE FOR THE ORDER
    def delivery_fee(self):
        return self.delivery_charge

    # VALIDATE REQUIRED CUSTOMER INFORMATION
    def validate_customer(self):
        if not self.customer.name:
            raise ValueError("Customer name is required")
        if not self.customer.has_valid_contact():
            raise ValueError("Enter a valid contact number (10 to 12 digits)")

    # GET PAYMENT STATUS DESCRIPTION
    def payment_status(self):
        return "Recorded - Not Gateway Verified"

    # CALCULATE ORDER SUBTOTAL
    def subtotal(self):
        return sum(item.subtotal() for item in self.items)

    # CALCULATE ORDER VAT
    def vat(self):
        return vat_on(self.subtotal())

    # CALCULATE FINAL ORDER TOTAL
    def total(self):
        return round(self.subtotal() + self.vat() + self.delivery_fee(), 2)

    # UPDATE CUSTOMER INFORMATION FOR A PENDING ORDER
    def change_customer(self, customer):

        # ONLY ALLOW CUSTOMER DETAILS TO CHANGE WHILE ORDER IS PENDING
        if self.status != "Pending":
            raise ValueError(f"Only Pending orders can be edited (this order is {self.status})")

        # SAVE PREVIOUS CUSTOMER INFORMATION
        old = self.customer
        self.customer = customer

        # VALIDATE NEW CUSTOMER INFORMATION AND RESTORE OLD DETAILS IF INVALID
        try:
            self.validate_customer()
        except ValueError:
            self.customer = old
            raise

    # CANCEL A PENDING ORDER
    def cancel(self):

        # ONLY ALLOW PENDING ORDERS TO BE CANCELLED
        if self.status != "Pending":
            raise ValueError(f"Only Pending orders can be cancelled (this order is {self.status})")

        # UPDATE ORDER STATUS TO CANCELLED
        self._status = "Cancelled"

    # CHECK IF ORDER CAN BE DELETED
    def ensure_deletable(self):
        if self.status != "Cancelled":
            raise ValueError("Only Cancelled orders can be deleted")


# IN-STORE ORDER TYPE
class InStoreOrder(Order):
    """Order placed and collected in the shop. No delivery charge."""
    order_type = "In-Store"


# ONLINE PICKUP ORDER TYPE
class PickupOrder(Order):
    """Order placed online and collected in the shop. No delivery charge."""
    order_type = "Online Pickup"


# ONLINE DELIVERY ORDER TYPE
class DeliveryOrder(Order):
    """Order delivered to the customer. Needs an address and adds the delivery fee."""
    order_type = "Online Delivery"
    delivery_charge = DELIVERY_FEE

    # VALIDATE CUSTOMER DETAILS AND DELIVERY ADDRESS
    def validate_customer(self):
        super().validate_customer()
        if not self.customer.address:
            raise ValueError("Delivery address is required for Online Delivery")


# MAP ORDER TYPE NAMES TO THEIR CORRESPONDING ORDER CLASSES
ORDER_CLASSES = {cls.order_type: cls for cls in (InStoreOrder, PickupOrder, DeliveryOrder)}


# CREATE AN ORDER BASED ON THE SELECTED ORDER TYPE
def create_order(order_type, items, payment_method, customer=None, user_id=None):

    # CHECK IF THE SELECTED ORDER TYPE IS VALID
    if order_type not in ORDER_CLASSES:
        raise ValueError("Invalid order type")

    # CREATE AND RETURN THE CORRESPONDING ORDER OBJECT
    return ORDER_CLASSES[order_type](items, payment_method, customer, user_id)