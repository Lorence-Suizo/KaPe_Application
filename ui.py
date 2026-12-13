import os

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QIcon, QPainter, QPixmap
from PyQt6.QtWidgets import (QAbstractItemView, QHeaderView, QLabel, QMessageBox, QPushButton,
                             QTableWidget, QTableWidgetItem, QTextEdit)


ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
PLACEHOLDER_COLORS = ["#8B5A2B", "#A9743F", "#6F4E37", "#B07D4F", "#5A3E2B", "#7C9A6A"]
RULE_GOOD = "#6FCF8A"
RULE_BAD = "#FF7B6B"


def put(widget, parent, x, y, w, h=30):
    widget.setParent(parent)
    widget.setGeometry(x, y, w, h)
    return widget


def label(parent, text, x, y, w=160, h=18, name=""):
    lbl = QLabel(text, parent)
    lbl.setGeometry(x, y, w, h)
    if name:
        lbl.setObjectName(name)
    return lbl


def make_button(text, name=""):
    button = QPushButton(text)
    if name:
        button.setObjectName(name)
    return button


def make_table(parent, headers, x, y, w, h):
    table = put(QTableWidget(0, len(headers)), parent, x, y, w, h)
    table.setHorizontalHeaderLabels(headers)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    table.setAlternatingRowColors(True)
    table.verticalHeader().setVisible(False)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    return table


def set_widths(table, widths, stretch):
    header = table.horizontalHeader()
    for column, width in enumerate(widths):
        if column == stretch:
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Stretch)
        else:
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            table.setColumnWidth(column, width)


def make_receipt_box(parent, x, y, w, h):
    box = put(QTextEdit(), parent, x, y, w, h)
    box.setReadOnly(True)
    box.setObjectName("receipt")
    return box


def fill(table, rows):
    table.setRowCount(0)
    for row in rows:
        r = table.rowCount()
        table.insertRow(r)
        for c, value in enumerate(row):
            table.setItem(r, c, QTableWidgetItem(str(value)))


def product_image(product, size):
    for name in (product.code, "kape_icon"):
        pixmap = QPixmap(os.path.join(ASSETS, name + ".png"))
        if not pixmap.isNull():
            return pixmap.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio,
                                 Qt.TransformationMode.SmoothTransformation)
    pixmap = QPixmap(size, size)
    pixmap.fill(QColor(PLACEHOLDER_COLORS[sum(map(ord, product.code)) % len(PLACEHOLDER_COLORS)]))
    painter = QPainter(pixmap)
    painter.setPen(QColor("#FAF5EE"))
    painter.setFont(QFont("Segoe UI", max(size // 3, 8), QFont.Weight.Bold))
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, product.name[:1])
    painter.end()
    return pixmap


def fill_products(table, products):
    table.setRowCount(0)
    for product in products:
        r = table.rowCount()
        table.insertRow(r)
        picture = QTableWidgetItem("")
        picture.setIcon(QIcon(product_image(product, 52)))
        cells = [picture, QTableWidgetItem(product.name),
                 QTableWidgetItem(product.summary() if product.is_orderable()
                                  else "Currently unavailable"),
                 QTableWidgetItem(f"{product.price:.2f}")]
        for column, cell in enumerate(cells):
            if not product.is_orderable():
                cell.setFlags(Qt.ItemFlag.NoItemFlags)
                cell.setForeground(QColor("#A89B8C"))
            table.setItem(r, column, cell)


def ask(parent, title, text):
    buttons = QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
    return QMessageBox.question(parent, title, text, buttons) == QMessageBox.StandardButton.Yes