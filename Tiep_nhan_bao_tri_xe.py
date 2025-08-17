from PyQt5 import QtWidgets, QtCore, QtSql
from PyQt5.QtCore import QDate
from Phieu_sua_chua import CreateRepairTicket
from PyQt5.QtSql import QSqlQuery
from Find_customer_dialog import FindCustomerDialog

class AddCustomerDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Thêm khách hàng mới")
        self.setModal(True)
        self.setMinimumWidth(500)
        self.initUI()

    def initUI(self):
        
        self.setStyleSheet("""
            QDialog { font-size: 16px; }
            QLabel, QLineEdit { padding: 5px; font-size: 16px; }
            QPushButton { padding: 10px; font-size: 16px; border-radius: 5px; }
        """)
        layout = QtWidgets.QFormLayout()
        
        
        self.tenKhachHang = QtWidgets.QLineEdit()
        self.diaChi = QtWidgets.QLineEdit()
        self.dienThoai = QtWidgets.QLineEdit()
        
        
        layout.addRow("Tên khách hàng:", self.tenKhachHang)
        layout.addRow("Địa chỉ:", self.diaChi)
        layout.addRow("Điện thoại:", self.dienThoai)
        
        
        buttonBox = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel
        )
        
        buttonBox.accepted.connect(self.validateAndAccept)
        buttonBox.rejected.connect(self.reject)
        layout.addRow(buttonBox)
        
        
        buttonBox.button(QtWidgets.QDialogButtonBox.Ok).setStyleSheet("QPushButton { background-color: #4CAF50; color: white; } QPushButton:hover { background-color: #45a049; }") # Green
        buttonBox.button(QtWidgets.QDialogButtonBox.Cancel).setStyleSheet("QPushButton { background-color: #f0f0f0; color: black; } QPushButton:hover { background-color: #dcdcdc; }") # Light Grey
        
        self.setLayout(layout)

    def validateAndAccept(self):
        
        if not self.tenKhachHang.text() or not self.diaChi.text() or not self.dienThoai.text(): #NGƯỜI DÙNG KO NHẬP SẼ IN RA LỖI
            QtWidgets.QMessageBox.warning(self, "Lỗi nhập liệu", "Vui lòng nhập đầy đủ thông tin khách hàng.")
        else:
           
            self.accept() 

    def getCustomerData(self): 
        return {
            'tenKhachHang': self.tenKhachHang.text(),
            'diaChi': self.diaChi.text(),
            'dienThoai': self.dienThoai.text()
        }

class CustomerInfoWidget(QtWidgets.QWidget): 
    def __init__(self, parent=None):
        super().__init__(parent)
        self.initUI()
        self.loadCustomers() #LOAD DANH SÁCH KHÁCH HÀNG

    def initUI(self):# giao diện
        # General stylesheet
        self.setStyleSheet("""
            QWidget { font-size: 16px; }
            QLabel, QComboBox { padding: 5px; font-size: 16px; }
            QLabel { font-weight: normal; }
        """)
        layout = QtWidgets.QFormLayout()
        
        # ComboBox cho khách hàng
        self.customerCombo = QtWidgets.QComboBox() #COMBOBOX CHỌN KHÁCH HÀNG
        self.customerCombo.setMinimumWidth(300)
        self.customerCombo.currentIndexChanged.connect(self.onCustomerChanged) #KHI CHỌN KHÁCH HÀNG SẼ GỌI HÀM ONCUSTOMERCHANGED
        layout.addRow("Khách hàng:", self.customerCombo)

        # Các trường thông tin khách hàng
        self.addressLabel = QtWidgets.QLabel()
        self.phoneLabel = QtWidgets.QLabel()
        self.debtLabel = QtWidgets.QLabel()

        layout.addRow("Địa chỉ:", self.addressLabel)
        layout.addRow("Điện thoại:", self.phoneLabel)
        layout.addRow("Số tiền nợ:", self.debtLabel)

        self.setLayout(layout)

    def loadCustomers(self):
        query = QSqlQuery()
        query.exec_("SELECT MAKHACHHANG, TENKHACHHANG FROM KHACHHANG ORDER BY TENKHACHHANG")
        
        self.customerCombo.clear()
        while query.next():
            ma = query.value(0)
            ten = query.value(1)
            self.customerCombo.addItem(f"{ma} - {ten}", ma)  # Lưu mã khách hàng trong data

    def onCustomerChanged(self, index):
        if index < 0:
            return

        maKhachHang = self.customerCombo.currentData()
        query = QSqlQuery()
        query.prepare("""
            SELECT DIACHI, DIENTHOAI, SOTIENNO 
            FROM KHACHHANG 
            WHERE MAKHACHHANG = ?
        """)
        query.addBindValue(maKhachHang)
        
        if query.exec_() and query.next():
            self.addressLabel.setText(query.value(0))
            self.phoneLabel.setText(query.value(1))
            self.debtLabel.setText(f"{query.value(2):,.0f} VNĐ")

    def getSelectedCustomerId(self):
        return self.customerCombo.currentData()

    def addNewCustomer(self, customerData):
        query = QSqlQuery()
        # Tạo mã khách hàng mới
        query.exec_("SELECT ISNULL(MAX(MAKHACHHANG), 0) + 1 FROM KHACHHANG")
        query.next()
        maKhachHang = query.value(0)
        
        # Thêm khách hàng mới
        query.prepare("""
            INSERT INTO KHACHHANG (MAKHACHHANG, TENKHACHHANG, DIACHI, DIENTHOAI, SOTIENNO)
            VALUES (?, ?, ?, ?, 0)
        """)
        query.addBindValue(maKhachHang)
        query.addBindValue(customerData['tenKhachHang'])
        query.addBindValue(customerData['diaChi'])
        query.addBindValue(customerData['dienThoai'])
        
        if query.exec_():
            # Reload danh sách khách hàng
            self.loadCustomers()
            # Chọn khách hàng mới thêm
            index = self.customerCombo.findData(maKhachHang)
            if index >= 0:
                self.customerCombo.setCurrentIndex(index)
            return True
        return False


class FindCustomerDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Tìm kiếm khách hàng")
        self.resize(1000, 600)
        self.selected_customer = None
        self.initUI()

    def initUI(self):
        
        self.setStyleSheet("""
            QDialog { font-size: 16px; }
            QLabel, QLineEdit, QTableWidget { padding: 5px; font-size: 16px; }
            QPushButton { padding: 10px; font-size: 16px; border-radius: 5px; }
            QTableWidget { font-size: 14px; }
            QHeaderView::section {
                font-size: 14px;
                font-weight: bold;
                padding: 5px;
                background-color: #f0f0f0;
            }
        """)
        main_layout = QtWidgets.QVBoxLayout()
        search_layout = QtWidgets.QHBoxLayout()

        self.name_search_edit = QtWidgets.QLineEdit()
        self.name_search_edit.setPlaceholderText("Tìm theo tên khách hàng")
        search_layout.addWidget(self.name_search_edit)

        self.phone_search_edit = QtWidgets.QLineEdit()
        self.phone_search_edit.setPlaceholderText("Tìm theo số điện thoại")
        search_layout.addWidget(self.phone_search_edit)

        search_button = QtWidgets.QPushButton("Tìm kiếm")
        search_button.clicked.connect(self.searchCustomers)
        search_button.setStyleSheet("QPushButton { background-color: #008CBA; color: white; }") # Blue
        search_layout.addWidget(search_button)
        main_layout.addLayout(search_layout)

        self.search_results_table = QtWidgets.QTableWidget(0, 4)
        self.search_results_table.setHorizontalHeaderLabels(["Mã KH", "Tên khách hàng", "Địa chỉ", "Điện thoại"])
        self.search_results_table.setColumnWidth(0, 100)
        self.search_results_table.setColumnWidth(1, 250)
        self.search_results_table.setColumnWidth(2, 350)
        self.search_results_table.setColumnWidth(3, 150)
        self.search_results_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.search_results_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.search_results_table.itemDoubleClicked.connect(self.selectCustomer)
        main_layout.addWidget(self.search_results_table)

        select_button = QtWidgets.QPushButton("Chọn khách hàng")
        select_button.clicked.connect(self.selectCustomer)
        select_button.setStyleSheet("QPushButton { background-color: #008CBA; color: white; }") # Blue
        main_layout.addWidget(select_button)

        self.setLayout(main_layout)

    def searchCustomers(self):
        name_query = self.name_search_edit.text().strip() #LẤY TÊN KHÁCH HÀNG TỪ FORM
        phone_query = self.phone_search_edit.text().strip() #LẤY SỐ ĐIỆN THOẠI TỪ FORM

        self.search_results_table.setRowCount(0) #XÓA DỮ LIỆU CŨ

        sql_query_string = "SELECT MAKHACHHANG, TENKHACHHANG, DIACHI, DIENTHOAI FROM KHACHHANG" #LẤY DỮ LIỆU TỪ BẢNG KHÁCH HÀNG
        conditions = [] #ĐIỀU KIỆN TÌM KIẾM
        bind_values = [] #GIÁ TRỊ TÌM KIẾM

        if name_query:
            conditions.append("TENKHACHHANG LIKE ?")
            bind_values.append(f"%{name_query}%")
        if phone_query:
            conditions.append("DIENTHOAI LIKE ?")
            bind_values.append(f"%{phone_query}%")

        if conditions:
            sql_query_string += " WHERE " + " AND ".join(conditions)

        query = QtSql.QSqlQuery()
        query.prepare(sql_query_string)
        for value in bind_values:
            query.addBindValue(value)

        if not query.exec_():
            QtWidgets.QMessageBox.warning(self, "Lỗi", f"Không thể tìm kiếm khách hàng: {query.lastError().text()}")
            return

        while query.next():
            row_position = self.search_results_table.rowCount()
            self.search_results_table.insertRow(row_position)
            self.search_results_table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(query.value(0))))
            self.search_results_table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(query.value(1)))
            self.search_results_table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(query.value(2)))
            self.search_results_table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(query.value(3)))

    def selectCustomer(self):
        selected_row = self.search_results_table.currentRow()  #sau khi tìm thì đồng bộ với Qcombobox
        if selected_row < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn một khách hàng!")
            return
        self.selected_customer = {
            "MaKhachHang": self.search_results_table.item(selected_row, 0).text(),
            "TenKhachHang": self.search_results_table.item(selected_row, 1).text(),
            "DiaChi": self.search_results_table.item(selected_row, 2).text(),
            "DienThoai": self.search_results_table.item(selected_row, 3).text()
        }
        self.accept()

