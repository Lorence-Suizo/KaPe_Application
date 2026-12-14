import sys

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QMessageBox, QStackedWidget, QWidget

# IMPORT DATABASE AND ORDERING MODULES
from database import DatabaseError
from ordering import Cart

# IMPORT PAGE INTERFACES
from login_page import LoginPage
from order_page import OrderPage
from orders_page import MyOrdersPage
from receipt_page import ReceiptPage

# IMPORT USER INTERFACE HELPERS
from ui import label, make_button, put

# IMPORT ACCOUNT AND ORDER SERVICES
from transactions import AccountService, OrderService


# DEFINE APPLICATION STYLESHEET
STYLE = """
QWidget { background: #FAF5EE; color: #2B1D14; font-size: 14px; }
QLabel { background: transparent; }
QWidget#header { background: #6F4E37; }
QWidget#header QLabel { color: #FFFFFF; }
QLabel#title { font-size: 22px; font-weight: bold; }
QLabel#status { font-size: 14px; }
QLabel#total { font-weight: bold; font-size: 15px; }
QLabel#hint { color: #B3402E; font-weight: bold; }
QLabel#panel { font-size: 18px; font-weight: bold; color: #6F4E37; }
QLabel#hintsmall { color: #8A7D70; font-size: 12px; }
QLabel#caption { color: #8A7D70; font-size: 11px; }
QLabel#photo { background: #F0E6D8; border: 1px solid #E3D3BC; border-radius: 8px; }
QLabel#detailname { font-size: 22px; font-weight: bold; color: #6F4E37; }
QLabel#detailprice { font-size: 16px; font-weight: bold; color: #8A4F0F; }
QLabel#detailkey { font-size: 14px; font-weight: bold; color: #6F4E37; }
QLabel#ok { color: #3F7D4E; font-weight: bold; }
QLabel#warn { color: #B3402E; font-weight: bold; }
QWidget#summary { background: #F0E6D8; border: 2px solid #C8873A; border-radius: 8px; }
QLabel#sumlabel { font-size: 15px; }
QLabel#sumvalue { font-size: 16px; font-weight: bold; }
QLabel#totallabel { font-size: 22px; font-weight: bold; color: #6F4E37; }
QLabel#grand { font-size: 32px; font-weight: bold; color: #8A4F0F; }
QPushButton { background: #6F4E37; color: #FFFFFF; border: none; border-radius: 6px; padding: 6px 12px; }
QPushButton:hover { background: #5A3E2B; }
QPushButton:disabled { background: #D9CFC2; color: #8A7D70; }
QPushButton#accent { background: #C8873A; color: #2B1D14; font-weight: bold; }
QPushButton#accent:hover { background: #B4772F; }
QPushButton#danger { background: #B3402E; }
QPushButton#danger:hover { background: #983526; }
QPushButton#danger:disabled { background: #D9CFC2; color: #8A7D70; }
QPushButton#light { background: #FAF5EE; color: #6F4E37; font-weight: bold; }
QPushButton#light:hover { background: #F0E6D8; }
QPushButton#nav { background: transparent; color: #6F4E37; border-radius: 0; border-bottom: 3px solid transparent; font-size: 15px; }
QPushButton#nav:hover { background: #F0E6D8; }
QPushButton#nav[active="true"] { border-bottom: 3px solid #C8873A; font-weight: bold; }
QPushButton#nav:disabled { background: transparent; color: #A89B8C; }
QLineEdit, QComboBox, QSpinBox, QTextEdit { background: #FFFFFF; border: 1px solid #E3D3BC; border-radius: 6px; padding: 4px 8px; }
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QTextEdit:focus { border: 1px solid #C8873A; }
QLineEdit:disabled { background: #EFE8DE; color: #8A7D70; }
QTableWidget { background: #FFFFFF; alternate-background-color: #F0E6D8; gridline-color: #E3D3BC; border: 1px solid #E3D3BC; selection-background-color: #C8873A; selection-color: #2B1D14; }
QHeaderView::section { background: #E3D3BC; color: #2B1D14; padding: 6px; border: none; font-weight: bold; }
QWidget#gate, QWidget#backdrop { background: #2B1D14; }
QWidget#gate QLabel { color: #FAF5EE; }
QWidget#gate QMessageBox QLabel { color: #2B1D14; font-size: 14px; }
QLabel#badge { background: #C8873A; color: #2B1D14; font-size: 44px; font-weight: bold; border-radius: 45px; }
QLabel#brand { font-size: 34px; font-weight: bold; }
QLabel#tagline { color: #C8873A; font-size: 14px; }
QLabel#heading { font-size: 22px; font-weight: bold; }
QLabel#subheading { color: #BFAE9C; font-size: 13px; }
QLabel#small { color: #BFAE9C; font-size: 13px; }
QLabel#or { color: #BFAE9C; font-size: 12px; }
QLabel#line { background: #6F4E37; }
QLabel#note { color: #C8873A; font-size: 13px; }
QWidget#gate QLineEdit { background: #3A2A20; color: #FAF5EE; border: 1px solid #6F4E37; border-radius: 8px; padding: 6px 12px; placeholder-text-color: #9C8B7A; }
QWidget#gate QLineEdit:focus { border: 1px solid #C8873A; }
QWidget#gate QPushButton { border-radius: 8px; font-size: 15px; }
QWidget#gate QPushButton#accent { background: #C8873A; color: #2B1D14; font-weight: bold; }
QWidget#gate QPushButton#accent:hover { background: #D99A4E; }
QWidget#gate QPushButton#accent:disabled { background: #4A382C; color: #8C7B6B; }
QWidget#gate QPushButton#linkright { background: transparent; color: #C8873A; font-size: 12px; padding: 0; text-align: right; }
QWidget#gate QPushButton#linkright:hover { color: #E3A55C; }
QWidget#gate QLabel#ruletitle { color: #BFAE9C; font-size: 13px; font-weight: bold; }
QWidget#gate QLabel#rule { font-size: 13px; }
QWidget#gate QPushButton#outline { background: transparent; color: #FAF5EE; border: 1px solid #FAF5EE; }
QWidget#gate QPushButton#outline:hover { background: #3A2A20; }
QWidget#gate QPushButton#link { background: transparent; color: #C8873A; font-weight: bold; font-size: 13px; padding: 0; }
QWidget#gate QPushButton#link:hover { color: #E3A55C; }
QWidget#gate QPushButton#eye { background: transparent; color: #C8873A; font-size: 12px; padding: 0; }
"""


