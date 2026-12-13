import html
from datetime import datetime

from accounts import (check_confirmation, check_password_strength, clean_registration,
                      hash_password, verify_password)
from database import NOT_ENOUGH, OrderRepository, ProductRepository, UserRepository
from ordering import VAT_RATE, Customer, create_order


ORDER_VIEWS = ("Most recent", "Oldest", "Cancelled")


class OrderService:
    def __init__(self, products=None, orders=None):
        self.products = products or ProductRepository()
        self.orders = orders or OrderRepository()

    def start(self):
        return self.products.initialize()

    def build_order(self, cart, order_type, payment_method, customer=None, user=None):
        if cart.is_empty():
            raise ValueError("Cart is empty")
        user_id = user.user_id if user else None
        return create_order(order_type, cart.items, payment_method, customer, user_id)

    def validate_stock(self, order):
        requested = {}
        for item in order.items:
            requested[item.code] = requested.get(item.code, 0) + item.quantity
        for code in requested:
            product = self.products.find(code)
            name = next(item.name for item in order.items if item.code == code)
            if product is None:
                raise ValueError(f"Unknown product: {name}")
            if not product.is_orderable():
                raise ValueError(f"{name} is currently unavailable")
        if not self.products.can_make(requested):
            raise ValueError(NOT_ENOUGH)

    def place_order(self, order):
        self.validate_stock(order)
        return self.orders.add(order)

    def find_receipt(self, reference_number):
        reference_number = reference_number.strip().upper()
        order = self.orders.find_by_reference_number(reference_number) if reference_number else None
        if order is None:
            raise ValueError("Receipt not found. Check the Reference Number.")
        return order

    def orders_of(self, user, view="Most recent"):
        if user is None:
            raise ValueError("Log in to see your orders")
        if view not in ORDER_VIEWS:
            raise ValueError("Choose Most recent, Oldest, or Cancelled")
        rows = self.orders.list_for_user(user.user_id)
        if view == "Oldest":
            return list(reversed(rows))
        if view == "Cancelled":
            return [row for row in rows if row[4] == "Cancelled"]
        return rows

    def check_owner(self, user, order):
        if user is None:
            raise ValueError("Log in to change an order")
        if order.user_id != user.user_id:
            raise ValueError("You can only change your own orders")

    def change_customer(self, user, reference_number, name, contact, address):
        order = self.find_receipt(reference_number)
        self.check_owner(user, order)
        order.change_customer(Customer(name, contact, address))
        self.orders.update_customer(order, user.user_id)
        return order

    def cancel_order(self, user, reference_number):
        order = self.find_receipt(reference_number)
        self.check_owner(user, order)
        order.cancel()
        self.orders.cancel(order, user.user_id)
        return order

    def delete_order(self, user, reference_number):
        order = self.find_receipt(reference_number)
        self.check_owner(user, order)
        order.ensure_deletable()
        self.orders.delete(order.order_id, user.user_id)

    def dashboard(self):
        return self.orders.dashboard()


class AccountService:
    def __init__(self, users=None):
        self.users = users or UserRepository()

    def register(self, username, password, confirm, full_name, contact, address=""):
        username, password, full_name, contact, address = clean_registration(
            username, password, confirm, full_name, contact, address)
        salt, password_hash = hash_password(password)
        return self.users.add(username, salt, password_hash, full_name, contact, address)

    def login(self, username, password):
        found = self.users.find_credentials(username.strip())
        if found is None:
            hash_password(password)
            raise ValueError("Invalid username or password")
        user, salt, stored_hash = found
        if not verify_password(password, salt, stored_hash):
            raise ValueError("Invalid username or password")
        return user

    def reset_password(self, username, contact, password, confirm):
        found = self.users.find_credentials(username.strip())
        typed = Customer("", contact).contact_digits()
        if found is None or typed != found[0].customer().contact_digits():
            hash_password(password)
            raise ValueError("Username and contact number do not match an account")
        user = found[0]
        check_password_strength(password, user.username)
        check_confirmation(password, confirm)
        salt, password_hash = hash_password(password)
        self.users.update_password(user.user_id, salt, password_hash)
        return user


INK = "#3A2A20"
SOFT = "#7A6A5C"
BROWN = "#6F4E37"
GOLD = "#8A4F0F"
RED = "#B3402E"


def vat_label():
    return f"VAT({VAT_RATE * 100:.0f}%)"


def nice_date(timestamp):
    try:
        moment = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError):
        return timestamp or ""
    return moment.strftime("%d %B %Y, %I:%M %p").lstrip("0")


def build_breakdown_html(order):
    esc = html.escape
    rows = ""
    for item in order.items:
        rows += (f'<tr><td>{item.quantity} &times; {esc(item.name)}<br>'
                 f'<i style="font-size:11px; color:{SOFT};">Size: {item.size}, '
                 f'Temp: {item.temperature} &nbsp;({item.unit_price:.2f} each)</i></td>'
                 f'<td align="right" valign="top">{item.subtotal():.2f}</td></tr>')
    rows += '<tr><td colspan="2"><hr></td></tr>'
    for name, amount in (("Total Price", order.subtotal()), (vat_label(), order.vat()),
                         ("Delivery Charges", order.delivery_fee())):
        rows += (f'<tr><td align="right" style="color:{SOFT};">{name}</td>'
                 f'<td align="right">{amount:.2f}</td></tr>')
    rows += (f'<tr><td align="right" style="font-size:17px; font-weight:bold; color:{GOLD};">'
             f'Grand Total</td><td align="right" style="font-size:17px; font-weight:bold; '
             f'color:{GOLD};">PHP {order.total():.2f}</td></tr>')
    return (f'<table width="380" cellspacing="0" cellpadding="3" style="font-size:14px;">'
            f'{rows}</table>')


