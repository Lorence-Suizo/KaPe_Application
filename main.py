import sys

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QAbstractItemView, QApplication, QComboBox, QLabel, QLineEdit,
                             QMessageBox, QPushButton, QSpinBox, QTableWidget,
                             QTableWidgetItem, QTabWidget, QTextEdit, QWidget)

from database import DatabaseError
from ordering import (DRINK_SIZES, ORDER_CLASSES, ORDER_TYPES, PAYMENT_METHODS, SIZE_EXTRA,
                      TEMPERATURES, Cart, Customer)
from transactions import OrderService, build_receipt

MONO = "QLabel, QTextEdit { font-family: Consolas, monospace; }"


# ------------------------------------------------------------ widget helpers
def label(parent, text, x, y, w=150):
    QLabel(text, parent).setGeometry(x, y, w, 15)


def place(widget, parent, x, y, w, h=22):
    """Put a widget on a page at x, y with width w (like setBounds in Swing)."""
    widget.setParent(parent)
    widget.setGeometry(x, y, w, h)
    return widget


def make_table(parent, headers, x, y, w, h):
    table = place(QTableWidget(0, len(headers)), parent, x, y, w, h)
    table.setHorizontalHeaderLabels(headers)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    table.horizontalHeader().setStretchLastSection(True)
    return table


def fill(table, rows):
    table.setRowCount(0)
    for row in rows:
        r = table.rowCount()
        table.insertRow(r)
        for c, value in enumerate(row):
            table.setItem(r, c, QTableWidgetItem(str(value)))


class KaPeWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.service = OrderService()   # business layer (it owns the repositories)
        self.service.start()            # creates kape.db and the sample products if needed
        self.cart = Cart()

        self.setWindowTitle("KaPe Coffee Shop")
        self.setFixedSize(640, 780)
        tabs = QTabWidget(self)
        tabs.setGeometry(0, 0, 640, 780)
        self.order_page, self.receipt_page = QWidget(), QWidget()
        tabs.addTab(self.order_page, "New Order")
        tabs.addTab(self.receipt_page, "Find Receipt")
        self.build_order_page()
        self.build_receipt_page()

        self.load_products()
        self.order_type_changed()

    # ----------------------------------------------------------- New Order tab
    def build_order_page(self):
        page = self.order_page
        self.tbl_products = make_table(page, ["Code", "Name", "Price", "Stock"], 15, 10, 610, 170)

        label(page, "Product Code", 15, 190)
        label(page, "Size", 175, 190)
        label(page, "Temperature", 335, 190)
        label(page, "Quantity", 495, 190, 100)
        self.txt_code = place(QLineEdit(), page, 15, 205, 150)
        self.cmb_size = place(QComboBox(), page, 175, 205, 150)
        self.cmb_size.addItems([f"{s} (+{SIZE_EXTRA[s]:.0f})" if SIZE_EXTRA[s] else s
                                for s in DRINK_SIZES])
        self.cmb_temp = place(QComboBox(), page, 335, 205, 150)
        self.cmb_temp.addItems(TEMPERATURES)
        self.spn_qty = place(QSpinBox(), page, 495, 205, 110)
        self.spn_qty.setRange(1, 99)

        self.btn_add = place(QPushButton("Add to Cart"), page, 15, 240, 150, 24)
        self.btn_remove = place(QPushButton("Remove"), page, 175, 240, 150, 24)
        self.btn_clear = place(QPushButton("Clear Cart"), page, 335, 240, 150, 24)

        self.tbl_cart = make_table(page, ["Item", "Options", "Qty", "Subtotal"], 15, 275, 610, 140)
        self.lbl_total = place(QLabel(""), page, 15, 420, 610, 20)

        label(page, "Order Type", 15, 450)
        label(page, "Payment", 175, 450)
        self.cmb_type = place(QComboBox(), page, 15, 465, 150)
        self.cmb_type.addItems(ORDER_TYPES)
        self.cmb_pay = place(QComboBox(), page, 175, 465, 150)
        self.cmb_pay.addItems(PAYMENT_METHODS)

        label(page, "Customer Name", 15, 500)
        label(page, "Contact Number", 220, 500)
        self.txt_name = place(QLineEdit(), page, 15, 515, 190)
        self.txt_contact = place(QLineEdit(), page, 220, 515, 190)
        label(page, "Delivery Address", 15, 550)
        self.txt_address = place(QLineEdit(), page, 15, 565, 395)

        self.btn_checkout = place(QPushButton("Checkout"), page, 15, 610, 150, 28)

        self.tbl_products.cellClicked.connect(self.pick_product)
        self.btn_add.clicked.connect(self.add_item)
        self.btn_remove.clicked.connect(self.remove_item)
        self.btn_clear.clicked.connect(self.clear_cart)
        self.btn_checkout.clicked.connect(self.checkout)
        self.cmb_type.currentTextChanged.connect(self.order_type_changed)

    def load_products(self):
        products = [p for p in self.service.products.all() if p.is_orderable()]
        fill(self.tbl_products, [(p.code, p.name, f"{p.price:.2f}", p.stock) for p in products])

    def load_cart(self):
        fill(self.tbl_cart, [(i.name, i.options(), i.quantity, f"{i.subtotal:.2f}")
                             for i in self.cart.items])
        fee = ORDER_CLASSES[self.cmb_type.currentText()].delivery_charge
        self.lbl_total.setText(f"Subtotal {self.cart.subtotal:.2f} + Delivery {fee:.2f} = "
                               f"PHP {self.cart.subtotal + fee:.2f}")

    def order_type_changed(self, *_):
        order_type = self.cmb_type.currentText()
        self.txt_address.setEnabled(order_type == "Online Delivery")
        self.load_cart()

    def pick_product(self, row, _column):
        self.txt_code.setText(self.tbl_products.item(row, 0).text())

    def add_item(self):
        try:
            product = self.service.products.find(self.txt_code.text().strip().upper())
            if product is None:
                raise ValueError("Enter a product code or click a product in the table")
            self.cart.add(product, DRINK_SIZES[self.cmb_size.currentIndex()],
                          self.cmb_temp.currentText(), self.spn_qty.value())
            self.load_cart()
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))

    def remove_item(self):
        try:
            self.cart.remove(self.tbl_cart.currentRow())  # -1 when nothing is selected
            self.load_cart()
        except ValueError:
            QMessageBox.warning(self, "KaPe", "Click an item in the cart first")

    def clear_cart(self):
        self.cart.clear()
        self.txt_code.setText("")
        self.load_cart()

    def checkout(self):
        try:
            order_type = self.cmb_type.currentText()
            customer = Customer(self.txt_name.text(), self.txt_contact.text(),
                                self.txt_address.text() if order_type == "Online Delivery" else "")
            order = self.service.build_order(self.cart, order_type,
                                             self.cmb_pay.currentText(), customer)
            answer = QMessageBox.question(self, "Checkout",
                                          f"Place order?\nTotal: PHP {order.total:.2f}")
            if answer != QMessageBox.StandardButton.Yes:
                return
            self.service.place_order(order)
            self.cart.clear()
            for field in (self.txt_code, self.txt_name, self.txt_contact, self.txt_address):
                field.setText("")
            self.load_cart()
            self.load_products()
            self.show_text("Receipt", build_receipt(order))
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))

    def show_text(self, title, text):
        dialog = QMessageBox(self)
        dialog.setWindowTitle(title)
        dialog.setText(text)
        dialog.setStyleSheet(MONO)
        # lets the customer select and copy the Reference Number
        dialog.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        dialog.exec()

    # -------------------------------------------------------- Find Receipt tab
    def build_receipt_page(self):
        page = self.receipt_page
        label(page, "Reference Number (type it exactly as printed on the receipt)", 15, 15, 500)
        self.txt_find = place(QLineEdit(), page, 15, 32, 380)
        self.btn_find = place(QPushButton("Find Receipt"), page, 405, 30, 130, 26)
        label(page, "Receipt", 15, 70)
        self.txt_receipt = place(QTextEdit(), page, 15, 90, 610, 480)
        self.txt_receipt.setReadOnly(True)
        self.txt_receipt.setStyleSheet(MONO)

        self.btn_find.clicked.connect(self.find_receipt)
        self.txt_find.returnPressed.connect(self.find_receipt)

    def find_receipt(self):
        self.txt_receipt.setPlainText("")  # never leave an old receipt on screen
        try:
            order = self.service.find_receipt(self.txt_find.text())
            self.txt_receipt.setPlainText(build_receipt(order))
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))


def main():
    app = QApplication(sys.argv)
    try:
        window = KaPeWindow()
    except DatabaseError as error:
        QMessageBox.critical(None, "KaPe", str(error))
        return 1
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())