from PyQt5 import QtWidgets, QtCore, QtSql
from PyQt5.QtCore import Qt

class ManufacturerManagementDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Quản lý Nhà sản xuất")
        self.resize(800, 600)
        self.initUI()
        self.loadManufacturerList()

    def initUI(self):
        main_layout = QtWidgets.QVBoxLayout()

        
        manufacturer_group = QtWidgets.QGroupBox("Quản lý nhà sản xuất")
        manufacturer_layout = QtWidgets.QVBoxLayout()

        
        input_layout = QtWidgets.QFormLayout()
        self.manufacturer_name = QtWidgets.QLineEdit()
        self.manufacturer_address = QtWidgets.QLineEdit()
        self.manufacturer_phone = QtWidgets.QLineEdit()
        self.manufacturer_email = QtWidgets.QLineEdit()

        input_layout.addRow("Tên nhà sản xuất:", self.manufacturer_name)
        input_layout.addRow("Địa chỉ:", self.manufacturer_address)
        input_layout.addRow("Số điện thoại:", self.manufacturer_phone)
        input_layout.addRow("Email:", self.manufacturer_email)

        
        self.add_manufacturer_button = QtWidgets.QPushButton("Thêm nhà sản xuất")
        self.add_manufacturer_button.clicked.connect(self.addManufacturer)
        self.add_manufacturer_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 5px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        manufacturer_layout.addLayout(input_layout)
        manufacturer_layout.addWidget(self.add_manufacturer_button)

        
        self.manufacturer_list_label = QtWidgets.QLabel("Danh sách nhà sản xuất")
        font = self.manufacturer_list_label.font()
        font.setBold(True)
        self.manufacturer_list_label.setFont(font)
        
        self.manufacturer_list = QtWidgets.QTableWidget(0, 5)
        self.manufacturer_list.setHorizontalHeaderLabels(["Mã", "Tên", "Địa chỉ", "Số điện thoại", "Email"])
        self.manufacturer_list.setColumnWidth(0, 50)
        self.manufacturer_list.setColumnWidth(1, 150)
        self.manufacturer_list.setColumnWidth(2, 200)
        self.manufacturer_list.setColumnWidth(3, 120)
        self.manufacturer_list.setColumnWidth(4, 150)
        self.manufacturer_list.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows) 
        self.manufacturer_list.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers) 

        
        buttons_layout = QtWidgets.QHBoxLayout()
        self.edit_manufacturer_button = QtWidgets.QPushButton("Sửa nhà sản xuất")
        self.edit_manufacturer_button.clicked.connect(self.editManufacturer)
        self.edit_manufacturer_button.setStyleSheet("""
            QPushButton {
                background-color: #008CBA;
                color: white;
                padding: 5px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #007bb5;
            }
        """)
        buttons_layout.addWidget(self.edit_manufacturer_button)

        self.delete_manufacturer_button = QtWidgets.QPushButton("Xóa nhà sản xuất")
        self.delete_manufacturer_button.clicked.connect(self.deleteManufacturer)
        self.delete_manufacturer_button.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                padding: 5px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        buttons_layout.addWidget(self.delete_manufacturer_button)

        manufacturer_layout.addWidget(self.manufacturer_list_label)
        manufacturer_layout.addWidget(self.manufacturer_list)
        manufacturer_layout.addLayout(buttons_layout)
        manufacturer_group.setLayout(manufacturer_layout)
        main_layout.addWidget(manufacturer_group)
        main_layout.addStretch()

        self.setLayout(main_layout)

    def addManufacturer(self):
        name = self.manufacturer_name.text().strip()
        address = self.manufacturer_address.text().strip()
        phone = self.manufacturer_phone.text().strip()
        email = self.manufacturer_email.text().strip()

        if not name:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng nhập tên nhà sản xuất!")
            return

        query = QtSql.QSqlQuery()
        query.prepare("SELECT MANHASANXUAT FROM NHASANXUAT WHERE TENNHASANXUAT = ?")
        query.addBindValue(name)
        query.exec_()
        if query.next():
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Nhà sản xuất đã tồn tại!")
            return

        query2 = QtSql.QSqlQuery()
        query2.exec_("SELECT ISNULL(MAX(MANHASANXUAT), 0) + 1 FROM NHASANXUAT")
        query2.next()
        manhasanxuat = query2.value(0)

        query3 = QtSql.QSqlQuery()
        query3.prepare("""
            INSERT INTO NHASANXUAT (MANHASANXUAT, TENNHASANXUAT, DIACHI, SODIENTHOAI, EMAIL)
            VALUES (?, ?, ?, ?, ?)
        """)
        query3.addBindValue(manhasanxuat)
        query3.addBindValue(name)
        query3.addBindValue(address)
        query3.addBindValue(phone)
        query3.addBindValue(email)

        if query3.exec_():
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã thêm nhà sản xuất mới!")
            self.clearManufacturerForm()
            self.loadManufacturerList()
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể thêm nhà sản xuất!")

    def loadManufacturerList(self):
        self.manufacturer_list.setRowCount(0)
        
        
        self.manufacturer_list.clearContents()
        
        query = QtSql.QSqlQuery()
        if not query.exec_("""
            SELECT MANHASANXUAT, TENNHASANXUAT, DIACHI, SODIENTHOAI, EMAIL 
            FROM NHASANXUAT 
            ORDER BY TENNHASANXUAT
        """):
            QtWidgets.QMessageBox.warning(self, "Lỗi", f"Không thể tải danh sách nhà sản xuất: {query.lastError().text()}")
            return
        
        
        added_manufacturers = set()
        row_count = 0
        
        while query.next():
            manhasanxuat = query.value(0)
            ten_nhasanxuat = query.value(1)
            dia_chi = query.value(2) if query.value(2) else ""
            so_dienthoai = query.value(3) if query.value(3) else ""
            email = query.value(4) if query.value(4) else ""
            
            
            if manhasanxuat in added_manufacturers:
                print(f"Warning: Duplicate MANHASANXUAT found: {manhasanxuat} - {ten_nhasanxuat}")
                continue
                
            added_manufacturers.add(manhasanxuat)
            
            
            self.manufacturer_list.insertRow(row_count)
            
            
            
            id_item = QtWidgets.QTableWidgetItem(str(manhasanxuat))
            self.manufacturer_list.setItem(row_count, 0, id_item)
            
            
            name_item = QtWidgets.QTableWidgetItem(ten_nhasanxuat)
            self.manufacturer_list.setItem(row_count, 1, name_item)
            
            
            self.manufacturer_list.setItem(row_count, 2, QtWidgets.QTableWidgetItem(dia_chi))
            
            
            self.manufacturer_list.setItem(row_count, 3, QtWidgets.QTableWidgetItem(so_dienthoai))
            
            
            self.manufacturer_list.setItem(row_count, 4, QtWidgets.QTableWidgetItem(email))
            
           
            self.manufacturer_list.item(row_count, 1).setData(Qt.UserRole, manhasanxuat)
            
            row_count += 1
        
        print(f"Loaded {row_count} manufacturers from database")

    def editManufacturer(self):
        selected_items = self.manufacturer_list.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn nhà sản xuất để sửa!")
            return
        
        selected_row = selected_items[0].row()
        
        current_manhasanxuat = self.manufacturer_list.item(selected_row, 1).data(Qt.UserRole)
        current_name = self.manufacturer_list.item(selected_row, 1).text()
        current_address = self.manufacturer_list.item(selected_row, 2).text()
        current_phone = self.manufacturer_list.item(selected_row, 3).text()
        current_email = self.manufacturer_list.item(selected_row, 4).text()

        edit_dialog = QtWidgets.QDialog(self)
        edit_dialog.setWindowTitle("Sửa nhà sản xuất")
        edit_layout = QtWidgets.QFormLayout()

        name_edit = QtWidgets.QLineEdit(current_name)
        address_edit = QtWidgets.QLineEdit(current_address)
        phone_edit = QtWidgets.QLineEdit(current_phone)
        email_edit = QtWidgets.QLineEdit(current_email)

        edit_layout.addRow("Tên nhà sản xuất:", name_edit)
        edit_layout.addRow("Địa chỉ:", address_edit)
        edit_layout.addRow("Số điện thoại:", phone_edit)
        edit_layout.addRow("Email:", email_edit)

        save_button = QtWidgets.QPushButton("Lưu")
        save_button.clicked.connect(lambda: self.saveEditedManufacturer(
            edit_dialog, current_manhasanxuat, name_edit.text().strip(),
            address_edit.text().strip(), phone_edit.text().strip(), email_edit.text().strip()))
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 5px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        edit_layout.addWidget(save_button)

        edit_dialog.setLayout(edit_layout)
        edit_dialog.exec_()

    def saveEditedManufacturer(self, dialog, manhasanxuat, new_name, new_address, new_phone, new_email):
        if not new_name:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên nhà sản xuất không được để trống!")
            return

        query_check = QtSql.QSqlQuery()
        query_check.prepare("SELECT MANHASANXUAT FROM NHASANXUAT WHERE TENNHASANXUAT = ? AND MANHASANXUAT != ?")
        query_check.addBindValue(new_name)
        query_check.addBindValue(manhasanxuat)
        query_check.exec_()
        if query_check.next():
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên nhà sản xuất này đã tồn tại!")
            return

        query = QtSql.QSqlQuery()
        query.prepare("""
            UPDATE NHASANXUAT 
            SET TENNHASANXUAT = ?, DIACHI = ?, SODIENTHOAI = ?, EMAIL = ?
            WHERE MANHASANXUAT = ?
        """)
        query.addBindValue(new_name)
        query.addBindValue(new_address)
        query.addBindValue(new_phone)
        query.addBindValue(new_email)
        query.addBindValue(manhasanxuat)

        if query.exec_():
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã cập nhật nhà sản xuất!")
            self.loadManufacturerList()
            dialog.accept()
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể cập nhật nhà sản xuất!")

    def deleteManufacturer(self):
        selected_items = self.manufacturer_list.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn nhà sản xuất để xóa!")
            return

        selected_row = selected_items[0].row()
        manufacturer_name = self.manufacturer_list.item(selected_row, 1).text()
        
        manhasanxuat = self.manufacturer_list.item(selected_row, 1).data(Qt.UserRole)

        query_check = QtSql.QSqlQuery()
        query_check.prepare("SELECT COUNT(*) FROM PHUTUNG WHERE MANHASANXUAT = ?")
        query_check.addBindValue(manhasanxuat)
        query_check.exec_()
        if query_check.next() and query_check.value(0) > 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", f"HÃY XÓA HOẶC SỬA PHỤ TÙNG CÓ LIÊN QUAN ĐÉN NHÀ SẢN XUẤT \'{manufacturer_name}\' TRƯỚC.")
            return

        reply = QtWidgets.QMessageBox.question(
            self,
            "Xác nhận xóa",
            f"Bạn có chắc muốn xóa nhà sản xuất \'{manufacturer_name}\'?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        )

        if reply == QtWidgets.QMessageBox.Yes:
            query = QtSql.QSqlQuery()
            query.prepare("DELETE FROM NHASANXUAT WHERE MANHASANXUAT = ?")
            query.addBindValue(manhasanxuat)
            
            if query.exec_():
                QtWidgets.QMessageBox.information(self, "Thành công", "Đã xóa nhà sản xuất!")
                self.loadManufacturerList()
            else:
                QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể xóa nhà sản xuất!")

    def clearManufacturerForm(self):
        self.manufacturer_name.clear()
        self.manufacturer_address.clear()
        self.manufacturer_phone.clear()
        self.manufacturer_email.clear() 