def build_receipt_html(order, private=False, logo=""):
    esc = html.escape
    mark = (f'<img src="{esc(logo)}" width="72">' if logo else
            f'<span style="font-size:30px; font-weight:bold; color:{BROWN};">KaPe</span>')
    cancelled = order.status == "Cancelled"
    title = "This order was cancelled" if cancelled else "Thank you for placing the order"

    
    lines = ""
    for item in order.items:
        lines += (
            '<tr>'
            f'<td width="55%" style="font-size:15px; color:{INK};">'
            f'{item.quantity} &times; {esc(item.name)}</td>'
            '<td width="20%" style="border-bottom:1px dashed #B8AEA3;">'
            '&nbsp;</td>'
            f'<td width="25%" align="right" '
            f'style="font-size:15px; color:{INK};">'
            f'{item.subtotal():.2f}</td>'
            '</tr>'
            '<tr><td colspan="3" style="font-size:11px; '
            f'font-style:italic; color:{SOFT};">'
            f'(Size: {esc(item.size)}, Temp: {esc(item.temperature)}) '
            f'&nbsp;{item.unit_price:.2f} each'
            '</td></tr>'
            '<tr><td colspan="3" height="8"></td></tr>'
        )


    totals = ""
    for name, amount in (("Total Price", order.subtotal()), (vat_label(), order.vat()),
                         ("Delivery Charges", order.delivery_fee())):
        totals += (f'<tr><td align="right" style="font-size:12px; color:{SOFT};">{name}:</td>'
                   f'<td align="right" style="font-size:12px; color:{INK};">'
                   f'&nbsp;&nbsp;{amount:.2f}</td></tr>')

    status_color = RED if cancelled else BROWN
    payment = (f'<span style="font-size:12px; color:{INK};">Payment: '
               f'{esc(order.payment_method)}</span><br>'
               f'<i style="font-size:11px; color:{SOFT};">{esc(order.payment_status())}</i><br>'
               f'<b style="font-size:12px; color:{status_color};">{esc(order.status)}</b>')

    customer = order.customer
    if order.order_type == "Online Delivery":
        place_title = "Delivery Address:"
        place = esc(customer.address) if private else "Hidden for privacy"
    else:
        place_title = "Order Type:"
        place = esc(order.order_type)
    contact = (f'{esc(customer.name)}<br>{esc(customer.contact)}' if private
               else f'{esc(customer.name)}<br>Contact hidden for privacy')

    return (
        '<table width="100%" cellspacing="0" cellpadding="0"><tr><td align="center">'
        '<table width="440" cellspacing="0" cellpadding="0" bgcolor="#FAF8F5">'
        f'<tr><td bgcolor="{BROWN}" height="8"></td></tr>'
        f'<tr><td align="right" style="font-size:11px; color:{SOFT};">'
        f'{esc(nice_date(order.timestamp))}&nbsp;&nbsp;</td></tr>'
        f'<tr><td align="center">{mark}</td></tr>'
        f'<tr><td align="center" style="font-size:22px; color:{INK};">{title}</td></tr>'
        f'<tr><td align="center" style="font-size:12px; color:{SOFT};">'
        f'Reference: {esc(order.reference_number or "")}</td></tr>'
        '<tr><td height="12"></td></tr>'
        '<tr><td bgcolor="#EFE8DE">'
        '<table width="100%" cellspacing="0" cellpadding="14"><tr><td>'
        f'<table width="100%" cellspacing="0" cellpadding="2">{lines}</table>'
        '<table width="100%" cellspacing="0" cellpadding="2"><tr>'
        f'<td valign="top">{payment}</td>'
        f'<td align="right" valign="top"><table cellspacing="0" cellpadding="1">{totals}'
        '</table></td></tr></table>'
        '<table width="100%" cellspacing="0" cellpadding="4"><tr><td align="right" '
        f'style="font-size:21px; color:{GOLD};">Grand Total: PHP {order.total():.2f}'
        '</td></tr></table>'
        '</td></tr></table></td></tr>'
        '<tr><td height="10"></td></tr>'
        '<tr><td><table width="100%" cellspacing="0" cellpadding="10"><tr>'
        f'<td valign="top" style="font-size:13px; color:{INK};"><b>{place_title}</b><br>'
        f'<span style="font-size:12px; color:{SOFT};">{place}</span></td>'
        f'<td valign="top" style="font-size:13px; color:{INK};"><b>Contact Person</b><br>'
        f'<span style="font-size:12px; color:{SOFT};">{contact}</span></td>'
        '</tr></table></td></tr>'
        f'<tr><td bgcolor="{BROWN}" height="8"></td></tr>'
        '</table></td></tr></table>')