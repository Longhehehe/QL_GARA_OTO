from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView
from PyQt5.QtCore import Qt
from PyQt5.QtSql import QSqlQuery

class FindCustomerDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Tìm khách hàng")
        self.setGeometry(200, 200, 800, 600)
        self.selected_customer = None

        self.initUI()

    def initUI(self):
        main_layout = QVBoxLayout()

        # Search layout
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Nhập tên hoặc số điện thoại khách hàng")
        search_layout.addWidget(self.search_input)

        search_button = QPushButton("Tìm kiếm")
        search_button.clicked.connect(self.searchCustomers)
        search_layout.addWidget(search_button)
        main_layout.addLayout(search_layout)

        # Customer table
        self.customer_table = QTableWidget()
        self.customer_table.setColumnCount(4)
        self.customer_table.setHorizontalHeaderLabels(["Mã khách hàng", "Tên khách hàng", "Số điện thoại", "Địa chỉ"])
        self.customer_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.customer_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.customer_table.setSelectionMode(QTableWidget.SingleSelection)
        main_layout.addWidget(self.customer_table)

        # Select button
        select_button = QPushButton("Chọn khách hàng")
        select_button.clicked.connect(self.selectCustomer)
        main_layout.addWidget(select_button)

        self.setLayout(main_layout)

    def searchCustomers(self):
        query_text = self.search_input.text().strip()
        if not query_text:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng nhập tên hoặc số điện thoại để tìm kiếm.")
            return

        self.customer_table.setRowCount(0)
        query = QSqlQuery()
        query.prepare("""
            SELECT MaKhachHang, TenKhachHang, DienThoai, DiaChi
            FROM KHACHHANG
            WHERE TenKhachHang LIKE ? OR DienThoai LIKE ?
        """)
        query.addBindValue('%' + query_text + '%')
        query.addBindValue('%' + query_text + '%')
        
        if query.exec_():
            row_idx = 0
            while query.next():
                self.customer_table.insertRow(row_idx)
                for col_idx in range(4):
                    self.customer_table.setItem(row_idx, col_idx, QTableWidgetItem(str(query.value(col_idx))))
                row_idx += 1
        else:
            QMessageBox.critical(self, "Lỗi", f"Đã xảy ra lỗi khi tìm kiếm khách hàng: {query.lastError().text()}")

    def selectCustomer(self):
        selected_rows = self.customer_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn một khách hàng từ danh sách.")
            return

        row = selected_rows[0].row()
        ma_khach_hang = self.customer_table.item(row, 0).text()
        ten_khach_hang = self.customer_table.item(row, 1).text()
        sdt_khach_hang = self.customer_table.item(row, 2).text()

        self.selected_customer = {
            "MaKhachHang": ma_khach_hang,
            "TenKhachHang": ten_khach_hang,
            "DienThoai": sdt_khach_hang
        }
        self.accept() 

if __name__ == '__main__':
    from PyQt5.QtWidgets import QApplication
    import sys
    app = QApplication(sys.argv)
    dialog = FindCustomerDialog()
    if dialog.exec_() == QDialog.Accepted:
        print("Selected customer:", dialog.selected_customer)
    sys.exit(app.exec_()) 