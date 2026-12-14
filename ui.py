import os

# IMPORT PYQT6 CORE, GRAPHICS, AND WIDGET COMPONENTS
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QIcon, QPainter, QPixmap
from PyQt6.QtWidgets import (QAbstractItemView, QHeaderView, QLabel, QMessageBox, QPushButton,
                             QTableWidget, QTableWidgetItem, QTextEdit)


# SET ASSET DIRECTORY AND UI COLORS
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
BACKGROUND_COLORS = ["#8B5A2B", "#A9743F", "#6F4E37", "#B07D4F", "#5A3E2B", "#7C9A6A"]
RULE_GOOD = "#6FCF8A"
RULE_BAD = "#FF7B6B"


# POSITION AND SIZE A WIDGET INSIDE ITS PARENT
def put(widget, parent, x, y, w, h=30):
    widget.setParent(parent)
    widget.setGeometry(x, y, w, h)
    return widget


# CREATE AND POSITION A LABEL
def label(parent, text, x, y, w=160, h=18, name=""):
    lbl = QLabel(text, parent)
    lbl.setGeometry(x, y, w, h)

    # SET LABEL OBJECT NAME WHEN PROVIDED
    if name:
        lbl.setObjectName(name)
    return lbl


# CREATE A BUTTON WITH AN OPTIONAL OBJECT NAME
def make_button(text, name=""):
    button = QPushButton(text)
    if name:
        button.setObjectName(name)
    return button


# CREATE AND CONFIGURE A TABLE
def make_table(parent, headers, x, y, w, h):
    table = put(QTableWidget(0, len(headers)), parent, x, y, w, h)
    table.setHorizontalHeaderLabels(headers)

    # PREVENT USERS FROM EDITING TABLE CELLS
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

    # ALLOW SELECTION OF ONE ENTIRE ROW AT A TIME
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

    # ENABLE ALTERNATING ROW COLORS AND HIDE ROW HEADERS
    table.setAlternatingRowColors(True)
    table.verticalHeader().setVisible(False)

    # MAKE TABLE COLUMNS STRETCH TO FIT AVAILABLE SPACE
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    return table


# SET INDIVIDUAL TABLE COLUMN WIDTHS
def set_widths(table, widths, stretch):
    header = table.horizontalHeader()
    for column, width in enumerate(widths):

        # MAKE THE SPECIFIED COLUMN FILL THE REMAINING SPACE
        if column == stretch:
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Stretch)
        else:
            # SET OTHER COLUMNS TO FIXED WIDTHS
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            table.setColumnWidth(column, width)


# CREATE A READ-ONLY RECEIPT TEXT BOX
def make_receipt_box(parent, x, y, w, h):
    box = put(QTextEdit(), parent, x, y, w, h)
    box.setReadOnly(True)
    box.setObjectName("receipt")
    return box


# FILL A TABLE WITH PROVIDED ROW DATA
def fill(table, rows):
    table.setRowCount(0)
    for row in rows:

        # INSERT A NEW ROW AT THE END OF THE TABLE
        r = table.rowCount()
        table.insertRow(r)

        # INSERT EACH VALUE INTO ITS CORRESPONDING COLUMN
        for c, value in enumerate(row):
            table.setItem(r, c, QTableWidgetItem(str(value)))


# LOAD PRODUCT IMAGE OR GENERATE A FALLBACK IMAGE
def product_image(product, size):

    # SEARCH FOR PRODUCT-SPECIFIC IMAGE FIRST, THEN DEFAULT KAPE ICON
    for name in (product.code, "kape_icon"):
        pixmap = QPixmap(os.path.join(ASSETS, name + ".png"))
        if not pixmap.isNull():
            return pixmap.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio,
                                 Qt.TransformationMode.SmoothTransformation)

    # CREATE COLORED PLACEHOLDER IF NO IMAGE IS AVAILABLE
    pixmap = QPixmap(size, size)
    pixmap.fill(QColor(BACKGROUND_COLORS[sum(map(ord, product.code)) % len(BACKGROUND_COLORS)]))

    # DRAW FIRST LETTER OF PRODUCT NAME ON PLACEHOLDER
    painter = QPainter(pixmap)
    painter.setPen(QColor("#FAF5EE"))
    painter.setFont(QFont("Segoe UI", max(size // 3, 8), QFont.Weight.Bold))
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, product.name[:1])
    painter.end()
    return pixmap


# DISPLAY PRODUCT INFORMATION IN THE MENU TABLE
def fill_products(table, products):
    table.setRowCount(0)
    for product in products:

        # INSERT A NEW ROW FOR EACH PRODUCT
        r = table.rowCount()
        table.insertRow(r)

        # CREATE PRODUCT IMAGE CELL
        picture = QTableWidgetItem("")
        picture.setIcon(QIcon(product_image(product, 52)))

        # CREATE PRODUCT NAME, DESCRIPTION, AND PRICE CELLS
        cells = [picture, QTableWidgetItem(product.name),
                 QTableWidgetItem(product.summary() if product.is_orderable()
                                  else "Currently unavailable"),
                 QTableWidgetItem(f"{product.price:.2f}")]

        # DISABLE AND GRAY OUT UNAVAILABLE PRODUCTS
        for column, cell in enumerate(cells):
            if not product.is_orderable():
                cell.setFlags(Qt.ItemFlag.NoItemFlags)
                cell.setForeground(QColor("#A89B8C"))
            table.setItem(r, column, cell)


# DISPLAY YES OR NO CONFIRMATION DIALOG
def ask(parent, title, text):
    buttons = QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
    return QMessageBox.question(parent, title, text, buttons) == QMessageBox.StandardButton.Yes