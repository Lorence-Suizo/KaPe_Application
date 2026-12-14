import os

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QColor, QFont, QPainter, QPixmap, QTextDocument
from PyQt6.QtWidgets import QDialog, QFileDialog, QMessageBox

# IMPORT DATABASE, RECEIPT GENERATION, AND UI FUNCTIONS
from database import DatabaseError
from receipt_builder import build_breakdown_html, build_receipt_html
from ui import ASSETS, make_button, make_receipt_box, put


# GET LOGO FILE URL
def logo_url():
    path = os.path.join(ASSETS, "kape_icon.png")
    return QUrl.fromLocalFile(path).toString() if os.path.exists(path) else ""


# GENERATE RECEIPT HTML CONTENT
# THERE ARE TWO VERSIONS OF A RECEIPT. private=True IS SHOWN TO THE OWNER (RIGHT AFTER
# CHECKOUT AND IN MY ORDERS) AND INCLUDES THE CONTACT NUMBER AND DELIVERY ADDRESS.
# private=False IS USED BY FIND RECEIPT: ANYONE WHO HAS A REFERENCE NUMBER CAN LOOK IT UP,
# SO PERSONAL DETAILS ARE HIDDEN FROM PEOPLE WHO ARE NOT PROVEN TO BE THE CUSTOMER.
def receipt_html(order, private):
    return build_receipt_html(order, private, logo_url())


# CREATE FORMATTED RECEIPT DOCUMENT
def receipt_document(order, private):

    # SET RECEIPT FONT
    font = QFont()
    font.setFamilies(["Segoe UI", "Arial", "sans-serif"])
    font.setPointSize(10)

    # CREATE DOCUMENT AND APPLY FONT AND HTML CONTENT
    document = QTextDocument()
    document.setDefaultFont(font)
    document.setHtml(receipt_html(order, private))
    document.setTextWidth(480)
    return document


# CONVERT RECEIPT DOCUMENT INTO AN IMAGE
def receipt_pixmap(order, private):

    # GET FORMATTED RECEIPT DOCUMENT AND ITS SIZE
    document = receipt_document(order, private)
    size = document.size().toSize()

    # CREATE WHITE IMAGE WITH THE SAME SIZE AS THE DOCUMENT
    pixmap = QPixmap(size.width(), size.height())
    pixmap.fill(QColor("#FFFFFF"))

    # DRAW RECEIPT CONTENT ONTO THE IMAGE
    painter = QPainter(pixmap)
    document.drawContents(painter)
    painter.end()
    return pixmap


# SAVE RECEIPT AS A PNG IMAGE
def save_receipt_image(parent, order, private):

    # ASK USER WHERE TO SAVE THE RECEIPT IMAGE
    path, _kind = QFileDialog.getSaveFileName(
        parent, "Save Receipt as Image", f"{order.reference_number}.png", "PNG image (*.png)")

    # STOP IF USER CANCELS THE SAVE DIALOG
    if not path:
        return

    # ENSURE FILE USES PNG EXTENSION
    if not path.lower().endswith(".png"):
        path += ".png"

    # GENERATE AND SAVE RECEIPT IMAGE
    if not receipt_pixmap(order, private).save(path, "PNG"):
        raise ValueError("The image could not be saved")

    # NOTIFY USER AFTER SUCCESSFUL SAVE
    QMessageBox.information(parent, "KaPe", f"Receipt image saved:\n{path}")


# ASK CUSTOMER TO CONFIRM THE ORDER
def confirm_order(parent, order):

    # CREATE ORDER CONFIRMATION DIALOG
    box = QMessageBox(parent)
    box.setWindowTitle("Confirm Order")
    box.setTextFormat(Qt.TextFormat.RichText)

    # DISPLAY ORDER BREAKDOWN FOR REVIEW
    box.setText("<b>Please review your order</b><br><br>" + build_breakdown_html(order))

    # CREATE PLACE ORDER AND BACK BUTTONS
    place = box.addButton("Place Order", QMessageBox.ButtonRole.AcceptRole)
    box.addButton("Back", QMessageBox.ButtonRole.RejectRole)

    # WAIT FOR CUSTOMER RESPONSE
    box.exec()

    # CHECK IF CUSTOMER SELECTED PLACE ORDER
    return box.clickedButton() == place


# RECEIPT DISPLAY WINDOW
class ReceiptDialog(QDialog):
    """Popup window that shows a receipt and lets the user save it as an image."""

    # INITIALIZE RECEIPT WINDOW
    def __init__(self, parent, order, private):
        super().__init__(parent)
        self.order = order
        self.private = private
        self.setWindowTitle("Receipt")
        self.setFixedSize(500, 670)

        # CREATE RECEIPT DISPLAY AREA
        self.view = make_receipt_box(self, 0, 0, 500, 604)
        self.view.setHtml(receipt_html(order, private))

        # CREATE SAVE AND CLOSE BUTTONS
        self.btn_save = put(make_button("Save as Image"), self, 15, 620, 150, 34)
        self.btn_close = put(make_button("Close"), self, 384, 620, 100, 34)

        # CONNECT BUTTONS TO THEIR FUNCTIONS
        self.btn_save.clicked.connect(self.save_it)
        self.btn_close.clicked.connect(self.accept)

    # SAVE CURRENT RECEIPT AS AN IMAGE
    def save_it(self):
        try:
            save_receipt_image(self, self.order, self.private)
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))