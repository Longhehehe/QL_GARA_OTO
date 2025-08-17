from PyQt5 import QtWidgets, QtCore, QtSql
from PyQt5.QtSql import QSqlQuery
from Phieu_thu_tien import CreateReceipt

class CustomerReceiptsWidget(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent 
        self.initUI()
        self.loadCustomers()

    def initUI(self):
        self.setStyleSheet("""
            QGroupBox, QLabel, QRadioButton, QTableWidget {
                font-size: 17px;
            }
            QLineEdit {
                font-size: 17px;
                padding: 5px;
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

        
        search_layout = QtWidgets.QHBoxLayout()
        self.search_input = QtWidgets.QLineEdit()
        self.search_input.setPlaceholderText("Tìm kiếm theo tên khách hàng hoặc số điện thoại...")
        self.search_input.returnPressed.connect(self.performSearch) 
        search_layout.addWidget(self.search_input)
        
        self.search_button = QtWidgets.QPushButton("Tìm kiếm")
        self.search_button.clicked.connect(self.performSearch)
        self.search_button.setStyleSheet("background-color: #008CBA; color: white;")
        search_layout.addWidget(self.search_button)
        layout.addLayout(search_layout)

        
        self.customer_table = QtWidgets.QTableWidget(0, 5) 
        self.customer_table.setHorizontalHeaderLabels([
            "Mã khách hàng", "Tên khách hàng", "Địa chỉ", "Điện thoại", "Số tiền nợ"
        ])
        self.customer_table.setColumnWidth(0, 150)
        self.customer_table.setColumnWidth(1, 250)
        self.customer_table.setColumnWidth(2, 300)
        self.customer_table.setColumnWidth(3, 150)
        self.customer_table.setColumnWidth(4, 150)
        layout.addWidget(self.customer_table)

        
        self.create_receipt_button = QtWidgets.QPushButton("Lập phiếu thu tiền cho khách hàng đã chọn") 
        self.create_receipt_button.clicked.connect(self.createReceiptForCustomer)
        self.create_receipt_button.setStyleSheet("background-color: #008CBA; color: white;")
        layout.addWidget(self.create_receipt_button)

        # Add edit customer button
        self.edit_customer_button = QtWidgets.QPushButton("Sửa thông tin khách hàng")
        self.edit_customer_button.clicked.connect(self.editCustomer)
        self.edit_customer_button.setStyleSheet("background-color: #008CBA; color: white;")
        layout.addWidget(self.edit_customer_button)

        # Add delete customer button
        self.delete_customer_button = QtWidgets.QPushButton("Xóa khách hàng")
        self.delete_customer_button.clicked.connect(self.deleteCustomer)
        self.delete_customer_button.setStyleSheet("background-color: #f44336; color: white;")
        layout.addWidget(self.delete_customer_button)

        self.setLayout(layout)

    def loadCustomers(self, search_query=""):
        self.customer_table.setRowCount(0)
        query = QSqlQuery()
        sql_query = "SELECT MAKHACHHANG, TENKHACHHANG, DIACHI, DIENTHOAI, SOTIENNO FROM KHACHHANG"
        
        if search_query:
            sql_query += " WHERE TENKHACHHANG LIKE ? OR DIENTHOAI LIKE ?"
        sql_query += " ORDER BY TENKHACHHANG"

        query.prepare(sql_query)
        if search_query:
            query.addBindValue(f"%{search_query}%")
            query.addBindValue(f"%{search_query}%")

        if not query.exec_():
            print("Lỗi khi tải dữ liệu khách hàng: ", query.lastError().text())
            QtWidgets.QMessageBox.warning(self, "Lỗi tải dữ liệu", f"Không thể tải dữ liệu khách hàng.\nLỗi: {query.lastError().text()}")
            return

        while query.next():
            row_position = self.customer_table.rowCount()
            self.customer_table.insertRow(row_position)
            self.customer_table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(query.value(0))))
            self.customer_table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(query.value(1)))
            self.customer_table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(query.value(2)))
            self.customer_table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(query.value(3)))
            self.customer_table.setItem(row_position, 4, QtWidgets.QTableWidgetItem(f"{query.value(4):,.0f} VNĐ"))

    def performSearch(self):
        search_text = self.search_input.text().strip()
        self.loadCustomers(search_text)

    def createReceiptForCustomer(self):
        selected_row = self.customer_table.currentRow()
        if selected_row < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn một khách hàng!")
            return

        maKhachHang = self.customer_table.item(selected_row, 0).text()
        customer_name = self.customer_table.item(selected_row, 1).text()
        
        receipt_dialog = CreateReceipt(self, maKhachHang=int(maKhachHang), customerName=customer_name)

        if receipt_dialog.exec_() == QtWidgets.QDialog.Accepted:
            
            self.loadCustomers()

    def editCustomer(self):
        selected_row = self.customer_table.currentRow()
        if selected_row < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn một khách hàng để sửa thông tin!")
            return

        maKhachHang = self.customer_table.item(selected_row, 0).text()
        tenKhachHang = self.customer_table.item(selected_row, 1).text()
        diaChi = self.customer_table.item(selected_row, 2).text()
        dienThoai = self.customer_table.item(selected_row, 3).text()
        soTienNo = self.customer_table.item(selected_row, 4).text() 

        edit_dialog = EditCustomerDialog(maKhachHang, tenKhachHang, diaChi, dienThoai, soTienNo, self)
        if edit_dialog.exec_() == QtWidgets.QDialog.Accepted:
            self.loadCustomers() 

    def deleteCustomer(self):
        selected_row = self.customer_table.currentRow()
        if selected_row < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn một khách hàng để xóa!")
            return

        maKhachHang = self.customer_table.item(selected_row, 0).text()
        customer_name = self.customer_table.item(selected_row, 1).text()

        
        has_requests = False
        query_requests = QSqlQuery()
        query_requests.prepare("SELECT COUNT(*) FROM PHIEUTIEPNHAN WHERE MAKHACHHANG = ?")
        query_requests.addBindValue(maKhachHang)
        if query_requests.exec_() and query_requests.next():
            if query_requests.value(0) > 0:
                has_requests = True
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể kiểm tra phiếu tiếp nhận của khách hàng.")
            return

        has_receipts = False
        query_receipts = QSqlQuery()
       
        query_receipts.prepare("SELECT COUNT(*) FROM PHIEUTHUTIEN WHERE MAKHACHHANG = ?")
        query_receipts.addBindValue(maKhachHang)
        if query_receipts.exec_() and query_receipts.next():
            if query_receipts.value(0) > 0:
                has_receipts = True
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể kiểm tra phiếu thu tiền của khách hàng.")
            return

        
        if has_requests and has_receipts:
            QtWidgets.QMessageBox.warning(self, "Lỗi xóa khách hàng",
                                        "HÃY XÓA PHIẾU TIẾP NHẬN VÀ PHIẾU THU TIỀN CÓ LIÊN QUAN ĐẾN KHÁCH HÀNG NÀY TRƯỚC")
            return
        elif has_requests:
            QtWidgets.QMessageBox.warning(self, "Lỗi xóa khách hàng",
                                        "KHÁCH HÀNG CÒN TỒN TẠI TRONG PHIẾU TIẾP NHẬN, HÃY XÓA PHIẾU SỬA CHỮA CÓ LIÊN QUAN ĐẾN KHÁCH HÀNG ĐÓ TRƯỚC.")
            return
        elif has_receipts:
            QtWidgets.QMessageBox.warning(self, "Lỗi xóa khách hàng",
                                        "HÃY XÓA PHIẾU THU TRƯỚC NẾU MUỐN XÓA KHÁCH HÀNG")
            return

        reply = QtWidgets.QMessageBox.question(self, "Xác nhận xóa",
                                             f"Bạn có chắc chắn muốn xóa khách hàng {customer_name} (Mã: {maKhachHang}) không? \nLưu ý: Không thể xóa khách hàng nếu có dữ liệu liên quan trong các bảng khác (như phiếu tiếp nhận, phiếu sửa chữa,...).",
                                             QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No)

        if reply == QtWidgets.QMessageBox.Yes:
            query = QSqlQuery()
            
            query.prepare("DELETE FROM KHACHHANG WHERE MAKHACHHANG = ?")
            query.addBindValue(maKhachHang)

            if query.exec_():
                QtWidgets.QMessageBox.information(self, "Thành công", f"Đã xóa khách hàng {customer_name} thành công.")
                self.loadCustomers() # Refresh the table
            else:
                error_text = query.lastError().text()
                print("Lỗi khi xóa khách hàng: ", error_text)
               
                if "conflicted with the REFERENCE constraint" in error_text:
                     QtWidgets.QMessageBox.warning(self, "Lỗi xóa", f"Không thể xóa khách hàng {customer_name} vì có dữ liệu liên quan.\nCần xóa hoặc cập nhật các phiếu tiếp nhận, phiếu sửa chữa, phiếu thu tiền,... liên quan đến khách hàng này trước khi xóa.")
                else:
                    QtWidgets.QMessageBox.warning(self, "Lỗi xóa", f"Không thể xóa khách hàng {customer_name}.\nLỗi: {error_text}")


class CustomerDebtRequestsDialog(QtWidgets.QDialog):
    def __init__(self, maKhachHang, customerName, parent=None):
        super().__init__(parent)
        self.maKhachHang = maKhachHang
        self.customerName = customerName
        self.parent = parent 
        self.setWindowTitle(f"Các phiếu sửa chữa còn nợ của khách hàng {self.customerName}")
        self.resize(800, 500)
        self.initUI()
        self.loadDebtRequests()

    def initUI(self):
        self.setStyleSheet("""
            QLabel, QTableWidget {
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

        self.debt_requests_table = QtWidgets.QTableWidget(0, 5)
        self.debt_requests_table.setHorizontalHeaderLabels([
            "Mã phiếu", "Biển số xe", "Ngày tiếp nhận", "Tổng tiền sửa", "Số tiền còn nợ"
        ])
        self.debt_requests_table.setColumnWidth(0, 80)
        self.debt_requests_table.setColumnWidth(1, 100)
        self.debt_requests_table.setColumnWidth(2, 100)
        self.debt_requests_table.setColumnWidth(3, 120)
        self.debt_requests_table.setColumnWidth(4, 120)
        layout.addWidget(self.debt_requests_table)

        self.create_receipt_button = QtWidgets.QPushButton("Lập phiếu thu tiền cho phiếu đã chọn")
        self.create_receipt_button.clicked.connect(self.createReceiptForSelectedRequest)
        self.create_receipt_button.setStyleSheet("background-color: #4CAF50; color: white;")
        layout.addWidget(self.create_receipt_button)

        self.setLayout(layout)

    def loadDebtRequests(self):
        self.debt_requests_table.setRowCount(0)
        query = QSqlQuery("""
            SELECT ptn.MAPHIEU, ptn.BIENSO, ptn.NGAYTIEPNHAN, 
                   COALESCE(psc.TONGTIENSUA, 0) AS TongTienSua,
                   COALESCE(psc.TONGTIENSUA, 0) - COALESCE(ptt.SOTIENTHU, 0) AS SoTienConNo
            FROM PHIEUTIEPNHAN ptn
            JOIN KHACHHANG k ON ptn.MAKHACHHANG = k.MAKHACHHANG
            LEFT JOIN PHIEUSUACHUA psc ON ptn.MAPHIEU = psc.MAPHIEU
            LEFT JOIN PHIEUTHUTIEN ptt ON ptn.MAPHIEU = ptt.MAPHIEU
            WHERE k.MAKHACHHANG = ? AND (COALESCE(psc.TONGTIENSUA, 0) - COALESCE(ptt.SOTIENTHU, 0) > 0)
            ORDER BY ptn.NGAYTIEPNHAN DESC
        """)
        query.addBindValue(self.maKhachHang)

        while query.exec_() and query.next():
            row_position = self.debt_requests_table.rowCount()
            self.debt_requests_table.insertRow(row_position)
            self.debt_requests_table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(query.value(0))))
            self.debt_requests_table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(query.value(1)))
            ngay = query.value(2)
            ngay_str = ""
            if hasattr(ngay, 'toString'):
                ngay_str = ngay.toString("dd/MM/yyyy")
            elif hasattr(ngay, 'strftime'):
                ngay_str = ngay.strftime("%d/%m/%Y")
            elif isinstance(ngay, str):
                ngay_str = ngay[:10]
            else:
                ngay_str = str(ngay)
            self.debt_requests_table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(ngay_str))
            self.debt_requests_table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(f"{query.value(3):,.0f} VNĐ"))
            self.debt_requests_table.setItem(row_position, 4, QtWidgets.QTableWidgetItem(f"{query.value(4):,.0f} VNĐ"))

    def createReceiptForSelectedRequest(self):
        selected_row = self.debt_requests_table.currentRow() 
        if selected_row < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn một phiếu sửa chữa còn nợ để lập phiếu thu tiền!")
            return

        maphieu = self.debt_requests_table.item(selected_row, 0).text()
        license_plate = self.debt_requests_table.item(selected_row, 1).text()

        
        receipt_dialog = CreateReceipt(self, maphieu=int(maphieu))
        
        
        if receipt_dialog.exec_() == QtWidgets.QDialog.Accepted:
           
            self.loadDebtRequests()
            
            if self.parent and hasattr(self.parent, 'loadCustomers'):
                self.parent.loadCustomers()

