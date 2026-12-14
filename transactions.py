from accounts import (check_confirmation, check_password_strength, clean_registration,
                      hash_password, verify_password)
from database import NOT_ENOUGH, OrderRepository, ProductRepository, UserRepository
from ordering import Customer, create_order


# AVAILABLE ORDER FILTER OPTIONS
ORDER_VIEWS = ("Most recent", "Oldest", "Cancelled")


# ORDER MANAGEMENT AND DATABASE OPERATIONS
class OrderService:
    """Order rules: build, validate stock, place, find, update, cancel and delete orders."""
    def __init__(self, products=None, orders=None):
        # USE PROVIDED REPOSITORIES OR CREATE NEW ONES
        self.products = products or ProductRepository()
        self.orders = orders or OrderRepository()

    # INITIALIZE PRODUCT DATA
    def start(self):
        return self.products.initialize()

    # BUILD ORDER FROM CART AND CUSTOMER INFORMATION
    def build_order(self, cart, order_type, payment_method, customer=None, user=None):
        # PREVENT CHECKOUT WHEN CART IS EMPTY
        if cart.is_empty():
            raise ValueError("Cart is empty")

        # GET USER ID IF CUSTOMER IS LOGGED IN
        user_id = user.user_id if user else None

        # CREATE ORDER USING SELECTED ORDER TYPE
        return create_order(order_type, cart.items, payment_method, customer, user_id)

    # VALIDATE PRODUCT AVAILABILITY BEFORE PLACING ORDER
    def validate_stock(self, order):
        requested = {}

        # CALCULATE TOTAL QUANTITY REQUESTED FOR EACH PRODUCT
        for item in order.items:
            requested[item.code] = requested.get(item.code, 0) + item.quantity

        # CHECK IF EACH PRODUCT EXISTS AND IS ORDERABLE
        for code in requested:
            product = self.products.find(code)
            name = next(item.name for item in order.items if item.code == code)

            if product is None:
                raise ValueError(f"Unknown product: {name}")

            if not product.is_orderable():
                raise ValueError(f"{name} is currently unavailable")

        # CHECK IF AVAILABLE STOCK CAN FULFILL THE ORDER
        if not self.products.can_make(requested):
            raise ValueError(NOT_ENOUGH)

    # VALIDATE AND SAVE NEW ORDER
    def place_order(self, order):
        self.validate_stock(order)
        return self.orders.add(order)

    # FIND ORDER USING ITS REFERENCE NUMBER
    def find_receipt(self, reference_number):
        # REMOVE EXTRA SPACES AND CONVERT REFERENCE TO UPPERCASE
        reference_number = reference_number.strip().upper()

        # SEARCH DATABASE ONLY IF REFERENCE NUMBER IS NOT EMPTY
        order = self.orders.find_by_reference_number(reference_number) if reference_number else None

        # REJECT IF NO MATCHING ORDER WAS FOUND
        if order is None:
            raise ValueError("Receipt not found. Check the Reference Number.")

        return order

    # GET ORDERS BELONGING TO A SPECIFIC USER
    def orders_of(self, user, view="Most recent"):
        # REQUIRE USER LOGIN
        if user is None:
            raise ValueError("Log in to see your orders")

        # VALIDATE SELECTED ORDER FILTER
        if view not in ORDER_VIEWS:
            raise ValueError("Choose Most recent, Oldest, or Cancelled")

        # GET USER ORDERS FROM DATABASE
        rows = self.orders.list_for_user(user.user_id)

        # REVERSE ORDER LIST TO SHOW OLDEST FIRST
        if view == "Oldest":
            return list(reversed(rows))

        # RETURN ONLY CANCELLED ORDERS
        if view == "Cancelled":
            return [row for row in rows if row[4] == "Cancelled"]

        # RETURN ORDERS IN DEFAULT ORDER
        return rows

    # CHECK IF USER OWNS THE SELECTED ORDER
    def check_owner(self, user, order):
        if user is None:
            raise ValueError("Log in to change an order")

        if order.user_id != user.user_id:
            raise ValueError("You can only change your own orders")

    # UPDATE CUSTOMER INFORMATION OF AN EXISTING ORDER
    def change_customer(self, user, reference_number, name, contact, address):
        # FIND ORDER AND VERIFY OWNERSHIP
        order = self.find_receipt(reference_number)
        self.check_owner(user, order)

        # UPDATE CUSTOMER DETAILS IN ORDER OBJECT
        order.change_customer(Customer(name, contact, address))

        # SAVE UPDATED CUSTOMER DETAILS TO DATABASE
        self.orders.update_customer(order, user.user_id)
        return order

    # CANCEL AN EXISTING ORDER
    def cancel_order(self, user, reference_number):
        # FIND ORDER AND VERIFY OWNERSHIP
        order = self.find_receipt(reference_number)
        self.check_owner(user, order)

        # CHANGE ORDER STATUS TO CANCELLED
        order.cancel()

        # UPDATE ORDER STATUS IN DATABASE
        self.orders.cancel(order, user.user_id)
        return order

    # DELETE AN ALREADY CANCELLED ORDER
    def delete_order(self, user, reference_number):
        # FIND ORDER AND VERIFY OWNERSHIP
        order = self.find_receipt(reference_number)
        self.check_owner(user, order)

        # CHECK IF ORDER IS ALLOWED TO BE DELETED
        order.ensure_deletable()

        # DELETE ORDER FROM DATABASE
        self.orders.delete(order.order_id, user.user_id)


