from PyQt5 import QtWidgets, QtSql, QtCore

class PaymentListWidget(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.initUI()
        self.loadPayments()

    def initUI(self):
        self.setStyleSheet("""
            QTableWidget {
                font-size: 17px;
            }
            QPushButton {
                font-size: 17px;
                font-weight: bold;
                padding: 10px 16px;
                border-radius: 5px;
            }
            QHeaderView::section {
                font-size: 17px;
                font-weight: bold;
                padding: 5px;
            }
        """)
        layout = QtWidgets.QVBoxLayout()

        self.payment_table = QtWidgets.QTableWidget(0, 4) 
        self.payment_table.setHorizontalHeaderLabels([
            "Mã phiếu thu", "Mã khách hàng", "Số tiền thu", "Ngày lập phiếu"
        ])
        
        self.payment_table.setColumnWidth(0, 200)
        self.payment_table.setColumnWidth(1, 200)
        self.payment_table.setColumnWidth(2, 200)
        self.payment_table.setColumnWidth(3, 200)

        layout.addWidget(self.payment_table)

        button_layout = QtWidgets.QHBoxLayout()
        self.edit_button = QtWidgets.QPushButton("Sửa phiếu thu")
        self.edit_button.clicked.connect(self.editSelectedPayment)
        self.edit_button.setStyleSheet("background-color: #008CBA; color: white;")
        button_layout.addWidget(self.edit_button)

        self.delete_button = QtWidgets.QPushButton("Xóa phiếu thu")
        self.delete_button.clicked.connect(self.deleteSelectedPayment)
        self.delete_button.setStyleSheet("background-color: #f44336; color: white;")
        button_layout.addWidget(self.delete_button)

        layout.addLayout(button_layout)

        self.setLayout(layout)

    def loadPayments(self):
        self.payment_table.setRowCount(0)
        query = QtSql.QSqlQuery()
        
        query.prepare("SELECT MAPHIEUTHU, MAKHACHHANG, SOTIENTHU, NGAYLAPPHIEU FROM PHIEUTHUTIEN ORDER BY NGAYLAPPHIEU DESC, MAPHIEUTHU DESC")

        if not query.exec_():
            print("Lỗi khi tải dữ liệu phiếu thu: ", query.lastError().text())
            QtWidgets.QMessageBox.warning(self, "Lỗi tải dữ liệu", f"Không thể tải dữ liệu phiếu thu.\nLỗi: {query.lastError().text()}")
            return

        while query.next():
            row_position = self.payment_table.rowCount()
            self.payment_table.insertRow(row_position)
            self.payment_table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(query.value(0))))
            self.payment_table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(str(query.value(1)))) 
            self.payment_table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(f"{query.value(2):,.0f} VNĐ")) 
            
            
            ngay = query.value(3)
            ngay_str = ""
            if hasattr(ngay, 'toString'):
                ngay_str = ngay.toString("dd/MM/yyyy")
            elif hasattr(ngay, 'strftime'):
                ngay_str = ngay.strftime("%d/%m/%Y")
            elif isinstance(ngay, str):
                ngay_str = ngay[:10] 
            else:
                ngay_str = str(ngay)
            
            self.payment_table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(ngay_str))

    def deleteSelectedPayment(self):
        selected_row = self.payment_table.currentRow()
        if selected_row < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn một phiếu thu để xóa!")
            return

        maphieuthu = self.payment_table.item(selected_row, 0).text()

        reply = QtWidgets.QMessageBox.question(self, "Xác nhận xóa", 
                                            f"Bạn có chắc chắn muốn xóa phiếu thu có mã {maphieuthu} không?",
                                            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)
        
        if reply == QtWidgets.QMessageBox.Yes:
            query = QtSql.QSqlQuery()
            query.prepare("DELETE FROM PHIEUTHUTIEN WHERE MAPHIEUTHU = ?")
            query.addBindValue(maphieuthu)

            if query.exec_():
                QtWidgets.QMessageBox.information(self, "Thành công", "Đã xóa phiếu thu thành công!")
                self.loadPayments() # Reload the table
            else:
                QtWidgets.QMessageBox.warning(self, "Lỗi", f"Không thể xóa phiếu thu.\nLỗi: {query.lastError().text()}")

    def editSelectedPayment(self):
        selected_row = self.payment_table.currentRow()
        if selected_row < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn một phiếu thu để sửa!")
            return

        maphieuthu = self.payment_table.item(selected_row, 0).text()
        makachhang = self.payment_table.item(selected_row, 1).text() 

        from Phieu_thu_tien import CreateReceipt
        
        receipt_dialog = CreateReceipt(self, maphieuthu=maphieuthu, is_edit_mode=True, maKhachHang=makachhang)
        if receipt_dialog.exec_() == QtWidgets.QDialog.Accepted:
            self.loadPayments() 

 