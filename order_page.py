from PyQt6.QtCore import QSize, Qt
from PyQt6.QtWidgets import QComboBox, QDialog, QLineEdit, QMessageBox, QSpinBox, QWidget

# IMPORT DATABASE, ORDERING, RECEIPT, TRANSACTION, AND UI FUNCTIONS
from database import DatabaseError
from ordering import (DRINK_SIZES, ORDER_CLASSES, ORDER_TYPES, PAYMENT_METHODS, SIZE_EXTRA,
                      TEMPERATURES, Customer, vat_on)
from receipts import ReceiptDialog, confirm_order
from receipt_builder import vat_label
from ui import fill, fill_products, label, make_button, make_table, product_image, put, set_widths


# PRODUCT DETAILS POPUP WINDOW
class ProductDialog(QDialog):
    """Popup showing a drink's full description, lactose and allergen details."""

    # INITIALIZE PRODUCT DETAILS WINDOW
    def __init__(self, parent, product):
        super().__init__(parent)
        self.setWindowTitle(product.name)
        self.setFixedSize(520, 420)

        # DISPLAY PRODUCT IMAGE
        picture = label(self, "", 24, 24, 170, 170, "photo")
        picture.setPixmap(product_image(product, 170))

        # DISPLAY PRODUCT NAME AND PRICE
        label(self, product.name, 214, 24, 282, 34, "detailname")
        label(self, f"PHP {product.price:.2f} (Small)", 214, 62, 282, 22, "detailprice")

        # DISPLAY AVAILABLE SIZES AND ADDITIONAL PRICES
        label(self, f"Medium +{SIZE_EXTRA['Medium']:.0f}   Large +{SIZE_EXTRA['Large']:.0f}",
              214, 86, 282, 20)

        # DISPLAY AVAILABLE SERVING TEMPERATURES
        label(self, "Served: " + " or ".join(product.temperatures), 214, 108, 282, 20)

        # DISPLAY PRODUCT DESCRIPTION
        description = label(self, product.description, 214, 134, 282, 90)
        description.setWordWrap(True)
        description.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        # DISPLAY LACTOSE INFORMATION
        label(self, "Lactose", 24, 232, 200, 20, "detailkey")
        label(self, product.lactose, 24, 254, 472, 22, "ok" if product.lactose_free() else "warn")

        # DISPLAY ALLERGEN INFORMATION
        label(self, "Allergens", 24, 290, 200, 20, "detailkey")
        allergens = label(self, product.allergens, 24, 312, 472, 40)
        allergens.setWordWrap(True)
        allergens.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        # CLOSE PRODUCT DETAILS WINDOW
        self.btn_close = put(make_button("Close", "accent"), self, 396, 368, 100, 34)
        self.btn_close.clicked.connect(self.accept)


