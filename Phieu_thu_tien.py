from PyQt5 import QtWidgets, QtGui, QtSql, QtCore
from PyQt5.QtPrintSupport import QPrinter, QPrintDialog
#tien vat tu phu tung trong tien no cap nhat theo gia thi truong
class CreateReceipt(QtWidgets.QDialog):
    def __init__(self, parent=None, maphieu=None, maKhachHang=None, customerName=None, maphieuthu=None, is_edit_mode=False):
        super().__init__(parent)
        self.setWindowTitle("Lập phiếu thu tiền")
        self.resize(800, 300)
        self.setStyleSheet("background-color: #ffffff;")
        
        self.maphieu = maphieu
        self.maKhachHang = maKhachHang
        self.maphieuthu = maphieuthu
        self.is_edit_mode = is_edit_mode
        self.initUI()
        
        if self.is_edit_mode and self.maphieuthu is not None:
            self.setWindowTitle(f"Sửa phiếu thu tiền #{self.maphieuthu}")
            self.loadReceiptDataForEdit(self.maphieuthu)
        elif self.maKhachHang is not None:
            self.owner_edit.setText(customerName)
            self.loadCustomerDetails(self.maKhachHang)

    def initUI(self):
        main_layout = QtWidgets.QVBoxLayout()
        self.owner_edit = QtWidgets.QLineEdit()
        self.owner_edit.setReadOnly(True)
        self.phone_edit = QtWidgets.QLineEdit()
        self.phone_edit.setReadOnly(True)
        self.collection_date_edit = QtWidgets.QDateEdit()
        self.collection_date_edit.setDate(QtCore.QDate.currentDate())
        self.amount_collected_edit = QtWidgets.QDoubleSpinBox()
        self.amount_collected_edit.setMaximum(1000000000000.00)
        self.remaining_debt_label = QtWidgets.QLabel("Số tiền còn nợ: ")
        form_layout = QtWidgets.QFormLayout()
        form_layout.addRow("Họ tên chủ xe:", self.owner_edit)
        form_layout.addRow("Điện thoại:", self.phone_edit)
        form_layout.addRow("Ngày thu tiền:", self.collection_date_edit)
        amount_layout = QtWidgets.QHBoxLayout()
        amount_layout.addWidget(self.amount_collected_edit)
        calculate_button = QtWidgets.QPushButton("Tính toán")
        calculate_button.setStyleSheet("QPushButton { background-color: #008CBA; color: white; border-radius: 5px; padding: 5px; } QPushButton:hover { background-color: #007bb5; }")
        calculate_button.clicked.connect(self.calculateRemainingDebt)
        amount_layout.addWidget(calculate_button)
        form_layout.addRow("Số tiền thu:", amount_layout)
        form_layout.addRow(self.remaining_debt_label)
        print_button = QtWidgets.QPushButton("In phiếu")
        print_button.setStyleSheet("QPushButton { background-color: #6c757d; color: white; border-radius: 5px; padding: 5px; } QPushButton:hover { background-color: #5a6268; }")
        print_button.clicked.connect(self.printReceipt)
        form_layout.addWidget(print_button)
        self.submit_button = QtWidgets.QPushButton("LẬP PHIẾU")
        self.submit_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; border-radius: 5px; padding: 5px; } QPushButton:hover { background-color: #45a049; }")
        self.submit_button.clicked.connect(self.saveReceipt)
        form_layout.addWidget(self.submit_button)
        self.delete_button = QtWidgets.QPushButton("XÓA PHIẾU THU")
        self.delete_button.setStyleSheet("QPushButton { background-color: #f44336; color: white; border-radius: 5px; padding: 5px; } QPushButton:hover { background-color: #da190b; }")
        self.delete_button.clicked.connect(self.deleteReceipt)
        form_layout.addWidget(self.delete_button)
        main_layout.addLayout(form_layout)
        self.setLayout(main_layout)
        if self.is_edit_mode:
            self.submit_button.setText("CẬP NHẬT PHIẾU")
            self.delete_button.hide()
        else:
            self.submit_button.setText("LẬP PHIẾU")
            self.delete_button.hide()

    def loadCustomerDetails(self, maKhachHang):
        query = QtSql.QSqlQuery()
        query.prepare("SELECT DIENTHOAI, SOTIENNO FROM KHACHHANG WHERE MAKHACHHANG = ?")
        query.addBindValue(maKhachHang)
        if query.exec_() and query.next():
            phone_number = query.value(0)
            sotienno = query.value(1)
            self.phone_edit.setText(str(phone_number))
            self.remaining_debt_label.setText(f"Tổng tiền nợ hiện tại: {sotienno:,.0f} VNĐ")

    def loadCustomerPhone(self):
        if self.maphieu is not None:
            query = QtSql.QSqlQuery()
            query.prepare("SELECT K.DIENTHOAI FROM KHACHHANG K JOIN PHIEUTIEPNHAN P ON K.MAKHACHHANG = P.MAKHACHHANG WHERE P.MAPHIEU = ?")
            query.addBindValue(self.maphieu)
            if query.exec_() and query.next():
                phone_number = query.value(0)
                self.phone_edit.setText(str(phone_number))

    def calculateRemainingDebt(self):
        amount_collected = self.amount_collected_edit.value()
        base_debt = 0
        if self.is_edit_mode:
            base_debt = getattr(self, 'initial_debt_for_calculation', 0)
        else:
            query = QtSql.QSqlQuery()
            query.prepare("SELECT SOTIENNO FROM KHACHHANG WHERE MAKHACHHANG = ?")
            query.addBindValue(self.maKhachHang)
            if query.exec_() and query.next():
                base_debt = query.value(0)
            else:
                QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể lấy thông tin số tiền nợ của khách hàng để tính toán.")
                print("Error fetching customer debt in calculateRemainingDebt:", query.lastError().text())
                return
        remaining_debt = base_debt - amount_collected
        self.remaining_debt_label.setText(f"Số tiền còn nợ sau khi thu: {remaining_debt:,.0f} VNĐ")

    def saveReceipt(self):
        amount_collected = self.amount_collected_edit.value()
        current_date = self.collection_date_edit.date().toString("yyyy-MM-dd")
        maKhachHang = self.maKhachHang
        if maKhachHang is None:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không có mã khách hàng để lưu phiếu thu.")
            return
        query_debt = QtSql.QSqlQuery()
        query_debt.prepare("SELECT SOTIENNO FROM KHACHHANG WHERE MAKHACHHANG = ?")
        query_debt.addBindValue(maKhachHang)
        if not query_debt.exec_() or not query_debt.next():
             QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể lấy thông tin số tiền nợ của khách hàng.")
             print("Error fetching customer debt:", query_debt.lastError().text())
             return
        current_debt = query_debt.value(0)
        print(f"DEBUG: saveReceipt - is_edit_mode: {self.is_edit_mode}")
        print(f"DEBUG: saveReceipt - amount_collected: {amount_collected}")
        print(f"DEBUG: saveReceipt - current_debt (from DB): {current_debt}")
        if self.is_edit_mode:
            adjusted_current_debt = current_debt + self.original_sotienthu
            print(f"DEBUG: saveReceipt - original_sotienthu: {self.original_sotienthu}")
            print(f"DEBUG: saveReceipt - adjusted_current_debt: {adjusted_current_debt}")
            if amount_collected > adjusted_current_debt:
                print(f"DEBUG: saveReceipt - Condition met: amount_collected ({amount_collected}) > adjusted_current_debt ({adjusted_current_debt})")
                QtWidgets.QMessageBox.warning(self, "Lỗi", f"Số tiền thu mới ({amount_collected:,.0f} VNĐ) vượt quá số tiền nợ hiện tại của khách hàng ({adjusted_current_debt:,.0f} VNĐ) sau khi hoàn lại số tiền gốc của phiếu thu này!")
                return
        else:
            if amount_collected > current_debt:
                print(f"DEBUG: saveReceipt - Condition met: amount_collected ({amount_collected}) > current_debt ({current_debt})")
                QtWidgets.QMessageBox.warning(self, "Lỗi", "Số tiền thu ({:,.0f} VNĐ) vượt quá số tiền còn nợ ({:,.0f} VNĐ)!".format(amount_collected, current_debt))
                return
        db = QtSql.QSqlDatabase.database()
        if not db.transaction():
            QtWidgets.QMessageBox.critical(self, "Lỗi", "Không thể bắt đầu giao dịch!")
            return
        try:
            if self.is_edit_mode:
                query_update_receipt = QtSql.QSqlQuery()
                query_update_receipt.prepare("UPDATE PHIEUTHUTIEN SET MAKHACHHANG = ?, SOTIENTHU = ?, NGAYLAPPHIEU = ? WHERE MAPHIEUTHU = ?")
                query_update_receipt.addBindValue(maKhachHang)
                query_update_receipt.addBindValue(amount_collected)
                query_update_receipt.addBindValue(current_date)
                query_update_receipt.addBindValue(self.maphieuthu)
                if not query_update_receipt.exec_():
                    raise Exception(f"Không thể cập nhật phiếu thu tiền: {query_update_receipt.lastError().text()}")
            else:
                query_max_id = QtSql.QSqlQuery()
                query_max_id.prepare("SELECT ISNULL(MAX(MAPHIEUTHU), 0) + 1 FROM PHIEUTHUTIEN")
                next_maphieuthu = 1
                if query_max_id.exec_() and query_max_id.next():
                    max_id = query_max_id.value(0)
                    if max_id is not None:
                        next_maphieuthu = int(max_id) + 1
                else:
                    print("Error fetching max MAPHIEUTHU:", query_max_id.lastError().text())
                    raise Exception("Không thể lấy mã phiếu thu lớn nhất.")
                query_insert = QtSql.QSqlQuery()
                query_insert.prepare("INSERT INTO PHIEUTHUTIEN (MAPHIEUTHU, MAKHACHHANG, SOTIENTHU, NGAYLAPPHIEU) VALUES (?, ?, ?, ?)")
                query_insert.addBindValue(next_maphieuthu)
                query_insert.addBindValue(maKhachHang)
                query_insert.addBindValue(amount_collected)
                query_insert.addBindValue(current_date)
                if not query_insert.exec_():
                    raise Exception(f"Không thể lưu phiếu thu tiền.\nLỗi: {query_insert.lastError().text()}")
                query_update_debt_create = QtSql.QSqlQuery()
                query_update_debt_create.prepare("UPDATE KHACHHANG SET SOTIENNO = SOTIENNO - ? WHERE MAKHACHHANG = ?")
                query_update_debt_create.addBindValue(amount_collected)
                query_update_debt_create.addBindValue(maKhachHang)
                if not query_update_debt_create.exec_():
                    raise Exception(f"Không thể cập nhật số tiền nợ khách hàng sau khi tạo phiếu thu.\nLỗi: {query_update_debt_create.lastError().text()}")
            if db.commit():
                QtWidgets.QMessageBox.information(self, "Thành công", "Đã lưu phiếu thu và cập nhật số tiền nợ thành công." if self.is_edit_mode else "Đã lập phiếu thu và cập nhật số tiền nợ thành công.")
                self.accept()
            else:
                db.rollback()
                raise Exception(f"Không thể hoàn tất giao dịch: {db.lastError().text()}")
        except Exception as e:
            db.rollback()
            QtWidgets.QMessageBox.critical(self, "Lỗi", str(e))

    def printReceipt(self):
        printer = QPrinter(QPrinter.HighResolution)
        dialog = QPrintDialog(printer, self)
        if dialog.exec_() == QPrintDialog.Accepted:
            self.renderToPrinter(printer)

    def renderToPrinter(self, printer):
        painter = QtGui.QPainter(printer)
        screen_pixmap = self.grab()
        painter.drawPixmap(10, 10, screen_pixmap)
        painter.end()

    def deleteReceipt(self):
        if not self.is_edit_mode or self.maphieuthu is None:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể xóa phiếu thu ở chế độ này.")
            return
        reply = QtWidgets.QMessageBox.question(self, "Xác nhận xóa", 
                                            f"Bạn có chắc chắn muốn xóa phiếu thu có mã {self.maphieuthu} không?",
                                            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)
        
        if reply == QtWidgets.QMessageBox.Yes:
            db = QtSql.QSqlDatabase.database()
            if not db.transaction():
                QtWidgets.QMessageBox.critical(self, "Lỗi", "Không thể bắt đầu giao dịch để xóa phiếu thu!")
                return
            try:
                query = QtSql.QSqlQuery()
                query.prepare("DELETE FROM PHIEUTHUTIEN WHERE MAPHIEUTHU = ?")
                query.addBindValue(self.maphieuthu)
                if query.exec_():
                    if db.commit():
                        QtWidgets.QMessageBox.information(self, "Thành công", "Đã xóa phiếu thu thành công và cập nhật số tiền nợ khách hàng.")
                        self.accept()
                    else:
                        db.rollback()
                        raise Exception(f"Không thể hoàn tất giao dịch xóa phiếu thu: {db.lastError().text()}")
                else:
                    raise Exception(f"Không thể xóa phiếu thu.\nLỗi: {query.lastError().text()}")
            except Exception as e:
                db.rollback()
                QtWidgets.QMessageBox.critical(self, "Lỗi", str(e))

    def loadReceiptDataForEdit(self, maphieuthu):
        query = QtSql.QSqlQuery()
        query.prepare("""
            SELECT
                ptt.MAKHACHHANG, ptt.SOTIENTHU, ptt.NGAYLAPPHIEU,
                kh.TENKHACHHANG, kh.DIENTHOAI, kh.SOTIENNO
            FROM PHIEUTHUTIEN ptt
            JOIN KHACHHANG kh ON ptt.MAKHACHHANG = kh.MAKHACHHANG
            WHERE ptt.MAPHIEUTHU = ?
        """)
        query.addBindValue(maphieuthu)
        
        if query.exec_() and query.next():
            self.maKhachHang = query.value(0)
            sotienthu = query.value(1)
            ngaylap = query.value(2)
            customer_name = query.value(3)
            phone = query.value(4)
            customer_total_debt = query.value(5)
            self.owner_edit.setText(customer_name)
            self.phone_edit.setText(phone)
            self.collection_date_edit.setDate(ngaylap)
            self.amount_collected_edit.setValue(sotienthu)
            debt_before_this_receipt = customer_total_debt + sotienthu
            self.remaining_debt_label.setText(f"Số tiền nợ trước đây: {debt_before_this_receipt:,.0f} VNĐ")
            self.original_sotienthu = sotienthu
            self.original_makachhang = self.maKhachHang
            self.initial_debt_for_calculation = debt_before_this_receipt
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi", f"Không thể tải dữ liệu phiếu thu: {query.lastError().text()}")
            self.close() 