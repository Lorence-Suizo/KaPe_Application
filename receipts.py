import os

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QColor, QFont, QPainter, QPixmap, QTextDocument
from PyQt6.QtWidgets import QDialog, QFileDialog, QMessageBox
from database import DatabaseError
from transactions import build_breakdown_html, build_receipt_html
from ui import ASSETS, make_button, make_receipt_box, put


def logo_url():
    path = os.path.join(ASSETS, "kape_icon.png")
    return QUrl.fromLocalFile(path).toString() if os.path.exists(path) else ""


def receipt_html(order, private):
    return build_receipt_html(order, private, logo_url())


def receipt_document(order, private):
    font = QFont()
    font.setFamilies(["Segoe UI", "Arial", "sans-serif"])
    font.setPointSize(10)
    document = QTextDocument()
    document.setDefaultFont(font)
    document.setHtml(receipt_html(order, private))
    document.setTextWidth(480)
    return document


def receipt_pixmap(order, private):
    document = receipt_document(order, private)
    size = document.size().toSize()
    pixmap = QPixmap(size.width(), size.height())
    pixmap.fill(QColor("#FFFFFF"))
    painter = QPainter(pixmap)
    document.drawContents(painter)
    painter.end()
    return pixmap


def save_receipt_image(parent, order, private):
    path, _kind = QFileDialog.getSaveFileName(
        parent, "Save Receipt as Image", f"{order.reference_number}.png", "PNG image (*.png)")
    if not path:
        return
    if not path.lower().endswith(".png"):
        path += ".png"
    if not receipt_pixmap(order, private).save(path, "PNG"):
        raise ValueError("The image could not be saved")
    QMessageBox.information(parent, "KaPe", f"Receipt image saved:\n{path}")

def confirm_order(parent, order):
    box = QMessageBox(parent)
    box.setWindowTitle("Confirm Order")
    box.setTextFormat(Qt.TextFormat.RichText)
    box.setText("<b>Please review your order</b><br><br>" + build_breakdown_html(order))
    place = box.addButton("Place Order", QMessageBox.ButtonRole.AcceptRole)
    box.addButton("Back", QMessageBox.ButtonRole.RejectRole)
    box.exec()
    return box.clickedButton() == place


class ReceiptDialog(QDialog):
    def __init__(self, parent, order, private):
        super().__init__(parent)
        self.order = order
        self.private = private
        self.setWindowTitle("Receipt")
        self.setFixedSize(500, 670)
        self.view = make_receipt_box(self, 0, 0, 500, 604)
        self.view.setHtml(receipt_html(order, private))
        self.btn_save = put(make_button("Save as Image"), self, 15, 620, 150, 34)
        self.btn_close = put(make_button("Close"), self, 384, 620, 100, 34)
        self.btn_save.clicked.connect(self.save_it)
        self.btn_close.clicked.connect(self.accept)

    def save_it(self):
        try:
            save_receipt_image(self, self.order, self.private)
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))