# USER ACCOUNT MANAGEMENT
class AccountService:
    """Account rules: register, log in and reset a password."""
    def __init__(self, users=None):
        # USE PROVIDED USER REPOSITORY OR CREATE A NEW ONE
        self.users = users or UserRepository()

    # REGISTER NEW USER ACCOUNT
    def register(self, username, password, confirm, full_name, contact, address=""):
        # VALIDATE AND CLEAN REGISTRATION INFORMATION
        username, password, full_name, contact, address = clean_registration(
            username, password, confirm, full_name, contact, address)

        # GENERATE SALT AND HASH PASSWORD BEFORE STORAGE
        salt, password_hash = hash_password(password)

        # SAVE NEW ACCOUNT TO DATABASE
        return self.users.add(username, salt, password_hash, full_name, contact, address)

    # AUTHENTICATE USER LOGIN
    def login(self, username, password):
        # FIND ACCOUNT CREDENTIALS USING ENTERED USERNAME
        found = self.users.find_credentials(username.strip())

        # REJECT LOGIN IF USERNAME DOES NOT EXIST
        if found is None:
            # HASH ANYWAY SO RESPONSE TIME IS SIMILAR
            hash_password(password)
            raise ValueError("Invalid username or password")

        # GET USER ACCOUNT AND STORED PASSWORD CREDENTIALS
        user, salt, stored_hash = found

        # VERIFY ENTERED PASSWORD AGAINST STORED HASH
        if not verify_password(password, salt, stored_hash):
            raise ValueError("Invalid username or password")

        return user

    # RESET PASSWORD USING USERNAME AND CONTACT NUMBER
    def reset_password(self, username, contact, password, confirm):
        # FIND ACCOUNT USING ENTERED USERNAME
        found = self.users.find_credentials(username.strip())

        # CLEAN ENTERED CONTACT NUMBER FOR COMPARISON
        typed = Customer("", contact).contact_digits()

        # VERIFY ACCOUNT AND CONTACT NUMBER
        if found is None or typed != found[0].customer().contact_digits():
            # HASH ANYWAY SO RESPONSE TIME IS SIMILAR
            hash_password(password)
            raise ValueError("Username and contact number do not match an account")

        # GET MATCHING USER ACCOUNT
        user = found[0]

        # VALIDATE NEW PASSWORD AND CONFIRMATION
        check_password_strength(password, user.username)
        check_confirmation(password, confirm)

        # GENERATE NEW SALT AND PASSWORD HASH
        salt, password_hash = hash_password(password)

        # UPDATE PASSWORD CREDENTIALS IN DATABASE
        self.users.update_password(user.user_id, salt, password_hash)
        return user