# MAIN APPLICATION WINDOW
class KaPeWindow(QWidget):
    """Main window: header, navigation, the three pages and the login screen."""
    def __init__(self):
        super().__init__()

        # INITIALIZE APPLICATION SERVICES
        self.order_service = OrderService()
        self.account_service = AccountService()
        self.order_service.start()

        # INITIALIZE USER SESSION AND CART
        self.user = None
        self.in_app = False
        self.cart = Cart()

        # CONFIGURE MAIN WINDOW
        self.setWindowTitle("KaPe Coffee Shop")
        self.setFixedSize(1200, 720)
        self.setStyleSheet(STYLE)

        # CREATE APPLICATION HEADER
        self.header = put(QWidget(), self, 0, 0, 1200, 64)
        self.header.setObjectName("header")
        label(self.header, "KaPe Coffee Shop", 20, 14, 320, 36, "title")
        self.lbl_status = label(self.header, "Guest", 640, 22, 310, 22, "status")
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignRight)

        # CREATE ACCOUNT BUTTONS
        self.btn_show_login = put(make_button("Log in", "light"), self.header, 970, 14, 100, 36)
        self.btn_show_register = put(make_button("Register", "light"), self.header, 1080, 14, 100, 36)
        self.btn_logout = put(make_button("Log out", "light"), self.header, 1080, 14, 100, 36)

        # CREATE NAVIGATION BAR
        self.nav_bar = put(QWidget(), self, 0, 66, 1200, 44)
        self.btn_nav_order = put(make_button("New Order", "nav"), self.nav_bar, 20, 4, 140, 36)
        self.btn_nav_orders = put(make_button("My Orders", "nav"), self.nav_bar, 170, 4, 190, 36)
        self.btn_nav_receipt = put(make_button("Find Receipt", "nav"), self.nav_bar, 370, 4, 150, 36)

        # STORE NAVIGATION BUTTONS
        self.nav_buttons = {"order": self.btn_nav_order, "orders": self.btn_nav_orders,
                            "receipt": self.btn_nav_receipt}

        # INITIALIZE APPLICATION PAGES
        self.stack = put(QStackedWidget(), self, 20, 114, 1160, 570)
        self.pages = {"order": OrderPage(self), "orders": MyOrdersPage(self),
                      "receipt": ReceiptPage(self)}

        # ADD PAGES TO THE STACKED WIDGET
        for page in self.pages.values():
            self.stack.addWidget(page)

        # CREATE LOGIN AND REGISTRATION BACKDROP
        self.backdrop = put(QWidget(), self, 0, 0, 1200, 720)
        self.backdrop.setObjectName("backdrop")
        self.gate = put(LoginPage(self), self.backdrop, 100, 0, 1000, 720)

        # CONNECT NAVIGATION BUTTONS TO THEIR FUNCTIONS
        self.btn_nav_order.clicked.connect(self.open_order)
        self.btn_nav_orders.clicked.connect(self.open_orders)
        self.btn_nav_receipt.clicked.connect(self.open_receipt)

        # CONNECT ACCOUNT BUTTONS TO THEIR FUNCTIONS
        self.btn_show_login.clicked.connect(self.open_login)
        self.btn_show_register.clicked.connect(self.open_register)
        self.btn_logout.clicked.connect(self.logout)

        # DISPLAY LOGIN SCREEN ON STARTUP
        self.show_gate()

    # DISPLAY INFORMATION MESSAGE
    def say(self, text):
        QMessageBox.information(self, "KaPe", text)

    # SWITCH BETWEEN APPLICATION PAGES
    def show_page(self, name):
        self.stack.setCurrentWidget(self.pages[name])
        self.pages[name].refresh()

        # UPDATE ACTIVE NAVIGATION BUTTON
        for key, button in self.nav_buttons.items():
            button.setProperty("active", key == name)
            button.style().unpolish(button)
            button.style().polish(button)

    # OPEN NEW ORDER PAGE
    def open_order(self):
        self.show_page("order")

    # OPEN CUSTOMER ORDER HISTORY
    def open_orders(self):
        self.show_page("orders")

    # OPEN RECEIPT LOOKUP PAGE
    def open_receipt(self):
        self.show_page("receipt")

    # DISPLAY LOGIN AND REGISTRATION SCREEN
    def show_gate(self):
        self.in_app = False
        self.login_changed()
        self.gate.reset()

    # OPEN LOGIN FORM
    def open_login(self):
        self.show_gate()
        self.gate.show_view("login")

    # OPEN REGISTRATION FORM
    def open_register(self):
        self.show_gate()
        self.gate.show_view("register")

    # UPDATE INTERFACE BASED ON LOGIN STATUS
    def login_changed(self):
        user = self.user
        self.lbl_status.setText(f"Logged in as {user.username}" if user else "Guest")

        # UPDATE MAIN INTERFACE VISIBILITY
        for widget in (self.header, self.nav_bar, self.stack):
            widget.setVisible(self.in_app)

        self.backdrop.setVisible(not self.in_app)
        self.gate.setVisible(not self.in_app)

        # UPDATE ACCOUNT BUTTON VISIBILITY
        self.btn_show_login.setVisible(self.in_app and user is None)
        self.btn_show_register.setVisible(self.in_app and user is None)
        self.btn_logout.setVisible(self.in_app and user is not None)

        # CONTROL ACCESS TO ORDER HISTORY
        self.btn_nav_orders.setEnabled(user is not None)
        self.btn_nav_orders.setText("My Orders" if user else "My Orders (log in)")

        # REFRESH PAGE DATA AFTER LOGIN CHANGES
        self.pages["order"].fill_customer()
        self.pages["orders"].refresh()
        self.pages["receipt"].reset()

    # ENTER APPLICATION AFTER SUCCESSFUL LOGIN
    def enter_app(self, user):
        self.user = user
        self.in_app = True
        self.login_changed()
        self.show_page("order")

    # LOG OUT CURRENT USER
    def logout(self):
        self.user = None
        self.cart.clear()
        self.show_gate()


# START APPLICATION
def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # INITIALIZE MAIN WINDOW
    try:
        window = KaPeWindow()
    except DatabaseError as error:
        QMessageBox.critical(None, "KaPe", str(error))
        return 1

    # DISPLAY APPLICATION WINDOW
    window.show()
    return app.exec()

# RUN APPLICATION ONLY WHEN THIS FILE IS STARTED DIRECTLY (NOT WHEN IMPORTED)
if __name__ == "__main__":
    sys.exit(main())