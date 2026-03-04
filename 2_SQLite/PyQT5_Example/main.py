from PyQt5.QtWidgets import QMainWindow, QApplication, QRadioButton, QTableWidgetItem
from PyQt5.QtGui import QColor
from PyQt5 import QtCore, QtGui, QtWidgets
import sys
from interface2 import Ui_MainWindow
from database import *


class Main(QMainWindow):
    def __init__(self):
        super(Main, self).__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.radiobuttons = []
        self.temp_matr = []
        self.database = Database()
        self.ui.action.triggered.connect(self.change_table)
        self.ui.action_2.triggered.connect(self.close)
        self.ui.action_4.triggered.connect(self.change_table2)
        self.ui.action_3.triggered.connect(self.change_table3)
        self.ui.pushButton.clicked.connect(self.fill_table)
        self.ui.pushButton_2.clicked.connect(self.insert)
        self.ui.pushButton_3.clicked.connect(self.delete)
        self.ui.update.clicked.connect(self.update)

        self.db = 0        
        self.database.current_table = self.database.tables[0]
        
        self.radio_in_window()
        self.fill_table()
    def closeEvent(self, e):
        msg = QtWidgets.QMessageBox()
        msg.setStandardButtons(QtWidgets.QMessageBox.Yes| QtWidgets.QMessageBox.No)
        msg.setText("Вы действительно хотите выйти?")
        msg.setWindowTitle("Выход")
        buttonY = msg.button(QtWidgets.QMessageBox.Yes)
        buttonY.setText('Да')
        buttonN = msg.button(QtWidgets.QMessageBox.No)
        buttonN.setText('Нет')
        msg.exec_()
        if msg.clickedButton() == buttonY:
            e.accept()
        else:
            e.ignore()
    def radio_in_window(self):
        for radio in self.radiobuttons:
            radio.deleteLater()
        
        self.radiobuttons = [
            QRadioButton(self.ui.frame, text=name)
            for name in self.database.fields[self.database.current_table] + ["Выбрать всё"]
        ]

        self.radiobuttons[-1].setChecked(True)

        for radio in self.radiobuttons:
            radio.clicked.connect(self.fill_table)

        
        self.ui.tableWidget.setHorizontalHeaderLabels(
            self.database.fields[self.database.current_table]
        )

        
        for radio in self.radiobuttons:
            self.ui.verticalLayout.addWidget(radio)

    def update(self):
        t = self.ui.tableWidget
        for i in range(t.rowCount()):
            row = []
            row_accept = []
            right = self.database.fields_type[self.database.current_table]
            try:
                error_row = False
                for j in range(t.columnCount()):
                    value = t.item(i, j).text()
                    row_accept.append(value)
                    value, error = right[j](value)
                    if error:
                        error_row = True
                        t.item(i, j).setBackground(QColor("red"))
                        return
                    else:
                        t.item(i, j).setBackground(QColor("white"))
                    row.append(value)
                if not error_row:
                    index_primary = self.database.get_index_primary_key()
                    tmp_row = row_accept[:]
                    tmp_row[index_primary] = '-'
                    for r in self.temp_matr:
                        tr = list(r[:])
                        tr[index_primary] = '-'
                        tr = [str(elem) for elem in tr]
                        if tmp_row == tr:
                            self.database.delete([r[index_primary]])
                            break

                    self.database.insert(", ".join(row))
            except Exception as e: pass
        self.fill_table()
 
    def delete(self):
        t = self.ui.tableWidget
        items = t.selectedItems()
        wheres = []
        for item in items:
            wheres.append(
                t.item(
                    item.row(),
                    self.database.get_index_primary_key()
                ).text()
            )
        self.database.delete(wheres)
        self.fill_table()
        
    def fill_table(self):
        global t
        find = self.ui.lineEdit.text()
        where = -1
        for i in range(len(self.radiobuttons)):
            if self.radiobuttons[i].isChecked():
                where = i
        if where == len(self.radiobuttons)-1:
            where = -1
        
        matr = self.database.get()
        if where == -1:
            result = matr
        else:
            result = []
            for row in matr:
                if str(row[where]) == find:
                    result.append(row)
        self.temp_matr = result[:]
        t = self.ui.tableWidget
        print(result)
        if len(result) != 0:
            t.setRowCount(len(result))
            for i in range(len(result)):
                for j in range(len(result[i])):
                    item = QTableWidgetItem(str(result[i][j]))
                    t.setItem(i, j, item)
        else:
            t.clear()
        t.setColumnCount(len(self.database.fields[self.database.current_table])+2)
        
        t.setHorizontalHeaderLabels(
            self.database.fields[self.database.current_table]
        )
        t.setColumnCount(len(self.database.fields[self.database.current_table]))

    def change_table(self):
        t.setColumnCount(len(self.database.fields[self.database.current_table])+2)
        self.db = 0
        self.database.current_table = self.database.tables[self.db]
        self.radio_in_window()
        self.fill_table()
    def change_table2(self):
        t.setColumnCount(len(self.database.fields[self.database.current_table])+2)
        self.db = 1
        self.database.current_table = self.database.tables[self.db]
        self.radio_in_window()
        self.fill_table()
    def change_table3(self):
        t.setColumnCount(len(self.database.fields[self.database.current_table])+2)
        self.db = 2
        self.database.current_table = self.database.tables[self.db]
        self.radio_in_window()
        self.fill_table()
    def insert(self):
        t = self.ui.tableWidget
        self.update()
        t.setRowCount(t.rowCount()+1)


if __name__ == "__main__":
    app = QApplication([])
    window = Main()
    window.show()
    sys.exit(app.exec())
