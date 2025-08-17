from PyQt5 import QtWidgets, QtCore, QtSql
from PyQt5.QtCore import Qt

class LaborCostManagementDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Quản lý Tiền công")
        self.resize(700, 500)
        self.initUI()
        self.loadLaborCostList()

    def initUI(self):
        
        self.setStyleSheet("""
            QDialog {
                font-size: 16px;
            }
            QPushButton {
                padding: 10px;
                font-size: 16px;
                border-radius: 5px;
            }
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
            }
            QLabel, QLineEdit, QDoubleSpinBox, QTableWidget {
                padding: 5px;
                font-size: 16px;
            }
            QTableWidget {
                font-size: 14px;
            }
            QHeaderView::section {
                font-size: 14px;
                font-weight: bold;
                padding: 5px;
                background-color: #f0f0f0;
            }
        """)
        main_layout = QtWidgets.QVBoxLayout()

        
        labor_group = QtWidgets.QGroupBox("Quản lý tiền công")
        labor_layout = QtWidgets.QVBoxLayout()

        
        labor_input_layout = QtWidgets.QFormLayout()
        self.labor_name = QtWidgets.QLineEdit()
        self.labor_price = QtWidgets.QDoubleSpinBox()
        self.labor_price.setMaximum(100000000)
        self.labor_note = QtWidgets.QLineEdit()
        labor_input_layout.addRow("Tên tiền công:", self.labor_name)
        labor_input_layout.addRow("Giá tiền công:", self.labor_price)
        labor_input_layout.addRow("Ghi chú:", self.labor_note)

        
        self.add_labor_button = QtWidgets.QPushButton("Thêm tiền công")
        self.add_labor_button.clicked.connect(self.addLaborCost)
        self.add_labor_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        labor_layout.addLayout(labor_input_layout)
        labor_layout.addWidget(self.add_labor_button)

        
        self.labor_list_label = QtWidgets.QLabel("Danh sách tiền công")
        font = self.labor_list_label.font()
        font.setBold(True)
        self.labor_list_label.setFont(font)
        self.labor_list = QtWidgets.QTableWidget(0, 4)
        self.labor_list.setHorizontalHeaderLabels(["Mã", "Tên", "Giá", "Ghi chú"])
        self.labor_list.setColumnWidth(0, 80)
        self.labor_list.setColumnWidth(1, 250)
        self.labor_list.setColumnWidth(2, 150)
        self.labor_list.setColumnWidth(3, 250)
        self.labor_list.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows) # Select entire row
        self.labor_list.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers) # Make table read-only for direct editing

        
        buttons_layout = QtWidgets.QHBoxLayout()
        self.edit_labor_button = QtWidgets.QPushButton("Sửa tiền công")
        self.edit_labor_button.clicked.connect(self.editLaborCost)
        self.edit_labor_button.setStyleSheet("""
            QPushButton {
                background-color: #008CBA;
                color: white;
            }
            QPushButton:hover {
                background-color: #007bb5;
            }
        """)
        buttons_layout.addWidget(self.edit_labor_button)

        self.delete_labor_button = QtWidgets.QPushButton("Xóa tiền công")
        self.delete_labor_button.clicked.connect(self.deleteLaborCost)
        self.delete_labor_button.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        buttons_layout.addWidget(self.delete_labor_button)

        labor_layout.addWidget(self.labor_list_label)
        labor_layout.addWidget(self.labor_list)
        labor_layout.addLayout(buttons_layout)
        labor_group.setLayout(labor_layout)
        main_layout.addWidget(labor_group)
        main_layout.addStretch()

        self.setLayout(main_layout)

    def addLaborCost(self):
        name = self.labor_name.text().strip()
        price = self.labor_price.value()
        note = self.labor_note.text().strip()
        if not name:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng nhập tên tiền công!")
            return
        query = QtSql.QSqlQuery()
        query.prepare("SELECT MATIENCONG FROM TIENCONG WHERE TENTIENCONG = ?")
        query.addBindValue(name)
        query.exec_()
        if query.next():
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên tiền công đã tồn tại!")
            return
        
        query2 = QtSql.QSqlQuery()
        query2.exec_("SELECT ISNULL(MAX(MATIENCONG), 0) + 1 FROM TIENCONG")
        query2.next()
        matiencong = query2.value(0)
        query3 = QtSql.QSqlQuery()
        query3.prepare("INSERT INTO TIENCONG (MATIENCONG, TENTIENCONG, GIATIEN, GHICHU) VALUES (?, ?, ?, ?)")
        query3.addBindValue(matiencong)
        query3.addBindValue(name)
        query3.addBindValue(price)
        query3.addBindValue(note)
        if query3.exec_():
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã thêm tiền công!")
            self.labor_name.clear()
            self.labor_price.setValue(0)
            self.labor_note.clear()
            self.loadLaborCostList()
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể thêm tiền công!")

    def loadLaborCostList(self):
        self.labor_list.setRowCount(0)
        query = QtSql.QSqlQuery("SELECT MATIENCONG, TENTIENCONG, GIATIEN, GHICHU FROM TIENCONG ORDER BY MATIENCONG")
        while query.next():
            row = self.labor_list.rowCount()
            self.labor_list.insertRow(row)
            self.labor_list.setItem(row, 0, QtWidgets.QTableWidgetItem(str(query.value(0)))) # Mã
            self.labor_list.setItem(row, 1, QtWidgets.QTableWidgetItem(str(query.value(1)))) # Tên
            self.labor_list.setItem(row, 2, QtWidgets.QTableWidgetItem(f"{query.value(2):,.0f}")) # Giá
            self.labor_list.setItem(row, 3, QtWidgets.QTableWidgetItem(str(query.value(3)))) # Ghi chú
            # Store MATIENCONG in UserRole for editing/deleting
            self.labor_list.item(row, 0).setData(Qt.UserRole, query.value(0))

    def editLaborCost(self):
        selected = self.labor_list.currentRow()
        if selected < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn tiền công để sửa!")
            return
        
        current_matiencong = self.labor_list.item(selected, 0).data(Qt.UserRole)
        current_name = self.labor_list.item(selected, 1).text()
        current_price = float(self.labor_list.item(selected, 2).text().replace(',', ''))
        current_note = self.labor_list.item(selected, 3).text()

        edit_dialog = QtWidgets.QDialog(self)
        edit_dialog.setWindowTitle("Sửa tiền công")
        edit_dialog.setMinimumWidth(500)
        
        
        edit_dialog.setStyleSheet("""
            QDialog { font-size: 16px; }
            QLineEdit, QDoubleSpinBox { padding: 5px; font-size: 16px; }
            QPushButton { padding: 10px; font-size: 16px; border-radius: 5px; }
        """)

        edit_layout = QtWidgets.QFormLayout()

        name_edit = QtWidgets.QLineEdit(current_name)
        price_edit = QtWidgets.QDoubleSpinBox()
        price_edit.setMaximum(100000000)
        price_edit.setValue(current_price)
        note_edit = QtWidgets.QLineEdit(current_note)

        edit_layout.addRow("Tên tiền công:", name_edit)
        edit_layout.addRow("Giá tiền công:", price_edit)
        edit_layout.addRow("Ghi chú:", note_edit)

        save_button = QtWidgets.QPushButton("Lưu")
        save_button.clicked.connect(lambda: self.saveEditedLaborCost(
            edit_dialog, current_matiencong, name_edit.text().strip(),
            price_edit.value(), note_edit.text().strip()))
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        edit_layout.addWidget(save_button)

        edit_dialog.setLayout(edit_layout)
        edit_dialog.exec_()

    def saveEditedLaborCost(self, dialog, matiencong, new_name, new_price, new_note):
        if not new_name:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên tiền công không được để trống!")
            return

        query_check = QtSql.QSqlQuery()
        query_check.prepare("SELECT MATIENCONG FROM TIENCONG WHERE TENTIENCONG = ? AND MATIENCONG != ?")
        query_check.addBindValue(new_name)
        query_check.addBindValue(matiencong)
        query_check.exec_()
        if query_check.next():
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên tiền công này đã tồn tại!")
            return

        query = QtSql.QSqlQuery()
        query.prepare("UPDATE TIENCONG SET TENTIENCONG = ?, GIATIEN = ?, GHICHU = ? WHERE MATIENCONG = ?")
        query.addBindValue(new_name)
        query.addBindValue(new_price)
        query.addBindValue(new_note)
        query.addBindValue(matiencong)

        if query.exec_():
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã cập nhật tiền công!")
            self.loadLaborCostList()
            dialog.accept()
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể cập nhật tiền công!")

    def deleteLaborCost(self):
        selected = self.labor_list.currentRow()
        if selected < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn tiền công để xóa!")
            return
        
        matiencong = self.labor_list.item(selected, 0).data(Qt.UserRole)
        labor_name = self.labor_list.item(selected, 1).text()

        query_check = QtSql.QSqlQuery()
        query_check.prepare("SELECT COUNT(*) FROM CHITIETPHIEUSUACHUA WHERE MATIENCONG = ?")
        query_check.addBindValue(matiencong)
        query_check.exec_()
        if query_check.next() and query_check.value(0) > 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", f"Tiền công \'{labor_name}\' đang được sử dụng trong phiếu sửa chữa, không thể xóa!")
            return

        reply = QtWidgets.QMessageBox.question(self, "Xác nhận", f"Bạn có chắc muốn xóa tiền công \'{labor_name}\'?", QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)
        if reply == QtWidgets.QMessageBox.Yes:
            query = QtSql.QSqlQuery()
            query.prepare("DELETE FROM TIENCONG WHERE MATIENCONG = ?")
            query.addBindValue(matiencong)
            if query.exec_():
                QtWidgets.QMessageBox.information(self, "Thành công", "Đã xóa tiền công!")
                self.loadLaborCostList()
            else:
                QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể xóa tiền công!") 