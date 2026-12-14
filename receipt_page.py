from PyQt6.QtWidgets import QLineEdit, QMessageBox, QWidget

from database import DatabaseError
from receipts import ReceiptDialog, receipt_html, save_receipt_image
from ui import label, make_button, make_receipt_box, put


# RECEIPT PAGE
class ReceiptPage(QWidget):
    """Find Receipt page: look up a receipt by Reference Number (private details hidden)."""
    def __init__(self, main):
        super().__init__()
        self.main = main

        # CREATE REFERENCE NUMBER INPUT
        label(self, "Reference Number", 0, 0, 300)
        self.txt_find = put(QLineEdit(), self, 0, 22, 940, 34)
        self.txt_find.setPlaceholderText("e.g. KAPE-1A2B3C4D5E6F...")
        self.btn_find = put(make_button("Find Receipt"), self, 950, 22, 210, 34)

        # CREATE RECEIPT DISPLAY AND IMAGE SAVE BUTTON
        label(self, "Receipt", 0, 72, 300)
        self.btn_image = put(make_button("Save Receipt as Image"), self, 940, 66, 220, 30)
        self.btn_image.setEnabled(False)
        self.txt_receipt = make_receipt_box(self, 0, 104, 1160, 460)

        # STORE THE CURRENTLY FOUND ORDER
        self.order = None

        # CONNECT BUTTONS AND ENTER KEY TO THEIR FUNCTIONS
        self.btn_find.clicked.connect(self.find_receipt)
        self.btn_image.clicked.connect(self.save_image)
        self.txt_find.returnPressed.connect(self.find_receipt)

    # FOCUS ON REFERENCE NUMBER INPUT WHEN PAGE OPENS
    def refresh(self):
        self.txt_find.setFocus()

    # CLEAR RECEIPT PAGE DATA
    def reset(self):
        self.txt_find.setText("")
        self.txt_receipt.setPlainText("")
        self.order = None
        self.btn_image.setEnabled(False)

    # FIND AND DISPLAY RECEIPT USING REFERENCE NUMBER
    def find_receipt(self):
        # CLEAR PREVIOUS RECEIPT DATA
        self.txt_receipt.setPlainText("")
        self.order = None
        self.btn_image.setEnabled(False)

        try:
            # SEARCH FOR ORDER USING ENTERED REFERENCE NUMBER
            order = self.main.order_service.find_receipt(self.txt_find.text())

            # STORE FOUND ORDER AND ENABLE IMAGE SAVING
            self.order = order
            self.btn_image.setEnabled(True)

            # DISPLAY RECEIPT IN THE PAGE
            self.txt_receipt.setHtml(receipt_html(order, False))

            # OPEN RECEIPT IN A SEPARATE DIALOG
            ReceiptDialog(self, order, False).exec()

        # DISPLAY WARNING IF RECEIPT CANNOT BE FOUND
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))

    # SAVE CURRENTLY FOUND RECEIPT AS AN IMAGE
    def save_image(self):
        try:
            # CHECK IF A RECEIPT HAS BEEN FOUND
            if self.order is None:
                raise ValueError("Find a receipt first")

            # SAVE RECEIPT USING ITS STORED ORDER DATA
            save_receipt_image(self, self.order, False)

        # DISPLAY WARNING IF IMAGE SAVING FAILS
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))