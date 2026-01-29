import sys
import sqlite3
import os
from PyQt6.QtWidgets import QApplication, QMainWindow, QTableWidgetItem, QDialog, QMessageBox
from main_ui import Ui_MainWindow
from addEditCoffeeForm_ui import Ui_AddEditForm

DB_PATH = os.path.join('release/data', 'coffee.sqlite')


class AddEditForm(QDialog, Ui_AddEditForm):
    def __init__(self, parent=None, coffee_data=None):
        super().__init__(parent)
        self.setupUi(self)
        self.coffee_data = coffee_data
        if self.coffee_data:
            self.nameEdit.setText(str(self.coffee_data[1]))
            self.roastEdit.setText(str(self.coffee_data[2]))
            self.typeEdit.setText(str(self.coffee_data[3]))
            self.tasteEdit.setText(str(self.coffee_data[4]))
            self.priceSpinBox.setValue(int(self.coffee_data[5]))
            self.volumeSpinBox.setValue(int(self.coffee_data[6]))
        self.saveButton.clicked.connect(self.accept)
        self.cancelButton.clicked.connect(self.reject)

    def get_data(self):
        return (
            self.nameEdit.text(), self.roastEdit.text(), self.typeEdit.text(),
            self.tasteEdit.text(), self.priceSpinBox.value(), self.volumeSpinBox.value()
        )


class CoffeeApp(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.load_data()
        self.addButton.clicked.connect(self.add_entry)
        self.editButton.clicked.connect(self.edit_entry)

    def load_data(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            res = conn.cursor().execute("SELECT * FROM coffee").fetchall()
            self.tableWidget.setRowCount(len(res))
            self.tableWidget.setColumnCount(7)
            self.tableWidget.setHorizontalHeaderLabels(["ID", "Сорт", "Обжарка", "Тип", "Вкус", "Цена", "Вес"])
            for i, row in enumerate(res):
                for j, val in enumerate(row):
                    self.tableWidget.setItem(i, j, QTableWidgetItem(str(val)))
            conn.close()
        except sqlite3.Error:
            pass

    def add_entry(self):
        dial = AddEditForm(self)
        if dial.exec() == QDialog.DialogCode.Accepted:
            with sqlite3.connect(DB_PATH) as conn:
                conn.cursor().execute(
                    "INSERT INTO coffee (name, roast_degree, type, taste_description, price, package_volume) VALUES (?,?,?,?,?,?)",
                    dial.get_data())
            self.load_data()

    def edit_entry(self):
        row = self.tableWidget.currentRow()
        if row == -1: return
        cid = self.tableWidget.item(row, 0).text()
        with sqlite3.connect(DB_PATH) as conn:
            data = conn.cursor().execute("SELECT * FROM coffee WHERE id=?", (cid,)).fetchone()
        dial = AddEditForm(self, data)
        if dial.exec() == QDialog.DialogCode.Accepted:
            with sqlite3.connect(DB_PATH) as conn:
                conn.cursor().execute(
                    "UPDATE coffee SET name=?, roast_degree=?, type=?, taste_description=?, price=?, package_volume=? WHERE id=?",
                    (*dial.get_data(), cid))
            self.load_data()


if (__name__ == '__main__'):
    app = QApplication(sys.argv)
    window = CoffeeApp()
    window.show()
    sys.exit(app.exec())