# CUSTOMER ORDER PAGE
class OrderPage(QWidget):
    """New Order page: menu, cart, price breakdown and checkout."""

    # INITIALIZE ORDER PAGE AND CREATE ITS INTERFACE
    def __init__(self, main):
        super().__init__()
        self.main = main

        # BUILD EACH SECTION OF THE PAGE, THEN CONNECT ITS EVENTS
        self.build_menu_section()
        self.build_cart_section()
        self.build_summary_box()
        self.build_checkout_form()
        self.connect_signals()

        # LOAD PRODUCTS AND APPLY INITIAL ORDER TYPE SETTINGS
        self.load_products()
        self.order_type_changed()

    # CREATE MENU TABLE, DRINK SELECTION INPUTS AND PRODUCT DETAILS BUTTON
    def build_menu_section(self):
        # CREATE PRODUCT MENU TABLE
        label(self, "Menu", 0, 0, 600, 24, "panel")
        self.products = []
        self.orderable = []
        self.tbl_products = make_table(
            self, ["", "Name", "Description", "Price"], 0, 28, 600, 418)
        self.tbl_products.verticalHeader().setDefaultSectionSize(64)
        self.tbl_products.setIconSize(QSize(52, 52))
        self.tbl_products.setWordWrap(True)
        set_widths(self.tbl_products, [70, 140, 0, 80], 2)

        # CREATE PRODUCT SELECTION AND QUANTITY INPUTS
        label(self, "Drink", 0, 454, 180)
        label(self, "Size", 190, 454, 125)
        label(self, "Temperature", 325, 454, 90)
        label(self, "Qty", 425, 454, 60)
        self.cmb_product = put(QComboBox(), self, 0, 472, 180)
        self.cmb_size = put(QComboBox(), self, 190, 472, 125)
        self.cmb_size.addItems([f"{s} (+{SIZE_EXTRA[s]:.0f})" if SIZE_EXTRA[s] else s
                                for s in DRINK_SIZES])
        self.cmb_temp = put(QComboBox(), self, 325, 472, 90)
        self.cmb_temp.addItems(TEMPERATURES)
        self.spn_qty = put(QSpinBox(), self, 425, 472, 60)
        self.spn_qty.setRange(1, 99)

        # CREATE ADD TO CART BUTTON
        self.btn_add = put(make_button("Add to Cart", "accent"), self, 495, 472, 105)

        # CREATE PRODUCT DETAILS BUTTON AND INSTRUCTIONS
        self.btn_details = put(make_button("View Details"), self, 0, 516, 170, 34)
        label(self, "Click a drink to select it. Double-click for the full description, "
              "lactose and allergen details.", 180, 516, 420, 34, "hintsmall").setWordWrap(True)

    # CREATE CART TABLE AND CART MANAGEMENT BUTTONS
    def build_cart_section(self):
        # CREATE ORDER BREAKDOWN TABLE
        label(self, "Order Breakdown", 620, 0, 540, 24, "panel")
        self.tbl_cart = make_table(
            self, ["Item", "Options", "Qty", "Unit", "Amount"], 620, 28, 540, 150)
        set_widths(self.tbl_cart, [0, 100, 40, 70, 84], 0)

        # CREATE CART MANAGEMENT BUTTONS
        self.btn_remove = put(make_button("Remove"), self, 620, 184, 110)
        self.btn_clear = put(make_button("Clear Cart"), self, 740, 184, 110)

    # CREATE ORDER SUMMARY BOX (PRICES, VAT, DELIVERY FEE AND TOTAL)
    def build_summary_box(self):
        # CREATE ORDER SUMMARY CONTAINER
        self.box_summary = put(QWidget(), self, 620, 222, 540, 154)
        self.box_summary.setObjectName("summary")

        # DISPLAY BASE PRICE AND SIZE EXTRAS
        self.lbl_base_name = label(self.box_summary, "", 16, 8, 300, 22, "sumlabel")
        self.lbl_base = label(self.box_summary, "", 316, 8, 208, 22, "sumvalue")
        label(self.box_summary, "Size extras", 16, 32, 300, 22, "sumlabel")
        self.lbl_extra = label(self.box_summary, "", 316, 32, 208, 22, "sumvalue")

        # DISPLAY VAT AND DELIVERY FEE
        self.lbl_vat_name = label(self.box_summary, vat_label(), 16, 56, 300, 22, "sumlabel")
        self.lbl_vat = label(self.box_summary, "", 316, 56, 208, 22, "sumvalue")
        self.lbl_fee_name = label(self.box_summary, "Delivery fee", 16, 80, 300, 22, "sumlabel")
        self.lbl_fee = label(self.box_summary, "", 316, 80, 208, 22, "sumvalue")

        # DISPLAY FINAL ORDER TOTAL
        label(self.box_summary, "", 16, 108, 508, 2, "line")
        label(self.box_summary, "TOTAL", 16, 114, 160, 34, "totallabel")
        self.lbl_grand = label(self.box_summary, "", 176, 112, 348, 38, "grand")

        # ALIGN ORDER SUMMARY VALUES TO THE RIGHT
        for value in (self.lbl_base, self.lbl_extra, self.lbl_vat, self.lbl_fee, self.lbl_grand):
            value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

    # CREATE ORDER TYPE, PAYMENT, CUSTOMER AND DELIVERY ADDRESS INPUTS
    def build_checkout_form(self):
        # CREATE ORDER TYPE AND PAYMENT METHOD INPUTS
        label(self, "Order Type", 620, 384, 260)
        label(self, "Payment", 900, 384, 260)
        self.cmb_type = put(QComboBox(), self, 620, 402, 260)
        self.cmb_type.addItems(ORDER_TYPES)
        self.cmb_pay = put(QComboBox(), self, 900, 402, 260)
        self.cmb_pay.addItems(PAYMENT_METHODS)

        # CREATE CUSTOMER INFORMATION INPUTS
        label(self, "Customer Name", 620, 440, 260)
        label(self, "Contact Number", 900, 440, 260)
        self.txt_name = put(QLineEdit(), self, 620, 458, 260)
        self.txt_contact = put(QLineEdit(), self, 900, 458, 260)

        # CREATE DELIVERY ADDRESS INPUT AND CHECKOUT BUTTON
        label(self, "Delivery Address", 620, 496, 260)
        self.txt_address = put(QLineEdit(), self, 620, 514, 390)
        self.btn_checkout = put(make_button("Checkout", "accent"), self, 1020, 512, 140, 34)

    # CONNECT TABLE, INPUT AND BUTTON EVENTS TO THEIR FUNCTIONS
    def connect_signals(self):
        # CONNECT TABLE AND INPUT EVENTS TO THEIR FUNCTIONS
        self.tbl_products.cellClicked.connect(self.pick_product)
        self.tbl_products.cellDoubleClicked.connect(self.double_clicked)
        self.cmb_product.currentIndexChanged.connect(self.product_changed)

        # CONNECT ORDER BUTTONS TO THEIR FUNCTIONS
        self.btn_details.clicked.connect(self.open_details)
        self.btn_add.clicked.connect(self.add_item)
        self.btn_remove.clicked.connect(self.remove_item)
        self.btn_clear.clicked.connect(self.clear_cart)
        self.btn_checkout.clicked.connect(self.checkout)

        # UPDATE ORDER SUMMARY WHEN ORDER TYPE CHANGES
        self.cmb_type.currentTextChanged.connect(self.order_type_changed)

    # REFRESH PRODUCTS AND CART WHEN ORDER PAGE IS OPENED
    def refresh(self):
        self.load_products()
        self.load_cart()

    # LOAD PRODUCTS FROM THE DATABASE
    def load_products(self):
        # SAVE CURRENTLY SELECTED PRODUCT
        selected = self.selected_product()

        # RETRIEVE ALL PRODUCTS AND FILTER ORDERABLE PRODUCTS
        self.products = self.main.order_service.products.all()
        self.orderable = [p for p in self.products if p.is_orderable()]

        # DISPLAY PRODUCTS IN THE MENU TABLE
        fill_products(self.tbl_products, self.products)

        # UPDATE PRODUCT DROPDOWN
        self.cmb_product.clear()
        self.cmb_product.addItems([p.name for p in self.orderable])

        # RESTORE PREVIOUSLY SELECTED PRODUCT
        index = 0
        for position, product in enumerate(self.orderable):
            if selected is not None and product.code == selected.code:
                index = position
        self.cmb_product.setCurrentIndex(index)

    # GET CURRENTLY SELECTED ORDERABLE PRODUCT
    def selected_product(self):
        index = self.cmb_product.currentIndex()
        return self.orderable[index] if 0 <= index < len(self.orderable) else None

    # UPDATE TEMPERATURE OPTIONS WHEN PRODUCT CHANGES
    def product_changed(self, index):
        product = self.selected_product()
        if product is None:
            return

        # PRESERVE CURRENT TEMPERATURE IF AVAILABLE FOR THE NEW PRODUCT
        current = self.cmb_temp.currentText()
        self.cmb_temp.clear()
        self.cmb_temp.addItems(list(product.temperatures))
        if current in product.temperatures:
            self.cmb_temp.setCurrentIndex(product.temperatures.index(current))

        # HIGHLIGHT SELECTED PRODUCT IN THE MENU TABLE
        self.tbl_products.selectRow(self.products.index(product))

    # UPDATE CART TABLE AND ORDER PRICE SUMMARY
    def load_cart(self):
        cart = self.main.cart

        # DISPLAY ITEMS CURRENTLY IN THE CART
        fill(self.tbl_cart, [(i.name, i.options(), i.quantity, f"{i.unit_price:.2f}",
                              f"{i.subtotal():.2f}") for i in cart.items])

        # CALCULATE DELIVERY FEE, SIZE EXTRAS, VAT, AND ITEM COUNT
        fee = ORDER_CLASSES[self.cmb_type.currentText()].delivery_charge
        extras = cart.extras_total()
        vat = vat_on(cart.subtotal())
        count = sum(i.quantity for i in cart.items)

        # DISPLAY BASE PRICE AND NUMBER OF ITEMS
        self.lbl_base_name.setText(f"Drinks at base price ({count} item{'' if count == 1 else 's'})")
        self.lbl_base.setText(f"PHP {cart.subtotal() - extras:.2f}")

        # DISPLAY SIZE EXTRAS, VAT, AND DELIVERY FEE
        self.lbl_extra.setText(f"PHP {extras:.2f}")
        self.lbl_vat.setText(f"PHP {vat:.2f}")
        self.lbl_fee.setText(f"PHP {fee:.2f}")

        # DISPLAY FINAL TOTAL INCLUDING VAT AND DELIVERY FEE
        self.lbl_grand.setText(f"PHP {round(cart.subtotal() + vat + fee, 2):.2f}")

    # UPDATE DELIVERY ADDRESS AND ORDER SUMMARY WHEN ORDER TYPE CHANGES
    def order_type_changed(self, *_):
        self.txt_address.setEnabled(self.cmb_type.currentText() == "Online Delivery")
        self.load_cart()

    # FILL CUSTOMER INPUTS USING THE LOGGED-IN USER'S INFORMATION
    def fill_customer(self):
        user = self.main.user
        customer = user.customer() if user else Customer()
        self.txt_name.setText(customer.name)
        self.txt_contact.setText(customer.contact)
        self.txt_address.setText(customer.address)

    # SELECT PRODUCT WHEN A ROW IN THE MENU TABLE IS CLICKED
    def pick_product(self, row, _column):
        product = self.products[row] if 0 <= row < len(self.products) else None
        if product is not None and product.is_orderable():
            self.cmb_product.setCurrentIndex(self.orderable.index(product))

    # OPEN PRODUCT DETAILS WHEN A MENU ROW IS DOUBLE-CLICKED
    def double_clicked(self, row, column):
        self.pick_product(row, column)
        self.open_details()

    # OPEN THE SELECTED PRODUCT'S DETAILS WINDOW
    def open_details(self):
        try:
            product = self.selected_product()
            if product is None:
                raise ValueError("Select a drink first")
            ProductDialog(self, product).exec()
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))

    # ADD SELECTED PRODUCT TO THE CART
    def add_item(self):
        try:
            product = self.selected_product()
            if product is None:
                raise ValueError("Select a drink first")

            # ADD PRODUCT WITH ITS SELECTED SIZE, TEMPERATURE, AND QUANTITY
            self.main.cart.add(product, DRINK_SIZES[self.cmb_size.currentIndex()],
                               self.cmb_temp.currentText(), self.spn_qty.value())

            # REFRESH CART TABLE AND PRICE SUMMARY
            self.load_cart()
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))

    # REMOVE SELECTED ITEM FROM THE CART
    def remove_item(self):
        try:
            self.main.cart.remove(self.tbl_cart.currentRow())
            self.load_cart()
        except ValueError as error:
            QMessageBox.warning(self, "KaPe", str(error))

    # REMOVE ALL ITEMS FROM THE CART
    def clear_cart(self):
        self.main.cart.clear()
        self.load_cart()

    # PROCESS CUSTOMER CHECKOUT
    def checkout(self):
        try:
            # GET SELECTED ORDER TYPE AND CUSTOMER INFORMATION
            order_type = self.cmb_type.currentText()
            customer = Customer(self.txt_name.text(), self.txt_contact.text(),
                                self.txt_address.text() if order_type == "Online Delivery" else "")

            # BUILD ORDER USING CART, PAYMENT, CUSTOMER, AND LOGGED-IN USER INFORMATION
            order = self.main.order_service.build_order(
                self.main.cart, order_type, self.cmb_pay.currentText(), customer, self.main.user)

            # ASK CUSTOMER TO CONFIRM THE ORDER BEFORE PROCESSING
            if not confirm_order(self, order):
                return

            # SAVE CONFIRMED ORDER AND UPDATE PRODUCT STOCK
            self.main.order_service.place_order(order)

            # CLEAR CART AND REFRESH CUSTOMER, CART, AND PRODUCT INFORMATION
            self.main.cart.clear()
            self.fill_customer()
            self.load_cart()
            self.load_products()

            # DISPLAY ORDER RECEIPT
            ReceiptDialog(self, order, True).exec()

        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))