class EditCustomerDialog(QtWidgets.QDialog):
    def __init__(self, maKhachHang, tenKhachHang, diaChi, dienThoai, soTienNo, parent=None):
        super().__init__(parent)
        self.maKhachHang = maKhachHang
        self.parent = parent
        self.setWindowTitle("Sửa thông tin khách hàng")
        self.initUI(tenKhachHang, diaChi, dienThoai, soTienNo)

    def initUI(self, tenKhachHang, diaChi, dienThoai, soTienNo):
        self.setStyleSheet("""
            QLabel {
                font-size: 17px;
            }
            QLineEdit {
                font-size: 17px;
                padding: 5px;
            }
            QPushButton {
                font-size: 17px;
                font-weight: bold;
                padding: 10px 16px;
                border-radius: 5px;
            }
        """)
        layout = QtWidgets.QFormLayout()

        self.id_label = QtWidgets.QLabel(str(self.maKhachHang))
        self.name_edit = QtWidgets.QLineEdit(tenKhachHang)
        self.address_edit = QtWidgets.QLineEdit(diaChi)
        self.phone_edit = QtWidgets.QLineEdit(dienThoai)
        self.debt_label = QtWidgets.QLabel(soTienNo) 
        self.debt_label.setStyleSheet("font-weight: bold; color: #d32f2f;")

        layout.addRow("Mã khách hàng:", self.id_label)
        layout.addRow("Tên khách hàng:", self.name_edit)
        layout.addRow("Địa chỉ:", self.address_edit)
        layout.addRow("Điện thoại:", self.phone_edit)
        layout.addRow("Số tiền nợ:", self.debt_label)

        button_box = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Save | QtWidgets.QDialogButtonBox.Cancel
        )
        button_box.accepted.connect(self.saveCustomerChanges)
        button_box.rejected.connect(self.reject)

        button_box.button(QtWidgets.QDialogButtonBox.Save).setStyleSheet("QPushButton { background-color: #4CAF50; color: white; border-radius: 5px; padding: 5px; } QPushButton:hover { background-color: #45a049; }")
        button_box.button(QtWidgets.QDialogButtonBox.Cancel).setStyleSheet("QPushButton { background-color: #f0f0f0; color: black; border-radius: 5px; padding: 5px; } QPushButton:hover { background-color: #dcdcdc; }")

        layout.addWidget(button_box)
        self.setLayout(layout)

    def saveCustomerChanges(self):
        new_name = self.name_edit.text().strip()
        new_address = self.address_edit.text().strip()
        new_phone = self.phone_edit.text().strip()

        if not new_name or not new_phone:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên khách hàng và Số điện thoại không được để trống!")
            return

        query = QSqlQuery()
        query.prepare("UPDATE KHACHHANG SET TENKHACHHANG = ?, DIACHI = ?, DIENTHOAI = ? WHERE MAKHACHHANG = ?")
        query.addBindValue(new_name)
        query.addBindValue(new_address)
        query.addBindValue(new_phone)
        query.addBindValue(self.maKhachHang)

        if query.exec_():
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã cập nhật thông tin khách hàng thành công!")
            self.accept()
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi", f"Không thể cập nhật thông tin khách hàng.\nLỗi: {query.lastError().text()}") 