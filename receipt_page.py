from PyQt6.QtWidgets import QLineEdit, QMessageBox, QWidget

from database import DatabaseError
from receipts import ReceiptDialog, receipt_html, save_receipt_image
from ui import label, make_button, make_receipt_box, put


class ReceiptPage(QWidget):
    def __init__(self, main):
        super().__init__()
        self.main = main

        label(self, "Reference Number", 0, 0, 300)
        self.txt_find = put(QLineEdit(), self, 0, 22, 940, 34)
        self.txt_find.setPlaceholderText("e.g. KAPE-1A2B3C4D5E6F...")
        self.btn_find = put(make_button("Find Receipt"), self, 950, 22, 210, 34)
        label(self, "Receipt", 0, 72, 300)
        self.btn_image = put(make_button("Save Receipt as Image"), self, 940, 66, 220, 30)
        self.btn_image.setEnabled(False)
        self.txt_receipt = make_receipt_box(self, 0, 104, 1160, 460)
        self.order = None

        self.btn_find.clicked.connect(self.find_receipt)
        self.btn_image.clicked.connect(self.save_image)
        self.txt_find.returnPressed.connect(self.find_receipt)

    def refresh(self):
        self.txt_find.setFocus()

    def reset(self):
        self.txt_find.setText("")
        self.txt_receipt.setPlainText("")
        self.order = None
        self.btn_image.setEnabled(False)

    def find_receipt(self):
        self.txt_receipt.setPlainText("")
        self.order = None
        self.btn_image.setEnabled(False)
        try:
            order = self.main.order_service.find_receipt(self.txt_find.text())
            self.order = order
            self.btn_image.setEnabled(True)
            self.txt_receipt.setHtml(receipt_html(order, False))
            ReceiptDialog(self, order, False).exec()
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))

    def save_image(self):
        try:
            if self.order is None:
                raise ValueError("Find a receipt first")
            save_receipt_image(self, self.order, False)
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))
