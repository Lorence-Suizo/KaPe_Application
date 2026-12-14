from PyQt6.QtWidgets import QComboBox, QLineEdit, QMessageBox, QWidget

from database import DatabaseError
from receipts import receipt_html, save_receipt_image
from transactions import ORDER_VIEWS
from ui import ask, fill, label, make_button, make_receipt_box, make_table, put, set_widths


# CUSTOMER ORDERS PAGE
class MyOrdersPage(QWidget):
    """My Orders page: a customer's own orders, with update, cancel and delete."""
    def __init__(self, main):
        super().__init__()
        self.main = main

        # STORE CURRENTLY SELECTED ORDER INFORMATION
        self.reference = None
        self.order_type = None
        self.order = None

        # CREATE ORDER FILTER
        label(self, "Show", 0, 8, 50, 20)
        self.cmb_view = put(QComboBox(), self, 50, 2, 200, 32)
        self.cmb_view.addItems(ORDER_VIEWS)
        self.lbl_hint = label(self, "Log in to see your orders", 270, 8, 330, 22, "hint")

        # CREATE TABLE FOR CUSTOMER ORDERS
        self.tbl_orders = make_table(
            self, ["Reference Number", "Date", "Type", "Total", "Status"], 0, 42, 600, 506)
        set_widths(self.tbl_orders, [215, 125, 105, 60, 0], 4)

        # CREATE RECEIPT DISPLAY
        self.txt_receipt = make_receipt_box(self, 620, 0, 540, 330)

        # CREATE CUSTOMER INFORMATION FIELDS
        label(self, "Customer Name", 620, 340, 260)
        label(self, "Contact Number", 900, 340, 260)
        self.txt_name = put(QLineEdit(), self, 620, 358, 260)
        self.txt_contact = put(QLineEdit(), self, 900, 358, 260)
        label(self, "Delivery Address", 620, 396, 260)
        self.txt_address = put(QLineEdit(), self, 620, 414, 540)

        # CREATE ORDER ACTION BUTTONS
        self.btn_update = put(make_button("Update Order"), self, 620, 458, 170, 36)
        self.btn_cancel = put(make_button("Cancel Order", "danger"), self, 830, 458, 150, 36)
        self.btn_delete = put(make_button("Delete Order", "danger"), self, 1010, 458, 150, 36)
        self.btn_image = put(make_button("Save Receipt as Image"), self, 620, 506, 540, 36)

        # CONNECT USER ACTIONS TO THEIR FUNCTIONS
        self.cmb_view.currentTextChanged.connect(self.load_orders)
        self.tbl_orders.cellClicked.connect(self.open_order)
        self.btn_image.clicked.connect(self.save_image)
        self.btn_update.clicked.connect(self.update_customer)
        self.btn_cancel.clicked.connect(self.cancel_order)
        self.btn_delete.clicked.connect(self.delete_order)

        # LOAD INITIAL ORDERS PAGE DATA
        self.refresh()

    # REFRESH ORDERS PAGE BASED ON LOGIN STATUS
    def refresh(self):
        self.clear_view()
        self.lbl_hint.setVisible(self.main.user is None)

        # CLEAR ORDER TABLE WHEN USER IS A GUEST
        if self.main.user is None:
            fill(self.tbl_orders, [])
        else:
            self.load_orders()

    # LOAD ORDERS BASED ON SELECTED FILTER
    def load_orders(self, *_):
        try:
            # GET ORDERS BELONGING TO LOGGED-IN USER
            rows = self.main.order_service.orders_of(self.main.user, self.cmb_view.currentText())
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))
            return

        # DISPLAY ORDER DETAILS IN THE TABLE
        fill(self.tbl_orders, [(ref, ts, kind, f"{total:.2f}", status)
                               for ref, ts, kind, total, status in rows])

    # ENABLE OR DISABLE BUTTONS BASED ON ORDER STATUS
    def set_buttons(self, status):
        pending = status == "Pending"
        self.txt_name.setEnabled(pending)
        self.txt_contact.setEnabled(pending)
        self.txt_address.setEnabled(pending and self.order_type == "Online Delivery")
        self.btn_update.setEnabled(pending)
        self.btn_cancel.setEnabled(pending)
        self.btn_delete.setEnabled(status == "Cancelled")
        self.btn_image.setEnabled(status is not None)

    # DISPLAY SELECTED ORDER AND CUSTOMER INFORMATION
    def show_order(self, order):
        self.order = order
        self.reference = order.reference_number
        self.order_type = order.order_type

        # DISPLAY RECEIPT AND FILL CUSTOMER DETAILS
        self.txt_receipt.setHtml(receipt_html(order, True))
        self.txt_name.setText(order.customer.name)
        self.txt_contact.setText(order.customer.contact)
        self.txt_address.setText(order.customer.address)

        # UPDATE AVAILABLE ACTIONS BASED ON ORDER STATUS
        self.set_buttons(order.status)

    # CLEAR CURRENTLY DISPLAYED ORDER INFORMATION
    def clear_view(self):
        self.order = None
        self.reference = None
        self.order_type = None
        self.txt_receipt.setPlainText("")

        # CLEAR CUSTOMER INPUT FIELDS
        for field in (self.txt_name, self.txt_contact, self.txt_address):
            field.setText("")

        # DISABLE ORDER ACTION BUTTONS
        self.set_buttons(None)

    # CHECK IF AN ORDER HAS BEEN SELECTED
    def require_reference(self):
        if self.reference is None:
            raise ValueError("Select an order first")
        return self.reference

    # OPEN ORDER WHEN ITS TABLE ROW IS CLICKED
    def open_order(self, row, _column):
        try:
            # GET REFERENCE NUMBER FROM SELECTED TABLE ROW
            reference = self.tbl_orders.item(row, 0).text()

            # FIND AND DISPLAY THE SELECTED ORDER
            self.show_order(self.main.order_service.find_receipt(reference))
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))

    # SAVE SELECTED ORDER RECEIPT AS AN IMAGE
    def save_image(self):
        try:
            # CHECK IF AN ORDER HAS BEEN SELECTED
            if self.order is None:
                raise ValueError("Select an order first")

            # SAVE RECEIPT USING SELECTED ORDER DATA
            save_receipt_image(self, self.order, True)
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))

    # UPDATE CUSTOMER INFORMATION FOR SELECTED ORDER
    def update_customer(self):
        try:
            # SAVE UPDATED CUSTOMER DETAILS
            order = self.main.order_service.change_customer(
                self.main.user, self.require_reference(), self.txt_name.text(),
                self.txt_contact.text(), self.txt_address.text())

            # REFRESH SELECTED ORDER AND ORDER TABLE
            self.show_order(order)
            self.load_orders()

            # DISPLAY SUCCESS MESSAGE
            self.main.say("Order details updated")
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))

    # CANCEL SELECTED ORDER
    def cancel_order(self):
        try:
            # GET REFERENCE NUMBER OF SELECTED ORDER
            reference = self.require_reference()

            # ASK USER TO CONFIRM CANCELLATION
            if not ask(self, "Cancel Order", "Cancel this order?"):
                return

            # CANCEL ORDER AND REFRESH ORDER INFORMATION
            self.show_order(self.main.order_service.cancel_order(self.main.user, reference))
            self.load_orders()

            # REFRESH MENU AVAILABILITY
            self.main.pages["order"].load_products()

            # DISPLAY SUCCESS MESSAGE
            self.main.say("Order cancelled")
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))

    # DELETE SELECTED CANCELLED ORDER
    def delete_order(self):
        try:
            # GET REFERENCE NUMBER OF SELECTED ORDER
            reference = self.require_reference()

            # ASK USER TO CONFIRM PERMANENT DELETION
            if not ask(self, "Delete Order", "Delete this order? This cannot be undone."):
                return

            # DELETE ORDER FROM DATABASE
            self.main.order_service.delete_order(self.main.user, reference)

            # CLEAR SELECTED ORDER AND RELOAD ORDER TABLE
            self.clear_view()
            self.load_orders()

            # DISPLAY SUCCESS MESSAGE
            self.main.say("Order deleted")
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))