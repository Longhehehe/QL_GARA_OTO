from PyQt5 import QtWidgets, QtGui, QtSql, QtCore
from PyQt5.QtPrintSupport import QPrinter, QPrintDialog

class CreateRepairTicket(QtWidgets.QWidget):
    def __init__(self, parent=None, maphieu=None, is_edit_mode=False):
        super().__init__(parent)
        self.setWindowTitle("Phiếu sửa chữa")
        
        self.maphieu_maintenance_request = None 
        self.maphieusua_repair_ticket = None    

        self.is_edit_mode = is_edit_mode 
        self.setWindowTitle("Phiếu sửa chữa")
        self.is_dirty = False 

        if self.is_edit_mode:
            self.setWindowTitle(f"Sửa Phiếu Sửa Chữa #{maphieu}")
            self.maphieusua_repair_ticket = maphieu 
        else:
            self.maphieu_maintenance_request = maphieu 

        self.resize(1200,400)
        self.initUI()
        
        if self.is_edit_mode:
            self.loadRepairDataForEdit(maphieu)
        
       
        self.bienso.blockSignals(True)
        self.ngaysuachua.blockSignals(True)
        self.bienso.textChanged.connect(self.setDirty)
        self.ngaysuachua.dateChanged.connect(self.setDirty)
        self.bienso.blockSignals(False)
        self.ngaysuachua.blockSignals(False)

    def setDirty(self):
        self.is_dirty = True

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
            QLabel, QLineEdit, QComboBox, QDateEdit {
                padding: 5px;
                font-size: 16px;
            }
        """)
        main_layout = QtWidgets.QVBoxLayout()
        
        # Thêm QTableWidget để hiển thị danh sách phụ tùng
        self.table = QtWidgets.QTableWidget(0, 8)  # 0 hàng, 8 cột (thêm 1 cột cho nút Sửa)
        self.table.setHorizontalHeaderLabels(["STT", "Nội dung", "Vật tư phụ tùng", "Số Lượng", "Đơn giá", "Tiền công", "Thành tiền", "Hành động"])
        self.table.setMinimumHeight(300)  # Tăng chiều cao tối thiểu bảng để bảng dài ra
        self.table.setMaximumHeight(16777215)  # Cho phép bảng dãn tối đa
        
        # Set column widths
        self.table.setColumnWidth(0, 50)  # STT
        self.table.setColumnWidth(1, 250) # Nội dung
        self.table.setColumnWidth(2, 250) # Vật tư
        self.table.setColumnWidth(3, 100) # Số lượng
        self.table.setColumnWidth(4, 150) # Đơn giá
        self.table.setColumnWidth(5, 250) # Tiền công
        self.table.setColumnWidth(6, 150) # Thành tiền
        self.table.setColumnWidth(7, 100) # Hành động

        self.table.setEditTriggers(QtWidgets.QAbstractItemView.DoubleClicked | QtWidgets.QAbstractItemView.EditKeyPressed)
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows) # Thêm dòng này để chọn toàn bộ hàng
        self.table.itemChanged.connect(self.handleItemChanged) # Connect signal for cell changes

        main_layout.addWidget(self.table)
        
        # Thêm các trường nhập hiện có
        self.bienso = QtWidgets.QLineEdit()
        self.ngaysuachua = QtWidgets.QDateEdit()
        self.ngaysuachua.setDate(QtCore.QDate.currentDate())
        row1=QtWidgets.QHBoxLayout()
        row1.addWidget(QtWidgets.QLabel("Biển số:"))
        row1.addWidget(self.bienso)
        row1.addWidget(QtWidgets.QLabel("Ngày sửa chữa:"))
        row1.addWidget(self.ngaysuachua)
        main_layout.addLayout(row1)
        main_layout.setSpacing(6)  # Giảm spacing tổng thể giữa các layout
        
        # Thêm label tổng tiền sửa ngay dưới phần biển số, căn trái
        tongtien_layout = QtWidgets.QHBoxLayout()
        tongtien_layout.setContentsMargins(0, 0, 0, 0)  # Giảm khoảng cách dọc
        self.tong_tien_label = QtWidgets.QLabel("Tổng tiền sửa: 0")
        self.tong_tien_label.setStyleSheet("font-size: 18px; color: #d2691e; font-weight: bold;")
        tongtien_layout.addWidget(self.tong_tien_label)
        tongtien_layout.addStretch()
        main_layout.addLayout(tongtien_layout)
       
        
        # Thêm nút "Thêm phụ tùng" (cho chế độ tạo mới)
        self.add_part_button = QtWidgets.QPushButton("Thêm phụ tùng")
        self.add_part_button.clicked.connect(self.addPart)
       
        create_parts_button_layout = QtWidgets.QHBoxLayout()
        self.add_part_create_button = QtWidgets.QPushButton("Thêm phụ tùng")
        self.add_part_create_button.clicked.connect(self.addPart)
        self.add_part_create_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; }")
        create_parts_button_layout.addWidget(self.add_part_create_button)

        self.delete_part_create_button = QtWidgets.QPushButton("Xóa phụ tùng")
        self.delete_part_create_button.clicked.connect(self.deletePartFromTable)
        self.delete_part_create_button.setStyleSheet("QPushButton { background-color: #f44336; color: white; }")
        create_parts_button_layout.addWidget(self.delete_part_create_button)
        
        main_layout.addLayout(create_parts_button_layout)

        # Thêm nút "Thêm phụ tùng" và "Xóa phụ tùng" (dành riêng cho chế độ sửa)
        edit_parts_button_layout = QtWidgets.QHBoxLayout()
        self.add_part_edit_button = QtWidgets.QPushButton("Thêm phụ tùng")
        self.add_part_edit_button.clicked.connect(self.addPartToEditTable)
        self.add_part_edit_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; }")
        edit_parts_button_layout.addWidget(self.add_part_edit_button)

        self.delete_part_edit_button = QtWidgets.QPushButton("Xóa phụ tùng")
        self.delete_part_edit_button.clicked.connect(self.deletePartFromEditTable)
        self.delete_part_edit_button.setStyleSheet("QPushButton { background-color: #f44336; color: white; }")
        edit_parts_button_layout.addWidget(self.delete_part_edit_button)

        main_layout.addLayout(edit_parts_button_layout)

        # Điều chỉnh hiển thị nút dựa trên chế độ
        if self.is_edit_mode:
            self.add_part_create_button.hide()
            self.delete_part_create_button.hide()
            self.add_part_edit_button.show()
            self.delete_part_edit_button.show()
        else:
            self.add_part_create_button.show()
            self.delete_part_create_button.show()
            self.add_part_edit_button.hide()
            self.delete_part_edit_button.hide()

        # Print button
        print_button = QtWidgets.QPushButton("In phiếu")
        print_button.clicked.connect(self.printTicket)
        print_button.setStyleSheet("QPushButton { background-color: #6c757d; color: white; }")
        main_layout.addWidget(print_button)
        
        # Nút "Gửi"
        submit_button = QtWidgets.QPushButton("LƯU PHIẾU")
        submit_button.clicked.connect(self.submitTicket)
        submit_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; }")
        main_layout.addWidget(submit_button)
        
        self.setLayout(main_layout)

    def loadRepairDataForEdit(self, maphieusua_param):
        
        self.table.blockSignals(True)
        self.bienso.blockSignals(True)
        self.ngaysuachua.blockSignals(True)

        
        query = QtSql.QSqlQuery()
        query.prepare("SELECT ptn.BIENSO, ps.NGAYSUACHUA, ps.TONGTIENSUA, ptn.MAPHIEU, ps.MAPHIEUSUA FROM PHIEUSUACHUA ps JOIN PHIEUTIEPNHAN ptn ON ps.MAPHIEU = ptn.MAPHIEU WHERE ps.MAPHIEUSUA = ?")
        query.addBindValue(maphieusua_param)
        if query.exec_() and query.next():
            self.bienso.setText(query.value(0))
            self.ngaysuachua.setDate(QtCore.QDate.fromString(query.value(1).toString("yyyy-MM-dd"), "yyyy-MM-dd"))
            self.tong_tien_label.setText(f"Tổng tiền sửa: {query.value(2):,.0f} VNĐ")
            self.maphieu_maintenance_request = query.value(3) # Store PHIEUTIEPNHAN.MAPHIEU
            self.maphieusua_repair_ticket = query.value(4) # Store PHIEUSUACHUA.MAPHIEUSUA
        else:
            pass

        
        self.table.setRowCount(0) 
        query_details = QtSql.QSqlQuery()
        query_details.prepare("""
            SELECT
                ct.NOIDUNG,
                pt.MAPHUTUNG, pt.TENPHUTUNG, pt.GIABAN,
                tc.MATIENCONG, tc.TENTIENCONG, tc.GIATIEN,
                ct.SOLUONG,
                ct.THANHTIEN
            FROM CHITIETPHIEUSUACHUA ct
            JOIN PHUTUNG pt ON ct.MAPHUTUNG = pt.MAPHUTUNG
            JOIN TIENCONG tc ON ct.MATIENCONG = tc.MATIENCONG
            WHERE ct.MAPHIEUSUA = ?
        """)
        query_details.addBindValue(maphieusua_param)

        if query_details.exec_():
            row_counter = 0
            while query_details.next():
                row_position = self.table.rowCount()
                self.table.insertRow(row_position)
                
                # STT
                self.table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(row_counter + 1)))
                row_counter += 1

                # Nội dung
                self.table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(str(query_details.value(0))))
                
                # Vật tư phụ tùng (MAPHUTUNG - TENPHUTUNG)
                maphutung = query_details.value(1)
                tenphutung = query_details.value(2)
                self.table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(f"{maphutung} - {tenphutung}"))
                
                # Số Lượng
                soluong = query_details.value(7)
                self.table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(str(soluong)))
                
                # Đơn giá (GIABAN)
                giaban = query_details.value(3)
                self.table.setItem(row_position, 4, QtWidgets.QTableWidgetItem(f"{giaban:,.0f} VNĐ"))
                
                # Tiền công (MATIENCONG - TENTIENCONG - GIATIEN)
                matiencong = query_details.value(4)
                tentiencong = query_details.value(5)
                giatien = query_details.value(6)
                self.table.setItem(row_position, 5, QtWidgets.QTableWidgetItem(f"{matiencong} - {tentiencong} - {giatien}"))
                
                # Thành tiền
                thanhtien = query_details.value(8)
                self.table.setItem(row_position, 6, QtWidgets.QTableWidgetItem(f"{thanhtien:,.0f} VNĐ"))
                self.addEditButtonToRow(row_position) # Add edit button

        self.updateTotalCostLabel()
        self.setTableItemFlags()

        
        self.table.blockSignals(False)
        self.bienso.blockSignals(False)
        self.ngaysuachua.blockSignals(False)
        self.is_dirty = False 

    def addEditButtonToRow(self, row):
        edit_button = QtWidgets.QPushButton("Sửa")
        edit_button.clicked.connect(lambda _, r=row: self.editPartDetail(r))
        edit_button.setStyleSheet("QPushButton { background-color: #008CBA; color: white; }")
        self_table_item = QtWidgets.QTableWidgetItem()
        self.table.setItem(row, self.table.columnCount() - 1, self_table_item)
        self.table.setCellWidget(row, self.table.columnCount() - 1, edit_button)

    def setTableItemFlags(self):
        
        for row in range(self.table.rowCount()):
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                if item:
                    if col == 3:
                        item.setFlags(item.flags() | QtCore.Qt.ItemIsEditable)
                    else: 
                        item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)

    def handleItemChanged(self, item):
        
        if item.column() == 3:
            try:
                
                new_quantity = int(item.text() if item.text() else 0)
                if new_quantity < 1:
                    QtWidgets.QMessageBox.warning(self, "Lỗi nhập liệu", "Số lượng tối thiểu là 1.")
                    item.setText(str(1)) 
                    new_quantity = 1
                row = item.row()
                
                dongia = 0.0
                dongia_item = self.table.item(row, 4)
                if dongia_item and dongia_item.text():
                    try:
                        
                        dongia = float(dongia_item.text().replace(' VNĐ', '').replace(',', ''))
                    except ValueError:
                        pass 
                # Get Giá tiền công (Labor Cost)
                giatien = 0.0
                tiencong_item = self.table.item(row, 5)
                if tiencong_item and tiencong_item.text():
                    tiencong_info = tiencong_item.text()
                    try:
                        
                        giatien = float(tiencong_info.split(' - ')[-1])
                    except ValueError:
                        pass 
                
                thanhtien = new_quantity * dongia + giatien
                self.table.setItem(row, 6, QtWidgets.QTableWidgetItem(f"{thanhtien:,.0f} VNĐ"))
                
                self.updateTotalCostLabel()
            except ValueError:
                QtWidgets.QMessageBox.warning(self, "Lỗi nhập liệu", "Số lượng phải là một số nguyên hợp lệ.")
                
                item.setText(str(1)) 
                self.updateTotalCostLabel()

    def addPartToEditTable(self):
        """Mở hộp thoại để thêm phụ tùng mới vào bảng trong chế độ sửa"""
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("Thêm phụ tùng mới vào phiếu sửa chữa")
        layout = QtWidgets.QFormLayout()

        # ComboBox cho phụ tùng
        part_combo = QtWidgets.QComboBox()
        part_map = {}  # MAPHUTUNG -> (TENPHUTUNG, GIABAN)
        query = QtSql.QSqlQuery("SELECT MAPHUTUNG, TENPHUTUNG, GIABAN FROM PHUTUNG ORDER BY MAPHUTUNG")
        current_part_index = -1
        idx = 0
        while query.next():
            maphutung = query.value(0)
            tenphutung = query.value(1)
            giaban = query.value(2)
            display_text = f"{maphutung} - {tenphutung}"
            part_combo.addItem(display_text, maphutung)
            part_map[maphutung] = (tenphutung, giaban)
            if maphutung == maphutung_current:
                current_part_index = idx
            idx += 1
        if current_part_index != -1:
            part_combo.setCurrentIndex(current_part_index)

        # Nội dung
        noidung_edit = QtWidgets.QLineEdit()
        noidung_edit.setPlaceholderText("Nhập nội dung sửa chữa cho phụ tùng này (tùy chọn)")

        # Đơn giá: readonly, tự động cập nhật khi chọn phụ tùng
        unit_price_label = QtWidgets.QLabel("0 VNĐ")
        def update_unit_price():
            maphutung = part_combo.currentData()
            giaban = part_map[maphutung][1]
            unit_price_label.setText(f"{giaban:,.0f} VNĐ")
        part_combo.currentIndexChanged.connect(update_unit_price)
        update_unit_price()

        quantity = QtWidgets.QSpinBox()
        quantity.setRange(1, 9999) 

        # ComboBox cho tiền công
        labor_combo = QtWidgets.QComboBox()
        labor_map = {}  # MATIENCONG -> (TENTIENCONG, GIATIEN)
        query2 = QtSql.QSqlQuery("SELECT MATIENCONG, TENTIENCONG, GIATIEN FROM TIENCONG ORDER BY MATIENCONG")
        current_labor_index = -1
        idx = 0
        while query2.next():
            matiencong = query2.value(0)
            tentiencong = query2.value(1)
            giatien = query2.value(2)
            display_text = f"{matiencong} - {tentiencong} - {giatien}"
            labor_combo.addItem(display_text, matiencong)
            labor_map[matiencong] = (tentiencong, giatien)
            if matiencong == matiencong_current:
                current_labor_index = idx
            idx += 1
        if current_labor_index != -1:
            labor_combo.setCurrentIndex(current_labor_index)

        layout.addRow("Phụ tùng:", part_combo)
        layout.addRow("Nội dung:", noidung_edit)
        layout.addRow("Số lượng:", quantity)
        layout.addRow("Đơn giá:", unit_price_label)
        layout.addRow("Tiền công:", labor_combo)

        submit_button = QtWidgets.QPushButton("Thêm")
        submit_button.clicked.connect(lambda: self.savePartToEditTable(
            dialog, noidung_edit.text(),
            part_combo.currentData(), part_map.get(part_combo.currentData(), ("", 0.0))[0],
            quantity.value(), part_map.get(part_combo.currentData(), ("", 0.0))[1],
            labor_combo.currentData(), labor_map.get(labor_combo.currentData(), ("", 0.0))[0],
            labor_map.get(labor_combo.currentData(), ("", 0.0))[1]
        ))
        layout.addWidget(submit_button)

        dialog.setLayout(layout)
        dialog.exec_()

    def savePartToEditTable(self, dialog, noidung, maphutung, tenphutung, quantity, giaban, matiencong, tentiencong, giatien):
        """Lưu thông tin phụ tùng mới vào bảng chỉnh sửa"""
        
        for row_idx in range(self.table.rowCount()):
            existing_part_info = self.table.item(row_idx, 2).text() # Column 2 is "Vật tư phụ tùng"
            existing_maphutung = existing_part_info.split(' - ')[0]
            if existing_maphutung == str(maphutung):
                QtWidgets.QMessageBox.warning(self, "Cảnh báo", f"Phụ tùng '{tenphutung}' đã có trong phiếu. Vui lòng chỉnh sửa số lượng nếu cần.")
                dialog.reject()
                return

       
        self.table.blockSignals(True)

        row_position = self.table.rowCount()
        self.table.insertRow(row_position)
        self.table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(row_position + 1))) # STT
        self.table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(noidung)) # Nội dung
        self.table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(f"{maphutung} - {tenphutung}")) # Vật tư phụ tùng
        self.table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(str(quantity))) # Số Lượng
        self.table.setItem(row_position, 4, QtWidgets.QTableWidgetItem(f"{giaban:,.0f} VNĐ")) # Đơn giá
        self.table.setItem(row_position, 5, QtWidgets.QTableWidgetItem(f"{matiencong} - {tentiencong} - {giatien}")) # Tiền công
        total_cost_item = quantity * giaban + giatien
        self.table.setItem(row_position, 6, QtWidgets.QTableWidgetItem(f"{total_cost_item:,.0f} VNĐ")) # Thành tiền
        self.addEditButtonToRow(row_position) 

        dialog.accept()
        
        self.updateTotalCostLabel()
        self.setTableItemFlags() 
        self.setDirty() 

    def deletePartFromEditTable(self):
        """Xóa phụ tùng khỏi bảng chỉnh sửa"""
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn ít nhất một phụ tùng để xóa!")
            return

        reply_dialog = QtWidgets.QMessageBox(self)
        reply_dialog.setWindowTitle("Xác nhận xóa")
        reply_dialog.setText(f"Bạn có chắc muốn xóa {len(selected_rows)} phụ tùng đã chọn khỏi phiếu sửa chữa này không?")
        reply_dialog.setIcon(QtWidgets.QMessageBox.Question)

        yes_button = reply_dialog.addButton("Có", QtWidgets.QMessageBox.YesRole)
        no_button = reply_dialog.addButton("Không", QtWidgets.QMessageBox.NoRole)
        
        reply_dialog.exec_()

        if reply_dialog.clickedButton() == yes_button:
            
            for row_index in sorted([index.row() for index in selected_rows], reverse=True):
                self.table.removeRow(row_index)
            self.updateTotalCostLabel()
            self.setDirty() 

    def updateTotalCostLabel(self):
        
        total_sum = 0.0
        for row in range(self.table.rowCount()):
            try:
                item = self.table.item(row, 6) 
                if item is not None and item.text():
                    
                    value_str = item.text().replace(' VNĐ', '').replace(',', '')
                    total_sum += float(value_str)
            except ValueError:
                
                pass
        self.tong_tien_label.setText(f"Tổng tiền sửa: {total_sum:,.0f} VNĐ")

    def submitTicket(self):
        ngaysuachua = self.ngaysuachua.date().toString("yyyy-MM-dd")
        current_total_text = self.tong_tien_label.text().replace("Tổng tiền sửa: ", "")
        
        current_total_text_cleaned = current_total_text.replace(' VNĐ', '').replace(',', '')
        total_tien_sua_to_save = float(current_total_text_cleaned)

        db = QtSql.QSqlDatabase.database()
        if not db.transaction():
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể bắt đầu giao dịch!")
            return

        try:
            maphieusua_for_db = None 

            if self.is_edit_mode: 
                maphieusua_for_db = self.maphieusua_repair_ticket 
                
                
                query_validation = QtSql.QSqlQuery()
                query_validation.prepare("""
                    SELECT psc.TONGTIENSUA, kh.SOTIENNO
                    FROM PHIEUSUACHUA psc
                    JOIN PHIEUTIEPNHAN ptn ON psc.MAPHIEU = ptn.MAPHIEU
                    JOIN KHACHHANG kh ON ptn.MAKHACHHANG = kh.MAKHACHHANG
                    WHERE psc.MAPHIEUSUA = ?
                """)
                query_validation.addBindValue(maphieusua_for_db)
                
                old_tong_tien_sua = 0.0
                so_tien_no_hien_tai = 0.0
                if query_validation.exec_() and query_validation.next():
                    old_tong_tien_sua = query_validation.value(0)
                    so_tien_no_hien_tai = query_validation.value(1)
                else:
                    raise Exception(f"Không thể lấy thông tin phiếu sửa chữa để kiểm tra: {query_validation.lastError().text()}")
                
               
                so_tien_no_sau_khi_sua = so_tien_no_hien_tai - old_tong_tien_sua + total_tien_sua_to_save
                
                
                if so_tien_no_sau_khi_sua < 0:
                    QtWidgets.QMessageBox.critical(self, "Lỗi", 
                        f"SỐ TIỀN NỢ SAU KHI XÓA HOẶC SỬA PHẢI >= 0\n\n"
                        f"Số tiền nợ hiện tại: {so_tien_no_hien_tai:,.0f} VNĐ\n"
                        f"Tổng tiền phiếu sửa chữa cũ: {old_tong_tien_sua:,.0f} VNĐ\n"
                        f"Tổng tiền phiếu sửa chữa mới: {total_tien_sua_to_save:,.0f} VNĐ\n"
                        f"Số tiền nợ sau khi sửa: {so_tien_no_sau_khi_sua:,.0f} VNĐ\n\n"
                        f"Vui lòng kiểm tra lại phiếu thu tiền của khách hàng trước khi sửa phiếu sửa chữa này.")
                    db.rollback()
                    return
                
               
                query_delete_details = QtSql.QSqlQuery()
                query_delete_details.prepare("DELETE FROM CHITIETPHIEUSUACHUA WHERE MAPHIEUSUA = ?")
                query_delete_details.addBindValue(maphieusua_for_db)
                if not query_delete_details.exec_():
                    raise Exception(f"Không thể xóa chi tiết phiếu sửa chữa cũ: {query_delete_details.lastError().text()}")

                
                query_update_main = QtSql.QSqlQuery()
                query_update_main.prepare("UPDATE PHIEUSUACHUA SET NGAYSUACHUA = ?, TONGTIENSUA = ? WHERE MAPHIEUSUA = ?")
                query_update_main.addBindValue(ngaysuachua)
                query_update_main.addBindValue(total_tien_sua_to_save)
                query_update_main.addBindValue(maphieusua_for_db)
                if not query_update_main.exec_():
                    raise Exception(f"Không thể cập nhật phiếu sửa chữa: {query_update_main.lastError().text()}")

            else: 
               
                query_new_id = QtSql.QSqlQuery()
                query_new_id.exec_("SELECT ISNULL(MAX(MAPHIEUSUA), 0) + 1 FROM PHIEUSUACHUA")
                query_new_id.next()
                maphieusua_for_db = query_new_id.value(0) 

                
                query_insert_main = QtSql.QSqlQuery()
                query_insert_main.prepare("INSERT INTO PHIEUSUACHUA (MAPHIEUSUA, MAPHIEU, NGAYSUACHUA, TONGTIENSUA) VALUES (?, ?, ?, ?)")
                query_insert_main.addBindValue(maphieusua_for_db)
                query_insert_main.addBindValue(self.maphieu_maintenance_request) 
                query_insert_main.addBindValue(ngaysuachua)
                query_insert_main.addBindValue(total_tien_sua_to_save)
                if not query_insert_main.exec_():
                    raise Exception(f"Không thể lập phiếu sửa chữa: {query_insert_main.lastError().text()}")
            
            
            for row in range(self.table.rowCount()):
                maphutung_ten = self.table.item(row, 2).text()
                maphutung = maphutung_ten.split(' - ')[0]
                soluong = int(self.table.item(row, 3).text() if self.table.item(row, 3).text() else 0)
                
                
                dongia_text = self.table.item(row, 4).text()
                dongia = float(dongia_text.replace(' VNĐ', '').replace(',', ''))
                
                matiencong_info = self.table.item(row, 5).text()
                matiencong = matiencong_info.split(' - ')[0]
                
                
                thanhtien_text = self.table.item(row, 6).text()
                thanhtien = float(thanhtien_text.replace(' VNĐ', '').replace(',', ''))

                noidung = self.table.item(row, 1).text() if self.table.item(row, 1) else ""

                query_detail = QtSql.QSqlQuery()
                query_detail.prepare("""
                    INSERT INTO CHITIETPHIEUSUACHUA (MAPHIEUSUA, MAPHUTUNG, SOLUONG, DONGIA, MATIENCONG, THANHTIEN, NOIDUNG)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """
                )
                query_detail.addBindValue(maphieusua_for_db)
                query_detail.addBindValue(maphutung)
                query_detail.addBindValue(soluong)
                query_detail.addBindValue(dongia)
                query_detail.addBindValue(matiencong)
                query_detail.addBindValue(thanhtien)
                query_detail.addBindValue(noidung) 
                if not query_detail.exec_():
                    raise Exception(f"Không thể lưu chi tiết phụ tùng dòng {row+1}: {query_detail.lastError().text()}")
            
            if db.commit():
                QtWidgets.QMessageBox.information(self, "Thành công", "Đã lưu phiếu sửa chữa thành công!")
                self.is_dirty = False 
                
                # Cập nhật lại tab Phiếu tiếp nhận
                if self.parent and hasattr(self.parent, 'parent'):
                    main_app = self.parent.parent
                    if main_app and hasattr(main_app, 'tab_widget'):
                        for i in range(main_app.tab_widget.count()):
                            widget = main_app.tab_widget.widget(i)
                            if isinstance(widget, ReceiveMaintenanceRequest):
                                widget.applyFilter()  # Tải lại dữ liệu
                                break
                
                # Sau khi lưu thành công, tự đóng phiếu sửa chữa
                self.close()
            else:
                db.rollback()
                raise Exception(f"Không thể hoàn tất giao dịch: {db.lastError().text()}")

        except Exception as e:
            db.rollback()
            QtWidgets.QMessageBox.critical(self, "Lỗi", str(e))

    def printTicket(self):
       
        printer = QPrinter(QPrinter.HighResolution)
        dialog = QPrintDialog(printer, self)
        if dialog.exec_() == QPrintDialog.Accepted:
            self.renderToPrinter(printer)

    def renderToPrinter(self, printer):
        
        painter = QtGui.QPainter(printer)
        screen_pixmap = self.table.grab()
        painter.drawPixmap(10, 10, screen_pixmap)
        painter.end()

    def editPartDetail(self, row):
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("Sửa chi tiết phụ tùng")
        layout = QtWidgets.QFormLayout()

        # Get current data from the table row
        noidung = self.table.item(row, 1).text()
        part_info = self.table.item(row, 2).text()
        maphutung_current = int(part_info.split(' - ')[0])
        tenphutung_current = part_info.split(' - ')[1]
        quantity_current = int(self.table.item(row, 3).text())
        dongia_current = float(self.table.item(row, 4).text().replace(' VNĐ', '').replace(',', ''))
        labor_info = self.table.item(row, 5).text()
        matiencong_current = int(labor_info.split(' - ')[0])
        tentiencong_current = labor_info.split(' - ')[1]
        giatien_current = float(labor_info.split(' - ')[2])

        # Nội dung
        noidung_edit = QtWidgets.QLineEdit(noidung)

        # ComboBox cho phụ tùng
        part_combo = QtWidgets.QComboBox()
        part_map = {}  # MAPHUTUNG -> (TENPHUTUNG, GIABAN)
        query = QtSql.QSqlQuery("SELECT MAPHUTUNG, TENPHUTUNG, GIABAN FROM PHUTUNG ORDER BY MAPHUTUNG")
        current_part_index = -1
        idx = 0
        while query.next():
            maphutung = query.value(0)
            tenphutung = query.value(1)
            giaban = query.value(2)
            display_text = f"{maphutung} - {tenphutung}"
            part_combo.addItem(display_text, maphutung)
            part_map[maphutung] = (tenphutung, giaban)
            if maphutung == maphutung_current:
                current_part_index = idx
            idx += 1
        if current_part_index != -1:
            part_combo.setCurrentIndex(current_part_index)

        # Đơn giá: readonly, tự động cập nhật khi chọn phụ tùng
        unit_price_label = QtWidgets.QLabel(f"{dongia_current:,.0f} VNĐ")
        def update_unit_price():
            maphutung = part_combo.currentData()
            giaban = part_map[maphutung][1]
            unit_price_label.setText(f"{giaban:,.0f} VNĐ")
        part_combo.currentIndexChanged.connect(update_unit_price)
        

        quantity_edit = QtWidgets.QSpinBox()
        quantity_edit.setRange(1, 9999)
        quantity_edit.setValue(quantity_current)

        # ComboBox cho tiền công
        labor_combo = QtWidgets.QComboBox()
        labor_map = {}  # MATIENCONG -> (TENTIENCONG, GIATIEN)
        query2 = QtSql.QSqlQuery("SELECT MATIENCONG, TENTIENCONG, GIATIEN FROM TIENCONG ORDER BY MATIENCONG")
        current_labor_index = -1
        idx = 0
        while query2.next():
            matiencong = query2.value(0)
            tentiencong = query2.value(1)
            giatien = query2.value(2)
            display_text = f"{matiencong} - {tentiencong} - {giatien}"
            labor_combo.addItem(display_text, matiencong)
            labor_map[matiencong] = (tentiencong, giatien)
            if matiencong == matiencong_current:
                current_labor_index = idx
            idx += 1
        if current_labor_index != -1:
            labor_combo.setCurrentIndex(current_labor_index)

        layout.addRow("Nội dung:", noidung_edit)
        layout.addRow("Phụ tùng:", part_combo)
        layout.addRow("Số lượng:", quantity_edit)
        layout.addRow("Đơn giá:", unit_price_label)
        layout.addRow("Tiền công:", labor_combo)

        save_button = QtWidgets.QPushButton("Lưu thay đổi")
        save_button.clicked.connect(lambda: self.saveEditedPartDetail(
            dialog, row, noidung_edit.text(),
            part_combo.currentData(), part_map.get(part_combo.currentData(), ("", 0.0))[0],
            quantity_edit.value(), part_map.get(part_combo.currentData(), ("", 0.0))[1],
            labor_combo.currentData(), labor_map.get(labor_combo.currentData(), ("", 0.0))[0],
            labor_map.get(labor_combo.currentData(), ("", 0.0))[1]
        ))
        save_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; }")
        layout.addWidget(save_button)

        dialog.setLayout(layout)
        dialog.exec_()

    def saveEditedPartDetail(self, dialog, row, noidung, maphutung, tenphutung, quantity, giaban, matiencong, tentiencong, giatien):
        """Lưu thông tin phụ tùng đã chỉnh sửa vào bảng"""
        self.table.setItem(row, 1, QtWidgets.QTableWidgetItem(noidung))
        self.table.setItem(row, 2, QtWidgets.QTableWidgetItem(f"{maphutung} - {tenphutung}"))
        self.table.setItem(row, 3, QtWidgets.QTableWidgetItem(str(quantity)))
        self.table.setItem(row, 4, QtWidgets.QTableWidgetItem(f"{giaban:,.0f} VNĐ"))
        self.table.setItem(row, 5, QtWidgets.QTableWidgetItem(f"{matiencong} - {tentiencong} - {giatien}"))
        total_cost_item = quantity * giaban + giatien
        self.table.setItem(row, 6, QtWidgets.QTableWidgetItem(f"{total_cost_item:,.0f} VNĐ"))
        dialog.accept()
        
        self.updateTotalCostLabel()
        self.setTableItemFlags() 
        self.setDirty() 

    def addPart(self):
        """Mở hộp thoại để thêm phụ tùng mới (cho chế độ tạo mới phiếu) """
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("Thêm phụ tùng")
        layout = QtWidgets.QFormLayout()

        # ComboBox cho phụ tùng
        part_combo = QtWidgets.QComboBox()
        part_map = {}  # MAPHUTUNG -> (TENPHUTUNG, GIABAN)
        query = QtSql.QSqlQuery("SELECT MAPHUTUNG, TENPHUTUNG, GIABAN FROM PHUTUNG ORDER BY MAPHUTUNG")
        while query.next():
            maphutung = query.value(0)
            tenphutung = query.value(1)
            giaban = query.value(2)
            display_text = f"{maphutung} - {tenphutung}"
            part_combo.addItem(display_text, maphutung)
            part_map[maphutung] = (tenphutung, giaban)

        # Đơn giá: readonly, tự động cập nhật khi chọn phụ tùng
        unit_price = QtWidgets.QLineEdit()
        unit_price.setReadOnly(True)
        def update_unit_price():
            maphutung = part_combo.currentData()
            giaban = part_map[maphutung][1]
            unit_price.setText(str(giaban))
        part_combo.currentIndexChanged.connect(update_unit_price)
        update_unit_price()

        quantity = QtWidgets.QSpinBox()

        # ComboBox cho tiền công
        labor_combo = QtWidgets.QComboBox()
        labor_map = {}  # MATIENCONG -> (TENTIENCONG, GIATIEN)
        query2 = QtSql.QSqlQuery("SELECT MATIENCONG, TENTIENCONG, GIATIEN FROM TIENCONG ORDER BY MATIENCONG")
        while query2.next():
            matiencong = query2.value(0)
            tentiencong = query2.value(1)
            giatien = query2.value(2)
            display_text = f"{matiencong} - {tentiencong} - {giatien}"
            labor_combo.addItem(display_text, matiencong)
            labor_map[matiencong] = (tentiencong, giatien)

        layout.addRow("Phụ tùng:", part_combo)
        layout.addRow("Số lượng:", quantity)
        layout.addRow("Đơn giá:", unit_price)
        layout.addRow("Tiền công:", labor_combo)

        submit_button = QtWidgets.QPushButton("Thêm")
        submit_button.clicked.connect(lambda: self.savePart(
            dialog, part_combo.currentData(), part_map[part_combo.currentData()][0], quantity.value(),
            part_map[part_combo.currentData()][1],
            labor_combo.currentData(), labor_map[labor_combo.currentData()][0],
            labor_map[labor_combo.currentData()][1],
            ""  # noidung
        ))
        submit_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; }")
        layout.addWidget(submit_button)

        dialog.setLayout(layout)
        dialog.exec_()

    def savePart(self, dialog, maphutung, tenphutung, quantity, giaban, matiencong, tentiencong, giatien, noidung):
        """Lưu thông tin phụ tùng vào bảng (khi tạo mới phiếu) """
        
        for row_idx in range(self.table.rowCount()):
            existing_part_info = self.table.item(row_idx, 2).text() # Column 2 is "Vật tư phụ tùng"
            existing_maphutung = existing_part_info.split(' - ')[0]
            if existing_maphutung == str(maphutung):
                QtWidgets.QMessageBox.warning(self, "Cảnh báo", f"Phụ tùng '{tenphutung}' đã có trong phiếu. Vui lòng chỉnh sửa số lượng nếu cần.")
                dialog.reject() # Close dialog without adding
                return

        
        query_check_stock = QtSql.QSqlQuery()
        query_check_stock.prepare("SELECT SOLUONG FROM PHUTUNG WHERE MAPHUTUNG = ?")
        query_check_stock.addBindValue(maphutung)
        if not query_check_stock.exec_():
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Không thể kiểm tra số lượng phụ tùng trong kho: {query_check_stock.lastError().text()}")
            return
        
        available_quantity = 0
        if query_check_stock.next():
            available_quantity = query_check_stock.value(0)

        if quantity > available_quantity:
            QtWidgets.QMessageBox.warning(self, "Lỗi nhập liệu", f"Số lượng phụ tùng '{tenphutung}' bạn nhập ({quantity}) vượt quá số lượng hiện có trong kho ({available_quantity}).")
            return

        row_position = self.table.rowCount()
        self.table.insertRow(row_position)
        self.table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(row_position + 1)))
        self.table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(noidung))
        self.table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(f"{maphutung} - {tenphutung}"))
        self.table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(str(quantity)))
        self.table.setItem(row_position, 4, QtWidgets.QTableWidgetItem(f"{giaban:,.0f} VNĐ"))
        self.table.setItem(row_position, 5, QtWidgets.QTableWidgetItem(f"{matiencong} - {tentiencong} - {giatien}"))
        total_cost = quantity * giaban + giatien
        self.table.setItem(row_position, 6, QtWidgets.QTableWidgetItem(f"{total_cost:,.0f} VNĐ"))
        
        
        self.addEditButtonToRow(row_position)

        dialog.accept()
       
        self.updateTotalCostLabel()
        self.setTableItemFlags() 
        self.setDirty() 

    def canCloseTicket(self):
        if self.is_dirty:
            reply_dialog = QtWidgets.QMessageBox(self)
            reply_dialog.setWindowTitle("Lưu thay đổi")
            reply_dialog.setText("Phiếu sửa chữa chưa được lưu. Bạn có muốn lưu các thay đổi không?")
            reply_dialog.setIcon(QtWidgets.QMessageBox.Question)

            save_button = reply_dialog.addButton("Lưu", QtWidgets.QMessageBox.AcceptRole)
            discard_button = reply_dialog.addButton("Bỏ qua", QtWidgets.QMessageBox.RejectRole)
            cancel_button = reply_dialog.addButton("Hủy", QtWidgets.QMessageBox.DestructiveRole)
            
           
            reply_dialog.setEscapeButton(cancel_button)
            
            
            save_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; }")
            discard_button.setStyleSheet("QPushButton { background-color: #FF9800; color: white; }")
            cancel_button.setStyleSheet("QPushButton { background-color: #607D8B; color: white; }")

            reply_dialog.exec_()

            clicked_button = reply_dialog.clickedButton()

            if clicked_button == save_button:
                try:
                    self.submitTicket()
                    result = not self.is_dirty
                    return result
                except Exception:
                    return False
            elif clicked_button == discard_button:
                return True
            else:
                return False
        else:
            return True

    def closeEvent(self, event):
        if self.canCloseTicket():
            event.accept()
        else:
            event.ignore()

    def deletePartFromTable(self):
       
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn ít nhất một phụ tùng để xóa!")
            return

        reply_dialog = QtWidgets.QMessageBox(self)
        reply_dialog.setWindowTitle("Xác nhận xóa")
        reply_dialog.setText(f"Bạn có chắc muốn xóa {len(selected_rows)} phụ tùng đã chọn khỏi phiếu sửa chữa này không?")
        reply_dialog.setIcon(QtWidgets.QMessageBox.Question)

        yes_button = reply_dialog.addButton("Có", QtWidgets.QMessageBox.YesRole)
        no_button = reply_dialog.addButton("Không", QtWidgets.QMessageBox.NoRole)
        
        reply_dialog.exec_()

        if reply_dialog.clickedButton() == yes_button:
            
            for row_index in sorted([index.row() for index in selected_rows], reverse=True):
                self.table.removeRow(row_index)
            self.updateTotalCostLabel()
            self.setDirty() 