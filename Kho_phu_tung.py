from PyQt5 import QtWidgets, QtCore, QtSql
from PyQt5.QtCore import Qt

class SparePartsInventory(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.initUI()
      

    def initUI(self):
       
        self.setStyleSheet("""
            QWidget {
                font-size: 16px;
            }
            QPushButton {
                padding: 10px;
                font-size: 16px;
                border-radius: 5px;
            }
            QTableWidget {
                font-size: 14px;
                padding: 5px;
            }
            QHeaderView::section {
                font-size: 14px;
                font-weight: bold;
                padding: 5px;
                background-color: #f0f0f0;
            }
            QLabel, QLineEdit, QComboBox, QDialogButtonBox {
                padding: 5px;
                font-size: 16px;
            }
        """)
        layout = QtWidgets.QVBoxLayout()

        
        self.table = QtWidgets.QTableWidget(0, 5)  
        self.table.setHorizontalHeaderLabels([
            "Mã phụ tùng", "Tên phụ tùng", "Số lượng", "Nhà sản xuất", "Giá bán"
        ])
        self.table.setColumnWidth(0, 150)  # Mã phụ tùng
        self.table.setColumnWidth(1, 300)  # Tên phụ tùng
        self.table.setColumnWidth(2, 150)  # Số lượng
        self.table.setColumnWidth(3, 300)  # Nhà sản xuất
        self.table.setColumnWidth(4, 200)  # Giá bán
        layout.addWidget(self.table)

        
        button_layout = QtWidgets.QHBoxLayout()

        
        add_part_button = QtWidgets.QPushButton("Thêm phụ tùng")
        add_part_button.clicked.connect(self.showAddPartDialog)
        add_part_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        button_layout.addWidget(add_part_button)

      
        delete_part_button = QtWidgets.QPushButton("Xóa phụ tùng")
        delete_part_button.clicked.connect(self.deleteSparePart)
        delete_part_button.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        button_layout.addWidget(delete_part_button)

        layout.addLayout(button_layout)
        self.setLayout(layout)

    def showAddPartDialog(self):
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("Thêm phụ tùng mới")
        dialog.setMinimumWidth(500)
        
        
        dialog.setStyleSheet("""
            QDialog {
                font-size: 16px;
            }
            QPushButton {
                padding: 10px;
                font-size: 16px;
                border-radius: 5px;
            }
            QLabel, QLineEdit, QComboBox {
                padding: 5px;
                font-size: 16px;
            }
        """)

        layout = QtWidgets.QFormLayout()

       
        self.part_name = QtWidgets.QLineEdit()
        self.manufacturer = QtWidgets.QComboBox()
        self.loadManufacturers()

        layout.addRow("Tên phụ tùng:", self.part_name)
        layout.addRow("Nhà sản xuất:", self.manufacturer)

        
        button_box = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel
        )
        button_box.accepted.connect(lambda: self.addSparePart(dialog))
        button_box.rejected.connect(dialog.reject)
        layout.addWidget(button_box)

       
        button_box.button(QtWidgets.QDialogButtonBox.Ok).setStyleSheet("QPushButton { background-color: #4CAF50; color: white; } QPushButton:hover { background-color: #45a049; }") # Green
        button_box.button(QtWidgets.QDialogButtonBox.Cancel).setStyleSheet("QPushButton { background-color: #f0f0f0; color: black; } QPushButton:hover { background-color: #dcdcdc; }") # Light Grey

        dialog.setLayout(layout)
        dialog.exec_()

    def loadManufacturers(self):
        self.manufacturer.clear()
        query = QtSql.QSqlQuery("SELECT MANHASANXUAT, TENNHASANXUAT FROM NHASANXUAT ORDER BY TENNHASANXUAT")
        while query.next():
            self.manufacturer.addItem(query.value(1), query.value(0))  

    def addSparePart(self, dialog):
        part_name = self.part_name.text().strip()
        manufacturer_id = self.manufacturer.currentData()
        quantity = 0  
        initial_price = 0  

        if not part_name:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng nhập tên phụ tùng!")
            return

        
        query = QtSql.QSqlQuery()
        query.exec_("SELECT ISNULL(MAX(MAPHUTUNG), 0) + 1 FROM PHUTUNG")
        query.next()
        part_id = query.value(0)

        
        query2 = QtSql.QSqlQuery()
        query2.prepare("""
            INSERT INTO PHUTUNG (MAPHUTUNG, TENPHUTUNG, SOLUONG, MANHASANXUAT, GIABAN)
            VALUES (?, ?, ?, ?, ?)
        """)
        query2.addBindValue(part_id)
        query2.addBindValue(part_name)
        query2.addBindValue(quantity)
        query2.addBindValue(manufacturer_id)
        query2.addBindValue(initial_price)

        if query2.exec_():
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã thêm phụ tùng mới!")
            self.loadSparePartsList()
            dialog.accept()
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể thêm phụ tùng!")

    def deleteSparePart(self):
        selected_items = self.table.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn phụ tùng để xóa!")
            return

        
        row = selected_items[0].row()
        part_id = self.table.item(row, 0).text()
        part_name = self.table.item(row, 1).text()

        
        query_check_import = QtSql.QSqlQuery()
        query_check_import.prepare("SELECT COUNT(*) FROM CHITIETPHIEUNHAP WHERE MAPHUTUNG = ?")
        query_check_import.addBindValue(part_id)
        query_check_import.exec_()

        if query_check_import.next() and query_check_import.value(0) > 0:
            QtWidgets.QMessageBox.warning(
                self,
                "Lỗi",
                "HÃY SỬA PHIẾU NHẬP HOẶC XÓA PHIẾU NHẬP CÓ PHỤ TÙNG NÀY TRƯỚC"
            )
            return

        
        query_check = QtSql.QSqlQuery()
        query_check.prepare("""
            SELECT COUNT(*) FROM CHITIETPHIEUSUACHUA 
            WHERE MAPHUTUNG = ?
        """)
        query_check.addBindValue(part_id)
        query_check.exec_()
        
        if query_check.next() and query_check.value(0) > 0:
            QtWidgets.QMessageBox.warning(
                self, 
                "Lỗi", 
                f"Không thể xóa phụ tùng '{part_name}' vì đang được sử dụng trong phiếu sửa chữa!"
            )
            return

        
        reply = QtWidgets.QMessageBox.question(
            self,
            "Xác nhận xóa",
            f"Bạn có chắc muốn xóa phụ tùng '{part_name}'?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        )

        if reply == QtWidgets.QMessageBox.Yes:
            
            query = QtSql.QSqlQuery()
            query.prepare("DELETE FROM PHUTUNG WHERE MAPHUTUNG = ?")
            query.addBindValue(part_id)
            
            if query.exec_():
                QtWidgets.QMessageBox.information(self, "Thành công", "Đã xóa phụ tùng!")
                self.loadSparePartsList()
            else:
                QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể xóa phụ tùng!")

    def loadSparePartsList(self):
        self.table.setRowCount(0)
        query = QtSql.QSqlQuery("""
            SELECT p.MAPHUTUNG, p.TENPHUTUNG, p.SOLUONG, ns.TENNHASANXUAT, p.GIABAN
            FROM PHUTUNG p
            JOIN NHASANXUAT ns ON p.MANHASANXUAT = ns.MANHASANXUAT
            ORDER BY p.TENPHUTUNG
        """)
        while query.next():
            row_position = self.table.rowCount()
            self.table.insertRow(row_position)
            self.table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(query.value(0))))
            self.table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(query.value(1)))
            self.table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(str(query.value(2))))
            self.table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(query.value(3)))
            
            price = query.value(4)
            price_str = f"{price:,.0f} VNĐ" if price else "0 VNĐ"
            self.table.setItem(row_position, 4, QtWidgets.QTableWidgetItem(price_str))

    def connectToImportTicket(self, import_ticket_dialog):
        
        import_ticket_dialog.importTicketDeleted.connect(self.loadSparePartsList)

    def initialize_data(self):
        
        self.loadSparePartsList() 