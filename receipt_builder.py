"""Builds the HTML for receipts and the checkout breakdown (no database or GUI code)."""
import html
from datetime import datetime

from ordering import VAT_RATE


# RECEIPT AND INTERFACE COLORS
INK = "#3A2A20"
SOFT = "#7A6A5C"
BROWN = "#6F4E37"
GOLD = "#8A4F0F"
RED = "#B3402E"


# GENERATE VAT LABEL USING CURRENT VAT RATE
def vat_label():
    return f"VAT({VAT_RATE * 100:.0f}%)"


# CONVERT DATABASE TIMESTAMP INTO READABLE DATE FORMAT
def nice_date(timestamp):
    try:
        # PARSE DATABASE TIMESTAMP
        moment = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError):
        return timestamp or ""

    # FORMAT DATE AND TIME FOR DISPLAY
    return moment.strftime("%d %B %Y, %I:%M %p").lstrip("0")


# BUILD HTML BREAKDOWN FOR ORDER CONFIRMATION
def build_breakdown_html(order):
    # PREPARE HTML ESCAPE FUNCTION
    esc = html.escape
    rows = ""

    # ADD EACH ORDER ITEM TO THE BREAKDOWN
    for item in order.items:
        rows += (f'<tr><td>{item.quantity} &times; {esc(item.name)}<br>'
                 f'<i style="font-size:11px; color:{SOFT};">Size: {item.size}, '
                 f'Temp: {item.temperature} &nbsp;({item.unit_price:.2f} each)</i></td>'
                 f'<td align="right" valign="top">{item.subtotal():.2f}</td></tr>')

    # ADD SEPARATOR BETWEEN ITEMS AND TOTALS
    rows += '<tr><td colspan="2"><hr></td></tr>'

    # ADD SUBTOTAL, VAT AND DELIVERY CHARGES
    for name, amount in (("Total Price", order.subtotal()), (vat_label(), order.vat()),
                         ("Delivery Charges", order.delivery_fee())):
        rows += (f'<tr><td align="right" style="color:{SOFT};">{name}</td>'
                 f'<td align="right">{amount:.2f}</td></tr>')

    # ADD FINAL ORDER TOTAL
    rows += (f'<tr><td align="right" style="font-size:17px; font-weight:bold; color:{GOLD};">'
             f'Grand Total</td><td align="right" style="font-size:17px; font-weight:bold; '
             f'color:{GOLD};">PHP {order.total():.2f}</td></tr>')

    # RETURN COMPLETE HTML BREAKDOWN
    return (f'<table width="380" cellspacing="0" cellpadding="3" style="font-size:14px;">'
            f'{rows}</table>')


# BUILD COMPLETE HTML RECEIPT
def build_receipt_html(order, private=False, logo=""):
    # PREPARE HTML ESCAPE FUNCTION
    esc = html.escape

    # DISPLAY LOGO IMAGE OR TEXT FALLBACK
    mark = (f'<img src="{esc(logo)}" width="72">' if logo else
            f'<span style="font-size:30px; font-weight:bold; color:{BROWN};">KaPe</span>')

    # CHECK ORDER STATUS AND SET RECEIPT TITLE
    cancelled = order.status == "Cancelled"
    title = "This order was cancelled" if cancelled else "Thank you for placing the order"

    # BUILD HTML ROWS FOR ORDER ITEMS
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

    # BUILD HTML ROWS FOR ORDER TOTALS
    totals = ""
    for name, amount in (("Total Price", order.subtotal()), (vat_label(), order.vat()),
                         ("Delivery Charges", order.delivery_fee())):
        totals += (f'<tr><td align="right" style="font-size:12px; color:{SOFT};">{name}:</td>'
                   f'<td align="right" style="font-size:12px; color:{INK};">'
                   f'&nbsp;&nbsp;{amount:.2f}</td></tr>')

    # SET STATUS COLOR BASED ON ORDER STATUS
    status_color = RED if cancelled else BROWN

    # BUILD PAYMENT METHOD AND ORDER STATUS INFORMATION
    payment = (f'<span style="font-size:12px; color:{INK};">Payment: '
               f'{esc(order.payment_method)}</span><br>'
               f'<i style="font-size:11px; color:{SOFT};">{esc(order.payment_status())}</i><br>'
               f'<b style="font-size:12px; color:{status_color};">{esc(order.status)}</b>')

    # GET CUSTOMER INFORMATION FROM ORDER
    customer = order.customer

    # DISPLAY DELIVERY ADDRESS OR ORDER TYPE
    if order.order_type == "Online Delivery":
        place_title = "Delivery Address:"
        place = esc(customer.address) if private else "Hidden for privacy"
    else:
        place_title = "Order Type:"
        place = esc(order.order_type)

    # SHOW CONTACT DETAILS ONLY WHEN PRIVATE INFORMATION IS ALLOWED. THE PUBLIC VERSION
    # KEEPS THE NAME BUT HIDES THE CONTACT NUMBER (AND THE DELIVERY ADDRESS ABOVE) BECAUSE
    # A REFERENCE NUMBER ALONE DOES NOT PROVE THE VIEWER IS THE CUSTOMER
    contact = (f'{esc(customer.name)}<br>{esc(customer.contact)}' if private
               else f'{esc(customer.name)}<br>Contact hidden for privacy')

    # RETURN COMPLETE RECEIPT HTML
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