class ReceiveMaintenanceRequest(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent  
        self.setWindowTitle("Tiếp nhận bảo trì xe")
        self.resize(1600, 900)
        self.initUI()
        self.loadCarModels()
        self.loadMaintenanceRequests()

    def initUI(self):
        
        self.setStyleSheet("""
            QDialog, QWidget { font-size: 16px; }
            QGroupBox {
                font-size: 18px;
                font-weight: bold;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
            }
            QLabel, QRadioButton, QTableWidget {
                font-size: 16px;
                padding: 5px;
            }
            QLineEdit, QComboBox, QDateEdit {
                font-size: 16px;
                padding: 5px;
                border: 1px solid black;
                border-radius: 3px;
            }
            QTableWidget {
                font-size: 16px;
            }
            QHeaderView::section {
                font-size: 16px;
                font-weight: bold;
                padding: 5px;
                background-color: #f0f0f0;
            }
            QPushButton#SubmitButton, QPushButton#DeleteButton, QPushButton#CreateRepairButton,
            QPushButton#AddCustomerButton, QPushButton#FindCustomerButton, QPushButton#FilterButton {
                font-size: 16px;
                padding: 10px;
                border-radius: 5px;
                color: white;
            }
            QPushButton#SubmitButton {
                background-color: #4CAF50; /* Green */
            }
            QPushButton#DeleteButton {
                background-color: #f44336; /* Red */
            }
            QPushButton#CreateRepairButton {
                background-color: #008CBA; /* Blue */
            }
            QPushButton#AddCustomerButton {
                background-color: #007bff; /* Primary Blue */
            }
            QPushButton#FindCustomerButton {
                background-color: #6c757d; /* Gray */
            }
            QPushButton#FilterButton {
                background-color: #17a2b8; /* Info Blue */
            }
        """)
        main_layout = QtWidgets.QHBoxLayout()
        
        
        form_group = QtWidgets.QGroupBox("Thông tin tiếp nhận")
        form_layout = QtWidgets.QVBoxLayout()
        
       
        self.customer_info_widget = CustomerInfoWidget()
        form_layout.addWidget(self.customer_info_widget)
        
     
        add_customer_layout = QtWidgets.QHBoxLayout()
        self.add_customer_button = QtWidgets.QPushButton("Thêm khách hàng mới")
        self.add_customer_button.setObjectName("AddCustomerButton")
        self.add_customer_button.clicked.connect(self.showAddCustomerDialog)
        self.find_customer_button = QtWidgets.QPushButton("Tìm khách hàng")
        self.find_customer_button.setObjectName("FindCustomerButton")
        self.find_customer_button.clicked.connect(self.showFindCustomerDialog)
        add_customer_layout.addWidget(self.add_customer_button)
        add_customer_layout.addWidget(self.find_customer_button)
        form_layout.addLayout(add_customer_layout)

        
        car_info_layout = QtWidgets.QFormLayout()
        self.bienSoEdit = QtWidgets.QLineEdit()
        self.hieuXeCombo = QtWidgets.QComboBox()
        self.ngayTiepNhanEdit = QtWidgets.QDateEdit(QDate.currentDate())
        self.ngayTiepNhanEdit.setCalendarPopup(True)
        self.ngayTiepNhanEdit.setDisplayFormat("dd/MM/yyyy")
        
        car_info_layout.addRow("Biển số xe:", self.bienSoEdit)
        car_info_layout.addRow("Hiệu xe:", self.hieuXeCombo)
        car_info_layout.addRow("Ngày tiếp nhận:", self.ngayTiepNhanEdit)
        form_layout.addLayout(car_info_layout)
        
        
        self.submit_button = QtWidgets.QPushButton("Lập phiếu tiếp nhận")
        self.submit_button.setObjectName("SubmitButton")
        self.submit_button.clicked.connect(self.submitRequest)
        form_layout.addWidget(self.submit_button)
        
        form_layout.addStretch(1)
        
        form_group.setLayout(form_layout)
        
        
        right_group = QtWidgets.QGroupBox("Danh sách phiếu tiếp nhận")
        right_layout = QtWidgets.QVBoxLayout()

        
        filter_group = QtWidgets.QGroupBox("Bộ lọc")
        filter_layout = QtWidgets.QHBoxLayout()
        self.daily_radio = QtWidgets.QRadioButton("Theo ngày")
        self.monthly_radio = QtWidgets.QRadioButton("Theo tháng")
        self.date_edit = QtWidgets.QDateEdit(QDate.currentDate())
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        self.date_edit.setCalendarPopup(True)
        self.month_combo = QtWidgets.QComboBox()
        self.year_spinbox = QtWidgets.QSpinBox()
        self.year_spinbox.setRange(2000, 2100)
        self.year_spinbox.setValue(QDate.currentDate().year())
        self.filter_button = QtWidgets.QPushButton("Lọc")
        self.filter_button.setObjectName("FilterButton")
        self.filter_button.clicked.connect(self.applyFilter)
        
        self.view_all_button = QtWidgets.QPushButton("Xem tất cả")
        self.view_all_button.setObjectName("ViewAllButton")
        self.view_all_button.clicked.connect(self.loadMaintenanceRequests)
        self.view_all_button.setStyleSheet("background-color: #6c757d; color: white;")

        for i in range(1, 13):
            self.month_combo.addItem(f"Tháng {i}")
        self.month_combo.setCurrentIndex(QDate.currentDate().month() - 1)

        filter_layout.addWidget(self.daily_radio)
        filter_layout.addWidget(self.date_edit)
        filter_layout.addWidget(self.monthly_radio)
        filter_layout.addWidget(self.month_combo)
        filter_layout.addWidget(self.year_spinbox)
        filter_layout.addWidget(self.filter_button)
        filter_layout.addWidget(self.view_all_button)
        filter_group.setLayout(filter_layout)
        right_layout.addWidget(filter_group)
        self.daily_radio.setChecked(True)

        
        table_layout = QtWidgets.QVBoxLayout()
        self.maintenance_table = QtWidgets.QTableWidget(0, 6)
        self.maintenance_table.setHorizontalHeaderLabels(["Mã phiếu", "Tên chủ xe", "Biển số", "Hiệu xe", "Ngày tiếp nhận", "Trạng thái phiếu sửa chữa"])
        
        
        header = self.maintenance_table.horizontalHeader()
        header.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)
        header.setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeToContents)
        
        font_metrics = header.fontMetrics()
        header_text = self.maintenance_table.horizontalHeaderItem(3).text()
        text_width = font_metrics.width(header_text)
        self.maintenance_table.setColumnWidth(3, int(text_width * 1.5))
        header.setSectionResizeMode(4, QtWidgets.QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QtWidgets.QHeaderView.Stretch)

        
        self.maintenance_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.maintenance_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.maintenance_table.itemDoubleClicked.connect(self.on_cell_double_clicked)
        table_layout.addWidget(self.maintenance_table)
        
        
        button_layout = QtWidgets.QHBoxLayout()
        self.delete_request_button = QtWidgets.QPushButton("Xóa phiếu tiếp nhận")
        self.delete_request_button.setObjectName("DeleteButton")
        self.delete_request_button.clicked.connect(self.deleteRequest)
        button_layout.addWidget(self.delete_request_button)
        
        self.create_repair_button = QtWidgets.QPushButton("Lập phiếu sửa chữa")
        self.create_repair_button.setObjectName("CreateRepairButton")
        self.create_repair_button.clicked.connect(self.createRepairTicketFromSelection)
        button_layout.addWidget(self.create_repair_button)
        table_layout.addLayout(button_layout)
        
        right_layout.addLayout(table_layout)
        right_group.setLayout(right_layout)
        
        
        main_layout.addWidget(form_group, 1) 
        main_layout.addWidget(right_group, 2) 

        self.setLayout(main_layout)
    
    def showAddCustomerDialog(self):
        dialog = AddCustomerDialog(self)
        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            customerData = dialog.getCustomerData()
            
            if self.customer_info_widget.addNewCustomer(customerData):
                QtWidgets.QMessageBox.information(self, "Thành công", "Đã thêm khách hàng mới!")
            else:
                QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể thêm khách hàng vào CSDL!")

    def submitRequest(self):
        # Lấy dữ liệu từ form
        maKhachHang = self.customer_info_widget.getSelectedCustomerId()
        bienSo = self.bienSoEdit.text().strip()
        maHieuXe = self.hieuXeCombo.currentData()
        ngayTiepNhan = self.ngayTiepNhanEdit.date().toString("yyyy-MM-dd")
        
        # Kiểm tra dữ liệu
        if not maKhachHang or not bienSo or not maHieuXe:
            QtWidgets.QMessageBox.warning(self, "Lỗi nhập liệu", "Vui lòng nhập đầy đủ thông tin bắt buộc (Khách hàng, Biển số, Hiệu xe).")
            return

        # Kiểm tra số lượng xe tiếp nhận trong ngày
        query_count = QSqlQuery()
        query_count.prepare("SELECT COUNT(*) FROM PHIEUTIEPNHAN WHERE NGAYTIEPNHAN = ?")
        query_count.addBindValue(ngayTiepNhan)
        if query_count.exec_() and query_count.next():
            current_car_count = query_count.value(0)
            
            # Lấy số lượng xe tối đa từ CSDL
            query_max_cars = QSqlQuery()
            query_max_cars.prepare("SELECT GIATRI FROM THAMSO WHERE TENTHAMSO = 'SOLUONGXETOIDA'")
            if query_max_cars.exec_() and query_max_cars.next():
                max_cars_per_day = int(query_max_cars.value(0))
                if current_car_count >= max_cars_per_day:
                    QtWidgets.QMessageBox.warning(self, "Quá tải", f"Số lượng xe tiếp nhận trong ngày đã đạt mức tối đa ({max_cars_per_day} xe).")
                    return
            else:
                QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể lấy quy định số lượng xe tối đa.")
                return
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể kiểm tra số lượng xe đã tiếp nhận.")
            return

        # Tạo mã phiếu tiếp nhận mới
        query = QSqlQuery()
        query.exec_("SELECT ISNULL(MAX(MAPHIEU), 0) + 1 FROM PHIEUTIEPNHAN")
        query.next()
        maPhieu = query.value(0)
        
        # Thêm vào CSDL
        query.prepare("""
            INSERT INTO PHIEUTIEPNHAN (MAPHIEU, MAKHACHHANG, BIENSO, MAHIEUXE, NGAYTIEPNHAN)
            VALUES (?, ?, ?, ?, ?)
        """)
        query.addBindValue(maPhieu)
        query.addBindValue(maKhachHang)
        query.addBindValue(bienSo)
        query.addBindValue(maHieuXe)
        query.addBindValue(ngayTiepNhan)

        if query.exec_():
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã lập phiếu tiếp nhận mới!")
            self.loadMaintenanceRequests()  # Tải lại danh sách
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi CSDL", "Không thể lưu phiếu tiếp nhận.\nLỗi: " + query.lastError().text())

    def loadMaintenanceRequests(self, date_filter=None, month_filter=None, year_filter=None):#load dữ liệu mới thêm vào bảng phiếu tiếp nhận
        self.maintenance_table.setRowCount(0)
        
      
        sql_query = """
            SELECT p.MAPHIEU, k.TENKHACHHANG, p.BIENSO, h.TENHIEUXE, p.NGAYTIEPNHAN
            FROM PHIEUTIEPNHAN p
            JOIN KHACHHANG k ON p.MAKHACHHANG = k.MAKHACHHANG
            JOIN HIEUXE h ON p.MAHIEUXE = h.MAHIEUXE
        """
        
        conditions = []
        bind_values = []
        
        if date_filter:
            conditions.append("p.NGAYTIEPNHAN = ?")
            bind_values.append(date_filter)
        elif month_filter and year_filter:
            conditions.append("MONTH(p.NGAYTIEPNHAN) = ? AND YEAR(p.NGAYTIEPNHAN) = ?")
            bind_values.append(month_filter)
            bind_values.append(year_filter)
            
        if conditions:
            sql_query += " WHERE " + " AND ".join(conditions)
            
        sql_query += " ORDER BY p.NGAYTIEPNHAN DESC, p.MAPHIEU DESC"

        query = QSqlQuery()
        query.prepare(sql_query)
        
        for val in bind_values:
            query.addBindValue(val)
            
        if not query.exec_():
            print(f"Lỗi khi tải phiếu tiếp nhận: {query.lastError().text()}")
            return
            
        while query.next():
            row_position = self.maintenance_table.rowCount()
            self.maintenance_table.insertRow(row_position)
            
            
            self.maintenance_table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(query.value(0))))
            self.maintenance_table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(query.value(1)))
            self.maintenance_table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(query.value(2)))
            self.maintenance_table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(query.value(3)))
            
            ngay = query.value(4)
            ngay_str = ""
            if hasattr(ngay, 'toString'):
                ngay_str = ngay.toString("dd/MM/yyyy")
            elif hasattr(ngay, 'strftime'):
                ngay_str = ngay.strftime("%d/%m/%Y")
            else:
                ngay_str = str(ngay)
            self.maintenance_table.setItem(row_position, 4, QtWidgets.QTableWidgetItem(ngay_str))
            
            
            maphieu_current = query.value(0) 
            status_query = QSqlQuery()
            status_query.prepare("SELECT COUNT(*) FROM PHIEUSUACHUA WHERE MAPHIEU = ?")
            status_query.addBindValue(maphieu_current)
            status_text = "Chưa lập phiếu sửa chữa"
            if status_query.exec_() and status_query.next():
                if status_query.value(0) > 0:
                    status_text = "Đã lập phiếu sửa chữa"
            self.maintenance_table.setItem(row_position, 5, QtWidgets.QTableWidgetItem(status_text))

    def loadCarModels(self):
        query = QSqlQuery()
        query.exec_("SELECT MAHIEUXE, TENHIEUXE FROM HIEUXE ORDER BY TENHIEUXE")
        self.hieuXeCombo.clear()
        while query.next():
            self.hieuXeCombo.addItem(query.value(1), query.value(0))

    def deleteRequest(self):
        selected_rows = self.maintenance_table.selectedItems()
        if not selected_rows:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn một phiếu tiếp nhận để xóa!")
            return

        row = selected_rows[0].row()
        maphieu = self.maintenance_table.item(row, 0).text()
        trangthai = self.maintenance_table.item(row, 5).text()

        if trangthai == "Đã lập phiếu sửa chữa":
            QtWidgets.QMessageBox.warning(self, "Không thể xóa", "Không thể xóa phiếu tiếp nhận đã có phiếu sửa chữa.")
            return

        
        reply = QtWidgets.QMessageBox.question(self, "Xác nhận xóa",
                                             f"Bạn có chắc chắn muốn xóa phiếu tiếp nhận có mã {maphieu} không?",
                                             QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No)

        if reply == QtWidgets.QMessageBox.Yes:
            db = QtSql.QSqlDatabase.database()
            if not db.transaction():
                QtWidgets.QMessageBox.critical(self, "Lỗi", f"Không thể bắt đầu giao dịch.\\nLỗi: {db.lastError().text()}")
                return

            try:
                
                query_check = QtSql.QSqlQuery()
                query_check.prepare("SELECT MAKHACHHANG FROM PHIEUTIEPNHAN WHERE MAPHIEU = ?")
                query_check.addBindValue(maphieu)

                maKhachHang = None
                if query_check.exec_() and query_check.next():
                    maKhachHang = query_check.value(0)
                else:
                    raise Exception(f"Không tìm thấy phiếu tiếp nhận {maphieu}: {query_check.lastError().text()}")
                
                
                query_check_repair = QtSql.QSqlQuery()
                query_check_repair.prepare("SELECT COUNT(*) FROM PHIEUSUACHUA WHERE MAPHIEU = ?")
                query_check_repair.addBindValue(maphieu)
                
                if query_check_repair.exec_() and query_check_repair.next() and query_check_repair.value(0) > 0:
                    raise Exception("Không thể xóa phiếu tiếp nhận đã có phiếu sửa chữa liên quan.")

                
                query_delete = QtSql.QSqlQuery()
                query_delete.prepare("DELETE FROM PHIEUTIEPNHAN WHERE MAPHIEU = ?")
                query_delete.addBindValue(maphieu)
                if not query_delete.exec_():
                    raise Exception(f"Không thể xóa phiếu tiếp nhận: {query_delete.lastError().text()}")

                if db.commit():
                    QtWidgets.QMessageBox.information(self, "Thành công", f"Đã xóa phiếu tiếp nhận {maphieu} thành công.")
                    self.loadMaintenanceRequests()  
                else:
                    db.rollback()
                    raise Exception(f"Không thể hoàn tất giao dịch: {db.lastError().text()}")

            except Exception as e:
                db.rollback()
                QtWidgets.QMessageBox.critical(self, "Lỗi", str(e))

    def createRepairTicketFromSelection(self):
        selected_rows = self.maintenance_table.selectedItems()
        if not selected_rows:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn một phiếu để lập phiếu sửa chữa!")
            return
            
        row = selected_rows[0].row()
        trangthai = self.maintenance_table.item(row, 5).text()
        if trangthai == "Đã lập phiếu sửa chữa":
            QtWidgets.QMessageBox.information(self, "Thông báo", "Phiếu này đã được lập phiếu sửa chữa.")
            return
            
        self.openRepairTicketDialog(row)

    def applyFilter(self):
        if self.daily_radio.isChecked():
            date = self.date_edit.date().toString("yyyy-MM-dd")
            self.loadMaintenanceRequests(date_filter=date)
        elif self.monthly_radio.isChecked():
            month = self.month_combo.currentIndex() + 1
            year = self.year_spinbox.value()
            self.loadMaintenanceRequests(month_filter=month, year_filter=year)

    def showFindCustomerDialog(self):
        
        dialog = FindCustomerDialog(self)
        if dialog.exec_() == QtWidgets.QDialog.Accepted and dialog.selected_customer:
            customer_id = dialog.selected_customer['MaKhachHang']
            
            
            index = self.customer_info_widget.customerCombo.findData(int(customer_id))
            if index >= 0:
                self.customer_info_widget.customerCombo.setCurrentIndex(index)
            else:
                
                self.customer_info_widget.loadCustomers() 
                index = self.customer_info_widget.customerCombo.findData(int(customer_id))
                if index >= 0:
                    self.customer_info_widget.customerCombo.setCurrentIndex(index)
                else:
                     QtWidgets.QMessageBox.warning(self, "Lỗi", "Không tìm thấy khách hàng trong danh sách sau khi tìm kiếm.")
    
    def on_cell_double_clicked(self, row, column):
      
        trangthai = self.maintenance_table.item(row, 5).text()
        if trangthai != "Đã lập phiếu sửa chữa":
            self.openRepairTicketDialog(row)
        else:
             QtWidgets.QMessageBox.information(self, "Thông báo", "Phiếu này đã được lập phiếu sửa chữa.")

    def openRepairTicketDialog(self, row):
        maphieu = self.maintenance_table.item(row, 0).text()
        
        
        main_app = self.parent
        if main_app and hasattr(main_app, 'openTaskTab'):
            
            main_app.openTaskTab(CreateRepairTicket, f"Lập Phiếu Sửa Chữa cho Phiếu #{maphieu}", maphieu=maphieu)
        else:
            
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể mở tab phiếu sửa chữa.")