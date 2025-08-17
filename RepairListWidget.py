from PyQt5 import QtWidgets, QtSql, QtCore
from PyQt5.QtCore import QDate
from Phieu_sua_chua import CreateRepairTicket




class RepairListWidget(QtWidgets.QWidget):
    def __init__(self, parent=None, main_app_instance=None):
        super().__init__(parent)
        self.main_app_instance = main_app_instance
        self.initUI()
        self.loadRepairs()

    def initUI(self):
        main_layout = QtWidgets.QHBoxLayout(self)

        
        table_widget = QtWidgets.QWidget()
        table_layout = QtWidgets.QVBoxLayout(table_widget)
        self.repair_table = QtWidgets.QTableWidget(0, 4)
        self.repair_table.setHorizontalHeaderLabels(["Mã phiếu sửa", "Mã phiếu tiếp nhận", "Ngày sửa chữa", "Tổng tiền sửa"])
        self.repair_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.repair_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        table_header = self.repair_table.horizontalHeader()
        table_header.setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        table_layout.addWidget(self.repair_table)
        
       
        buttons_widget = QtWidgets.QWidget()
        buttons_layout = QtWidgets.QVBoxLayout(buttons_widget)
        self.view_detail_button = QtWidgets.QPushButton("Xem chi tiết")
        self.edit_button = QtWidgets.QPushButton("Sửa phiếu")
        self.delete_button = QtWidgets.QPushButton("Xóa phiếu")

        self.view_detail_button.setObjectName("viewDetailButton")
        self.edit_button.setObjectName("editRepairButton")
        self.delete_button.setObjectName("deleteRepairButton")
        
        self.view_detail_button.clicked.connect(self.viewRepairDetails)
        self.edit_button.clicked.connect(self.editRepair)
        self.delete_button.clicked.connect(self.deleteSelectedRepair)

        buttons_layout.addWidget(self.view_detail_button)
        buttons_layout.addWidget(self.edit_button)
        buttons_layout.addWidget(self.delete_button)
        buttons_layout.addStretch()

        
        filter_widget = QtWidgets.QWidget()
        filter_layout = QtWidgets.QVBoxLayout(filter_widget)
        filter_group = QtWidgets.QGroupBox("Bộ lọc")
        filter_form_layout = QtWidgets.QFormLayout(filter_group)
        filter_form_layout.setContentsMargins(10, 25, 10, 10)
        
        self.customer_combo = QtWidgets.QComboBox()
        self.loadCustomers()
        filter_form_layout.addRow("Lọc theo khách hàng:", self.customer_combo)

        self.daily_radio = QtWidgets.QRadioButton("Lọc theo ngày")
        self.date_edit = QtWidgets.QDateEdit(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        filter_form_layout.addRow(self.daily_radio, self.date_edit)

        self.monthly_radio = QtWidgets.QRadioButton("Lọc theo tháng/năm")
        month_year_layout = QtWidgets.QHBoxLayout()
        self.month_combo = QtWidgets.QComboBox()
        for i in range(1, 13):
            self.month_combo.addItem(f"Tháng {i}", i)
        self.month_combo.setCurrentIndex(QDate.currentDate().month() - 1)
        self.year_spinbox = QtWidgets.QSpinBox()
        self.year_spinbox.setRange(2000, 2100)
        self.year_spinbox.setValue(QDate.currentDate().year())
        month_year_layout.addWidget(self.month_combo)
        month_year_layout.addWidget(self.year_spinbox)
        filter_form_layout.addRow(self.monthly_radio, month_year_layout)
        
        self.filter_button = QtWidgets.QPushButton("Lọc")
        self.filter_button.setObjectName("filterButton")
        self.view_all_button = QtWidgets.QPushButton("Xem tất cả")
        self.view_all_button.setObjectName("viewAllRepairsButton")
        
        filter_button_layout = QtWidgets.QHBoxLayout()
        filter_button_layout.addWidget(self.filter_button)
        filter_button_layout.addWidget(self.view_all_button)
        filter_form_layout.addRow(filter_button_layout)
        
        self.filter_button.clicked.connect(self.applyFilter)
        self.view_all_button.clicked.connect(lambda: self.loadRepairs())

        filter_layout.addWidget(filter_group)
        filter_layout.addStretch()

        
        main_layout.addWidget(table_widget, 5)      
        main_layout.addWidget(buttons_widget, 1)    
        main_layout.addWidget(filter_widget, 2)     

    def loadCustomers(self):
        self.customer_combo.clear()
        self.customer_combo.addItem("Tất cả khách hàng", 0)
        query = QtSql.QSqlQuery()
        if query.exec_("SELECT MAKHACHHANG, TENKHACHHANG FROM KHACHHANG ORDER BY TENKHACHHANG"):
            while query.next():
                self.customer_combo.addItem(f"{query.value(1)} (ID: {query.value(0)})", query.value(0))
        else:
            print("Failed to load customers for repair filter:", query.lastError().text())

    def applyFilter(self):
        customer_id = self.customer_combo.currentData()
        date_filter = self.date_edit.date().toString("yyyy-MM-dd") if self.daily_radio.isChecked() else None
        month_filter = self.month_combo.currentData() if self.monthly_radio.isChecked() else None
        year_filter = self.year_spinbox.value() if self.monthly_radio.isChecked() else None
        self.loadRepairs(customer_id=customer_id, date_filter=date_filter, month_filter=month_filter, year_filter=year_filter)

    def loadRepairs(self, customer_id=None, date_filter=None, month_filter=None, year_filter=None):
        self.repair_table.setRowCount(0)
        base_query = """
            SELECT psc.MAPHIEUSUA, psc.MAPHIEU, psc.NGAYSUACHUA, psc.TONGTIENSUA
            FROM PHIEUSUACHUA psc
            JOIN PHIEUTIEPNHAN ptn ON psc.MAPHIEU = ptn.MAPHIEU
        """
        conditions = []
        bind_values = []
        
        if customer_id and customer_id != 0:
            conditions.append("ptn.MAKHACHHANG = ?")
            bind_values.append(customer_id)
        if date_filter:
            conditions.append("psc.NGAYSUACHUA = ?")
            bind_values.append(date_filter)
        if month_filter and year_filter:
            conditions.append("MONTH(psc.NGAYSUACHUA) = ? AND YEAR(psc.NGAYSUACHUA) = ?")
            bind_values.extend([month_filter, year_filter])

        if conditions:
            base_query += " WHERE " + " AND ".join(conditions)
        
        base_query += " ORDER BY psc.NGAYSUACHUA DESC, psc.MAPHIEUSUA DESC"

        query = QtSql.QSqlQuery()
        query.prepare(base_query)
        for val in bind_values:
            query.addBindValue(val)

        if not query.exec_():
            print("Lỗi khi tải dữ liệu phiếu sửa chữa: ", query.lastError().text())
            return

        while query.next():
            row_position = self.repair_table.rowCount()
            self.repair_table.insertRow(row_position)
            self.repair_table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(query.value(0))))
            self.repair_table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(str(query.value(1))))
            ngay = query.value(2)
            ngay_str = ngay.toString("dd/MM/yyyy") if hasattr(ngay, 'toString') else str(ngay)
            self.repair_table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(ngay_str))
            self.repair_table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(f"{query.value(3):,.0f} VNĐ"))

    def viewRepairDetails(self):
        selected_row = self.repair_table.currentRow()
        if selected_row < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn một phiếu để xem.")
            return
        maphieusua = self.repair_table.item(selected_row, 0).text()
        
        detail_dialog = QtWidgets.QDialog(self)
        detail_dialog.setWindowTitle(f"Chi tiết phiếu sửa chữa #{maphieusua}")
        detail_dialog.resize(1000, 600)

        layout = QtWidgets.QVBoxLayout()
        detail_table = QtWidgets.QTableWidget(0, 6)
        detail_table.setHorizontalHeaderLabels(["Nội dung", "Vật tư phụ tùng", "Số Lượng", "Đơn giá", "Tiền công", "Thành tiền"])
        detail_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)

        query = QtSql.QSqlQuery()
        query.prepare("""
            SELECT ct.NOIDUNG, pt.TENPHUTUNG, ct.SOLUONG, ct.DONGIA, tc.TENTIENCONG, ct.THANHTIEN
            FROM CHITIETPHIEUSUACHUA ct
            JOIN PHUTUNG pt ON ct.MAPHUTUNG = pt.MAPHUTUNG
            JOIN TIENCONG tc ON ct.MATIENCONG = tc.MATIENCONG
            WHERE ct.MAPHIEUSUA = ?
        """)
        query.addBindValue(maphieusua)

        if not query.exec_():
            QtWidgets.QMessageBox.critical(self, "Lỗi", "Không thể tải chi tiết phiếu sửa chữa.")
            return

        while query.next():
            row_position = detail_table.rowCount()
            detail_table.insertRow(row_position)
            detail_table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(query.value(0))))
            detail_table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(str(query.value(1))))
            detail_table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(str(query.value(2))))
            detail_table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(f"{query.value(3):,.0f} VNĐ"))
            detail_table.setItem(row_position, 4, QtWidgets.QTableWidgetItem(str(query.value(4))))
            detail_table.setItem(row_position, 5, QtWidgets.QTableWidgetItem(f"{query.value(5):,.0f} VNĐ"))
        
        layout.addWidget(detail_table)
        close_button = QtWidgets.QPushButton("Đóng")
        close_button.clicked.connect(detail_dialog.accept)
        layout.addWidget(close_button)
        detail_dialog.setLayout(layout)
        detail_dialog.exec_()

    def editRepair(self):
        selected_row = self.repair_table.currentRow()
        if selected_row < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn một phiếu để sửa.")
            return
        maphieusua = self.repair_table.item(selected_row, 0).text()
        
        if self.main_app_instance:
            self.main_app_instance.openTaskTab(CreateRepairTicket, f"Sửa Phiếu Sửa Chữa #{maphieusua}", maphieu=maphieusua, is_edit_mode=True)

    def deleteSelectedRepair(self):
        selected_row = self.repair_table.currentRow()
        if selected_row < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn một phiếu để xóa.")
            return
        maphieusua = self.repair_table.item(selected_row, 0).text()
        
        reply = QtWidgets.QMessageBox.question(self, "Xác nhận xóa",
                                             f"Bạn có chắc chắn muốn xóa phiếu sửa chữa {maphieusua} không?",
                                             QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No)
        if reply == QtWidgets.QMessageBox.No:
            return

        db = QtSql.QSqlDatabase.database()
        db.transaction()
        try:
            query_info = QtSql.QSqlQuery()
            query_info.prepare("""
                SELECT ptn.MAKHACHHANG, psc.TONGTIENSUA, kh.SOTIENNO
                FROM PHIEUSUACHUA psc
                JOIN PHIEUTIEPNHAN ptn ON psc.MAPHIEU = ptn.MAPHIEU
                JOIN KHACHHANG kh ON ptn.MAKHACHHANG = kh.MAKHACHHANG
                WHERE psc.MAPHIEUSUA = ?
            """)
            query_info.addBindValue(maphieusua)
            query_info.exec_()
            if not query_info.next():
                 raise Exception("Không tìm thấy thông tin phiếu sửa chữa.")
            
            maKhachHang, tongTienSua, soTienNoHienTai = query_info.value(0), query_info.value(1), query_info.value(2)

            if soTienNoHienTai - tongTienSua < 0:
                raise Exception("Xóa phiếu sẽ gây ra công nợ âm.")

            query_delete = QtSql.QSqlQuery()
            query_delete.prepare("DELETE FROM CHITIETPHIEUSUACHUA WHERE MAPHIEUSUA = ?")
            query_delete.addBindValue(maphieusua)
            if not query_delete.exec_(): raise Exception("Lỗi khi xóa chi tiết phiếu.")

            query_delete.prepare("DELETE FROM PHIEUSUACHUA WHERE MAPHIEUSUA = ?")
            query_delete.addBindValue(maphieusua)
            if not query_delete.exec_(): raise Exception("Lỗi khi xóa phiếu chính.")

            query_update_debt = QtSql.QSqlQuery()
            query_update_debt.prepare("UPDATE KHACHHANG SET SOTIENNO = SOTIENNO - ? WHERE MAKHACHHANG = ?")
            query_update_debt.addBindValue(tongTienSua)
            query_update_debt.addBindValue(maKhachHang)
            if not query_update_debt.exec_(): raise Exception("Lỗi khi cập nhật công nợ.")

            db.commit()
            QtWidgets.QMessageBox.information(self, "Thành công", f"Đã xóa phiếu {maphieusua}.")
            self.loadRepairs()
        except Exception as e:
            db.rollback()
            QtWidgets.QMessageBox.critical(self, "Lỗi", str(e)) 