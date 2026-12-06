"""staff.py - DEMONSTRATION ONLY. A second window that shows the Update, Cancel and Delete
methods and the dashboard working. KaPe itself is a customer-only application: main.py never
uses any of this. Run it with:  python staff.py   (it uses the same kape.db as main.py)
There is no login, so this file is not a security feature."""
import sys

from PyQt6.QtWidgets import (QApplication, QComboBox, QLineEdit, QMessageBox, QPushButton,
                             QTextEdit, QWidget)

from database import DatabaseError, OrderRepository
from main import MONO, fill, label, make_table, place
from ordering import Customer
from transactions import OrderService, build_receipt

STATUS_FILTERS = ("All", "Pending", "Cancelled")
LIST_LIMIT = 200  # the table shows at most this many orders (newest first)


class StaffOrderRepository(OrderRepository):
    """OrderRepository plus a list query, kept here because only this demo needs it."""

    def list_orders(self, status=None):
        sql = ("SELECT reference_number, timestamp, order_type, customer_name, total, status "
               "FROM orders")
        args = ()
        if status:
            sql += " WHERE status = ?"
            args = (status,)
        sql += " ORDER BY order_no DESC LIMIT ?"
        with self.connect() as conn:
            return [tuple(row) for row in conn.execute(sql, args + (LIST_LIMIT,))]


class StaffDemoWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.service = OrderService(orders=StaffOrderRepository())
        self.service.start()
        self.reference = None  # Reference Number of the order being shown

        self.setWindowTitle("KaPe Staff (demonstration)")
        self.setFixedSize(640, 640)
        label(self, "Reference Number", 15, 10, 300)
        self.txt_find = place(QLineEdit(), self, 15, 27, 380)
        self.btn_find = place(QPushButton("Find Order"), self, 405, 25, 130, 26)

        label(self, "Orders, newest first (click one to open it)", 15, 62, 350)
        label(self, "Status", 440, 62, 45)
        self.cmb_status = place(QComboBox(), self, 490, 59, 135)
        self.cmb_status.addItems(STATUS_FILTERS)
        self.tbl_orders = make_table(self, ["Reference Number", "Date", "Type", "Customer",
                                            "Total", "Status"], 15, 82, 610, 170)

        self.txt_receipt = place(QTextEdit(), self, 15, 260, 610, 205)
        self.txt_receipt.setReadOnly(True)
        self.txt_receipt.setStyleSheet(MONO)

        label(self, "Customer Name", 15, 475)
        label(self, "Contact Number", 220, 475)
        self.txt_name = place(QLineEdit(), self, 15, 490, 190)
        self.txt_contact = place(QLineEdit(), self, 220, 490, 190)
        label(self, "Delivery Address", 15, 520)
        self.txt_address = place(QLineEdit(), self, 15, 535, 395)

        self.btn_update = place(QPushButton("Update Customer"), self, 15, 585, 140, 28)
        self.btn_cancel = place(QPushButton("Cancel Order"), self, 165, 585, 140, 28)
        self.btn_delete = place(QPushButton("Delete Order"), self, 315, 585, 140, 28)
        self.btn_dashboard = place(QPushButton("Dashboard"), self, 465, 585, 140, 28)

        self.btn_find.clicked.connect(self.find_order)
        self.txt_find.returnPressed.connect(self.find_order)
        self.cmb_status.currentTextChanged.connect(self.load_orders)
        self.tbl_orders.cellClicked.connect(self.pick_order)
        self.btn_update.clicked.connect(self.update_customer)
        self.btn_cancel.clicked.connect(self.cancel_order)
        self.btn_delete.clicked.connect(self.delete_order)
        self.btn_dashboard.clicked.connect(self.show_dashboard)

        self.load_orders()

    # ----------------------------------------------------------------- the list
    def load_orders(self, *_):
        status = self.cmb_status.currentText()
        try:
            rows = self.service.orders.list_orders(None if status == "All" else status)
        except DatabaseError as error:
            QMessageBox.warning(self, "KaPe Staff", str(error))
            return
        fill(self.tbl_orders, [(ref, ts, kind, name, f"{total:.2f}", state)
                               for ref, ts, kind, name, total, state in rows])

    def pick_order(self, row, _column):
        self.txt_find.setText(self.tbl_orders.item(row, 0).text())
        self.find_order()

    # ----------------------------------------------------------- one order
    def show_order(self, order):
        self.reference = order.reference_number
        self.txt_receipt.setPlainText(build_receipt(order))
        self.txt_name.setText(order.customer.name)
        self.txt_contact.setText(order.customer.contact)
        self.txt_address.setText(order.customer.address)

    def clear_order(self):
        self.reference = None
        self.txt_receipt.setPlainText("")
        for field in (self.txt_name, self.txt_contact, self.txt_address):
            field.setText("")

    def current(self):
        if self.reference is None:
            raise ValueError("Find an order first")
        return self.reference

    def find_order(self):
        self.clear_order()
        try:
            self.show_order(self.service.find_receipt(self.txt_find.text()))
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe Staff", str(error))

    def update_customer(self):
        try:
            order = self.service.find_receipt(self.current())
            order.change_customer(Customer(self.txt_name.text(), self.txt_contact.text(),
                                           self.txt_address.text()))
            self.service.orders.update_customer(order)
            self.show_order(order)
            self.load_orders()
            QMessageBox.information(self, "KaPe Staff", "Customer details were updated")
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe Staff", str(error))

    def cancel_order(self):
        try:
            reference = self.current()
            if QMessageBox.question(self, "Cancel Order", "Cancel this order?") \
                    != QMessageBox.StandardButton.Yes:
                return
            order = self.service.find_receipt(reference)
            self.service.orders.cancel(order)
            self.show_order(order)
            self.load_orders()
            QMessageBox.information(self, "KaPe Staff", "Order cancelled and items returned to stock")
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe Staff", str(error))

    def delete_order(self):
        try:
            reference = self.current()
            if QMessageBox.question(self, "Delete Order", "Delete this order? This cannot be undone.") \
                    != QMessageBox.StandardButton.Yes:
                return
            order = self.service.find_receipt(reference)
            order.ensure_deletable()
            self.service.orders.delete(order.order_id)
            self.clear_order()
            self.load_orders()
            QMessageBox.information(self, "KaPe Staff", "Order deleted")
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe Staff", str(error))

    def show_dashboard(self):
        try:
            d = self.service.dashboard()
        except DatabaseError as error:
            QMessageBox.warning(self, "KaPe Staff", str(error))
            return
        lines = [f"Total sales:      PHP {d['total_sales']:.2f}",
                 f"Completed orders: {d['completed_orders']}",
                 f"Online orders:    {d['online_orders']}",
                 f"Total products:   {d['total_products']}", "", "Sales by order type"]
        lines += [f"  {n:<16}{c:>3} order(s)  PHP {t:>9.2f}" for n, c, t in d["sales_by_channel"]]
        lines += ["", "Best-selling products"]
        lines += [f"  {n:<22}{s} sold" for n, s in d["best_sellers"]] or ["  None yet."]
        lines += ["", "Low-stock products (5 or less)"]
        lines += [f"  {n:<22}{s} left" for n, s in d["low_stock"]] or ["  None."]
        dialog = QMessageBox(self)
        dialog.setWindowTitle("Dashboard")
        dialog.setText("\n".join(lines))
        dialog.setStyleSheet(MONO)
        dialog.exec()


def main():
    app = QApplication(sys.argv)
    try:
        window = StaffDemoWindow()
    except DatabaseError as error:
        QMessageBox.critical(None, "KaPe Staff", str(error))
        return 1
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())