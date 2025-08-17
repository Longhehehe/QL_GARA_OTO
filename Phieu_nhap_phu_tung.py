from PyQt5 import QtWidgets, QtGui, QtSql
from PyQt5.QtPrintSupport import QPrinter, QPrintDialog
from PyQt5.QtSql import QSqlQuery
from PyQt5.QtCore import QDate, pyqtSignal
import re

class EditImportTicketDialog(QtWidgets.QDialog):
    def __init__(self, parent=None, maphieunhap=None):
        super().__init__(parent)
        self.setWindowTitle(f"Sửa phiếu nhập #{maphieunhap}")
        self.resize(800, 600)
        self.is_dirty = False
        self.maphieunhap = maphieunhap

        self.initUI()
        self.loadImportTicketData(maphieunhap)

    def initUI(self):
        
        self.setStyleSheet("""
            QGroupBox {
                font-size: 18px;
                font-weight: bold;
            }
            QLabel, QRadioButton {
                font-size: 17px;
            }
            QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox, QSpinBox {
                font-size: 17px;
                padding: 5px;
            }
            QPushButton {
                font-size: 17px;
                font-weight: bold;
                padding: 10px 16px;
            }
            QTableWidget {
                font-size: 17px;
            }
            QHeaderView::section {
                font-size: 17px;
                font-weight: bold;
                padding: 5px;
            }
        """)
        layout = QtWidgets.QVBoxLayout()

        # Bảng chi tiết phiếu nhập (now self.table inside this dialog)
        self.table = QtWidgets.QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels([
            "Mã phụ tùng", "Tên phụ tùng", "Số lượng",
            "Giá nhập", "Ngày nhập", "Mô tả"
        ])
        
        # Thiết lập độ rộng cột cho bảng trong dialog chỉnh sửa
        self.table.setColumnWidth(0, 120)  # Mã phụ tùng
        self.table.setColumnWidth(1, 200)  # Tên phụ tùng
        self.table.setColumnWidth(2, 100)  # Số lượng
        self.table.setColumnWidth(3, 120)  # Giá nhập
        self.table.setColumnWidth(4, 120)  # Ngày nhập
        self.table.setColumnWidth(5, 200)  # Mô tả
        
        # Thiết lập stretch cho các cột quan trọng
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)  # Tên phụ tùng
        self.table.horizontalHeader().setSectionResizeMode(5, QtWidgets.QHeaderView.Stretch)  # Mô tả
        
        layout.addWidget(self.table)

        # Label hiển thị tổng giá trị
        self.total_value_label = QtWidgets.QLabel("Tổng giá trị: 0")
        layout.addWidget(self.total_value_label)

        # Ngày nhập và ghi chú
        info_layout = QtWidgets.QHBoxLayout()
        import_date_label = QtWidgets.QLabel("Ngày nhập:")
        self.edit_import_date_edit = QtWidgets.QDateEdit()
        self.edit_import_date_edit.setDate(QDate.currentDate())
        info_layout.addWidget(import_date_label)
        info_layout.addWidget(self.edit_import_date_edit)

        note_label = QtWidgets.QLabel("Ghi chú:")
        self.edit_note_edit = QtWidgets.QLineEdit()
        info_layout.addWidget(note_label)
        info_layout.addWidget(self.edit_note_edit)
        layout.addLayout(info_layout)

        
        self.edit_import_date_edit.dateChanged.connect(self.markDirty)
        self.edit_note_edit.textChanged.connect(self.markDirty)

        # Nút thêm, xóa, sửa phụ tùng trong bảng này
        button_layout = QtWidgets.QHBoxLayout()
        add_button = QtWidgets.QPushButton("Thêm phụ tùng")
        add_button.clicked.connect(self.addPartToEditDialog)
        delete_button = QtWidgets.QPushButton("Xóa phụ tùng")
        delete_button.clicked.connect(self.deletePartFromEditDialog)
        edit_button = QtWidgets.QPushButton("Sửa phụ tùng")
        edit_button.clicked.connect(self.editPartInEditDialog)
        button_layout.addWidget(add_button)
        button_layout.addWidget(delete_button)
        button_layout.addWidget(edit_button)
        layout.addLayout(button_layout)

        # Thêm màu cho các nút
        add_button.setStyleSheet("background-color: #4CAF50; color: white; border-radius: 5px;")
        delete_button.setStyleSheet("background-color: #f44336; color: white; border-radius: 5px;")
        edit_button.setStyleSheet("background-color: #008CBA; color: white; border-radius: 5px;")

        # Nút lưu và hủy cho toàn bộ phiếu nhập
        save_button = QtWidgets.QPushButton("Lưu thay đổi")
        save_button.clicked.connect(self.saveChangesAndClose)
        cancel_button = QtWidgets.QPushButton("Hủy")
        cancel_button.clicked.connect(self.reject)
        button_layout2 = QtWidgets.QHBoxLayout()
        button_layout2.addWidget(save_button)
        button_layout2.addWidget(cancel_button)
        layout.addLayout(button_layout2)

        save_button.setStyleSheet("background-color: #4CAF50; color: white; border-radius: 5px;")
        cancel_button.setStyleSheet("background-color: #f0f0f0; color: black; border-radius: 5px;")

        self.setLayout(layout)

    def markDirty(self):
        self.is_dirty = True

    def loadImportTicketData(self, maphieunhap):
        query = QSqlQuery()
        query.prepare("""
            SELECT c.MAPHUTUNG, p.TENPHUTUNG, c.SOLUONGNHAP, c.GIANHAP, pn.NGAYNHAP, c.MOTA, pn.GHICHU
            FROM CHITIETPHIEUNHAP c
            JOIN PHUTUNG p ON c.MAPHUTUNG = p.MAPHUTUNG
            JOIN PHIEUNHAPPHUTUNG pn ON c.MAPHIEUNHAP = pn.MAPHIEUNHAP
            WHERE c.MAPHIEUNHAP = ?
        """)
        query.addBindValue(maphieunhap)
        query.exec_()
        
        total_value = 0
        rows_data = []
        while query.next():
            # Chuyển ngày nhập sang dd/MM/yyyy
            ngaynhap_raw = query.value(4)
            if hasattr(ngaynhap_raw, 'toString'):
                ngaynhap_str = ngaynhap_raw.toString('dd/MM/yyyy')
            elif isinstance(ngaynhap_raw, str):
                if len(ngaynhap_raw) == 10 and ngaynhap_raw[4] == '-' and ngaynhap_raw[7] == '-':
                    y, m, d = ngaynhap_raw.split('-')
                    ngaynhap_str = f"{d}/{m}/{y}"
                elif '--' in ngaynhap_raw:
                    d, m, y = ngaynhap_raw.split('--')
                    ngaynhap_str = f"{d}/{m}/{y}"
                else:
                    ngaynhap_str = ngaynhap_raw
            else:
                ngaynhap_str = str(ngaynhap_raw)
            rows_data.append({
                "MAPHUTUNG": query.value(0),
                "TENPHUTUNG": query.value(1),
                "SOLUONGNHAP": query.value(2),
                "GIANHAP": query.value(3),
                "NGAYNHAP_PHIEU": ngaynhap_str, # Ngày nhập đã chuẩn hóa
                "MOTA_CHI TIET": query.value(5),
                "GHICHU_PHIEU": query.value(6)
            })
            total_value += query.value(2) * query.value(3)

        if rows_data:
            first_row = rows_data[0]
            self.edit_import_date_edit.setDate(QDate.fromString(str(first_row["NGAYNHAP_PHIEU"]), "dd/MM/yyyy"))
            self.edit_note_edit.setText(str(first_row["GHICHU_PHIEU"]))

            for data in rows_data:
                row = self.table.rowCount()
                self.table.insertRow(row)
                self.table.setItem(row, 0, QtWidgets.QTableWidgetItem(str(data["MAPHUTUNG"])))
                self.table.setItem(row, 1, QtWidgets.QTableWidgetItem(str(data["TENPHUTUNG"])))
                self.table.setItem(row, 2, QtWidgets.QTableWidgetItem(str(data["SOLUONGNHAP"])))
                self.table.setItem(row, 3, QtWidgets.QTableWidgetItem(str(data["GIANHAP"])))
                self.table.setItem(row, 4, QtWidgets.QTableWidgetItem(str(data["NGAYNHAP_PHIEU"])))
                self.table.setItem(row, 5, QtWidgets.QTableWidgetItem(str(data["MOTA_CHI TIET"])))
        self.total_value_label.setText(f"Tổng giá trị: {total_value:,.0f} VNĐ")

    def addPartToEditDialog(self):
        add_part_dialog = QtWidgets.QDialog(self)
        add_part_dialog.setWindowTitle("Thêm phụ tùng")
        layout = QtWidgets.QFormLayout()

        part_combo = QtWidgets.QComboBox()
        part_map = {}
        query = QSqlQuery("SELECT MAPHUTUNG, TENPHUTUNG FROM PHUTUNG ORDER BY MAPHUTUNG")
        while query.next():
            maphutung = query.value(0)
            tenphutung = query.value(1)
            display_text = f"{maphutung} - {tenphutung}"
            part_combo.addItem(display_text, maphutung)
            part_map[maphutung] = tenphutung

        quantity = QtWidgets.QSpinBox()
        import_price = QtWidgets.QDoubleSpinBox()
        import_price.setMaximum(100_000_000_000)
        description = QtWidgets.QLineEdit()

        layout.addRow("Phụ tùng:", part_combo)
        layout.addRow("Số lượng:", quantity)
        layout.addRow("Giá nhập:", import_price)
        layout.addRow("Mô tả:", description)

        submit_button = QtWidgets.QPushButton("Thêm")
        submit_button.clicked.connect(lambda: self.savePartToEditTable(
            add_part_dialog, part_combo.currentData(), part_map.get(part_combo.currentData(), ""),
            quantity.value(), import_price.value(),
            QDate.currentDate().toString("yyyy-MM-dd"), description.text() # Ngày nhập là ngày hiện tại của phiếu chính
        ))
        layout.addWidget(submit_button)
        submit_button.setStyleSheet("background-color: #4CAF50; color: white; border-radius: 5px;")

        add_part_dialog.setLayout(layout)
        add_part_dialog.exec_()

    def savePartToEditTable(self, add_part_dialog, part_code, part_name, quantity, import_price, import_date, description):
        # Kiểm tra số lượng tối thiểu
        if quantity < 1:
            QtWidgets.QMessageBox.warning(self, "Lỗi nhập liệu", "Số lượng tối thiểu là 1.")
            return
        # Kiểm tra xem mã phụ tùng đã tồn tại trong bảng (đã thêm vào phiếu nhập) chưa
        for row_idx in range(self.table.rowCount()):
            if self.table.item(row_idx, 0).text() == str(part_code):
                QtWidgets.QMessageBox.warning(self, "Lỗi", "Vật tư phụ tùng này đã có trong danh sách. Vui lòng sửa lại vật tư phụ tùng đã thêm.")
                add_part_dialog.reject() # Đóng dialog thêm phụ tùng mà không lưu
                return
        row_position = self.table.rowCount()
        self.table.insertRow(row_position)
        self.table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(part_code)))
        self.table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(part_name))
        self.table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(str(quantity)))
        self.table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(str(import_price)))
        self.table.setItem(row_position, 4, QtWidgets.QTableWidgetItem(import_date))
        self.table.setItem(row_position, 5, QtWidgets.QTableWidgetItem(description))
        add_part_dialog.accept()
        self.is_dirty = True 
        self.updateTotalValue()

    def deletePartFromEditDialog(self):
        selected = self.table.currentRow()
        if selected < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn phụ tùng để xóa!")
            return

        reply = QtWidgets.QMessageBox.question(
            self,
            "Xác nhận xóa",
            "Bạn có chắc muốn xóa phụ tùng này khỏi danh sách?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        )
        if reply == QtWidgets.QMessageBox.Yes:
            self.table.removeRow(selected)
            self.is_dirty = True 
            
            self.updateTotalValue()

    def editPartInEditDialog(self):
        selected = self.table.currentRow()
        if selected < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn phụ tùng để sửa!")
            return

        edit_part_sub_dialog = QtWidgets.QDialog(self)
        edit_part_sub_dialog.setWindowTitle("Sửa phụ tùng")
        layout = QtWidgets.QFormLayout()

        part_code = self.table.item(selected, 0).text()
        part_name = self.table.item(selected, 1).text()
        quantity = int(self.table.item(selected, 2).text())
        import_price = float(self.table.item(selected, 3).text())
        description = self.table.item(selected, 5).text()

        quantity_edit = QtWidgets.QSpinBox()
        quantity_edit.setValue(quantity)
        import_price_edit = QtWidgets.QDoubleSpinBox()
        import_price_edit.setMaximum(100_000_000_000)
        import_price_edit.setValue(import_price)
        description_edit = QtWidgets.QLineEdit(description)

        layout.addRow("Mã phụ tùng:", QtWidgets.QLabel(part_code))
        layout.addRow("Tên phụ tùng:", QtWidgets.QLabel(part_name))
        layout.addRow("Số lượng:", quantity_edit)
        layout.addRow("Giá nhập:", import_price_edit)
        layout.addRow("Mô tả:", description_edit)

        submit_button = QtWidgets.QPushButton("Lưu")
        submit_button.clicked.connect(lambda: self.saveEditedPartToTable(
            edit_part_sub_dialog, selected, part_code, part_name,
            quantity_edit.value(), import_price_edit.value(),
            self.table.item(selected, 4).text(), description_edit.text()
        ))
        layout.addWidget(submit_button)
        submit_button.setStyleSheet("background-color: #4CAF50; color: white; border-radius: 5px;")

        edit_part_sub_dialog.setLayout(layout)
        edit_part_sub_dialog.exec_()

    def saveEditedPartToTable(self, sub_dialog, row, part_code, part_name, quantity, import_price, import_date, description):
        # Kiểm tra số lượng tối thiểu
        if quantity < 1:
            QtWidgets.QMessageBox.warning(self, "Lỗi nhập liệu", "Số lượng tối thiểu là 1.")
            return
        # Chuyển ngày nhập sang dd/MM/yyyy
        if hasattr(import_date, 'toString'):
            import_date_str = import_date.toString("dd/MM/yyyy")
        elif isinstance(import_date, str):
            if len(import_date) == 10 and import_date[4] == '-' and import_date[7] == '-':
                y, m, d = import_date.split('-')
                import_date_str = f"{d}/{m}/{y}"
            elif '--' in import_date:
                d, m, y = import_date.split('--')
                import_date_str = f"{d}/{m}/{y}"
            else:
                import_date_str = import_date
        else:
            import_date_str = str(import_date)
        # Update the table in this dialog
        self.table.setItem(row, 0, QtWidgets.QTableWidgetItem(part_code))
        self.table.setItem(row, 1, QtWidgets.QTableWidgetItem(part_name))
        self.table.setItem(row, 2, QtWidgets.QTableWidgetItem(str(quantity)))
        self.table.setItem(row, 3, QtWidgets.QTableWidgetItem(str(import_price)))
        self.table.setItem(row, 4, QtWidgets.QTableWidgetItem(import_date_str))
        self.table.setItem(row, 5, QtWidgets.QTableWidgetItem(description))
        sub_dialog.accept()
        self.is_dirty = True
        self.updateTotalValue()

    def calculateTotalValueForTable(self, table):
        total_value = 0
        for r in range(table.rowCount()):
            try:
                qty = int(table.item(r, 2).text())
                price = float(table.item(r, 3).text())
                total_value += qty * price
            except (ValueError, AttributeError):
                continue
        return total_value

    def updateTotalValue(self):
        """Cập nhật tổng giá trị của các phụ tùng trong bảng bên trái (self.table) và hiển thị lên label."""
        total_value = 0
        for row in range(self.table.rowCount()):
            try:
                quantity = int(self.table.item(row, 2).text())
                import_price = float(self.table.item(row, 3).text())
                total_value += quantity * import_price
            except (ValueError, AttributeError):
                continue
        self.total_value_label.setText(f"Tổng giá trị hàng hóa nhập: {total_value:,.0f} VNĐ")
        return total_value

    def saveChangesAndClose(self):
        
        if self.parent() and hasattr(self.parent(), 'saveEditChanges'):
            try:
                self.parent().saveEditChanges(
                    self, 
                    self.table, 
                    self.edit_import_date_edit.date().toString("yyyy-MM-dd"), 
                    self.edit_note_edit.text(), 
                    self.maphieunhap
                )
                if not self.is_dirty: 
                    self.accept() 
            except Exception as e:
                QtWidgets.QMessageBox.warning(self, "Lỗi khi lưu thay đổi", str(e))
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể lưu thay đổi. Đối tượng cha không hợp lệ.")

    def closeEvent(self, event):
        if self.is_dirty:
            reply = QtWidgets.QMessageBox.question(self, "Lưu thay đổi",
                "Phiếu nhập đã có thay đổi chưa lưu. Bạn có muốn lưu các thay đổi này không?",
                QtWidgets.QMessageBox.Save | QtWidgets.QMessageBox.Discard | QtWidgets.QMessageBox.Cancel)
            if reply == QtWidgets.QMessageBox.Save:
                try:
                    self.saveChangesAndClose() 
                    if not self.is_dirty: 
                        event.accept()
                    else:
                        event.ignore() 
                except Exception as e:
                    QtWidgets.QMessageBox.warning(self, "Lỗi khi lưu", str(e))
                    event.ignore() 
            elif reply == QtWidgets.QMessageBox.Discard:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

class CreateImportTicket(QtWidgets.QDialog):
    """
    Đây là lớp chính quản lý giao diện và logic cho tab "Phiếu nhập phụ tùng".
    Nó cho phép người dùng tạo, xem, sửa, xóa phiếu nhập phụ tùng và quản lý chi tiết phụ tùng trong từng phiếu.
    """
    # Signal được phát ra khi một phiếu nhập phụ tùng bị xóa (hoặc sửa đổi)
    importTicketDeleted = pyqtSignal()

    def __init__(self, parent=None):
        """
        Hàm khởi tạo của lớp CreateImportTicket.
        Thiết lập tiêu đề cửa sổ, kích thước và vô hiệu hóa trigger SQL Server tạm thời.
        """
        super().__init__(parent)
        self.setWindowTitle("Phiếu nhập phụ tùng")
        self.resize(1200, 400)
        # Thuộc tính này giữ tham chiếu đến dialog chỉnh sửa phiếu nhập đang mở (nếu có)
        self.current_edit_dialog = None
        # Vô hiệu hóa trigger TRG_CHITIETPHIEUNHAP_INSERT trên SQL Server
        # để ngăn chặn việc cập nhật số lượng phụ tùng hai lần khi chèn chi tiết phiếu nhập.
        # Trigger này sẽ được bật lại khi dialog đóng.
        query = QSqlQuery()
        query.exec_("DISABLE TRIGGER TRG_CHITIETPHIEUNHAP_INSERT ON CHITIETPHIEUNHAP")
        self.initUI()

    def __del__(self):
        """
        Hàm được gọi khi đối tượng CreateImportTicket bị hủy (dialog đóng).
        Đảm bảo trigger SQL Server TRG_CHITIETPHIEUNHAP_INSERT được bật lại.
        """
        # Bật lại trigger khi đối tượng bị hủy
        query = QSqlQuery()
        query.exec_("ENABLE TRIGGER TRG_CHITIETPHIEUNHAP_INSERT ON CHITIETPHIEUNHAP")

    def initUI(self):
        """
        Khởi tạo giao diện người dùng cho dialog Phiếu nhập phụ tùng.
        Gồm hai phần chính: bên trái để tạo/chỉnh sửa phiếu nhập, bên phải để quản lý danh sách phiếu nhập.
        """
        # Set a global stylesheet for this widget to increase font sizes
        self.setStyleSheet("""
            QGroupBox {
                font-size: 18px;
                font-weight: bold;
            }
            QLabel, QRadioButton {
                font-size: 17px;
            }
            QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox, QSpinBox {
                font-size: 17px;
                padding: 5px;
            }
            QPushButton {
                font-size: 17px;
                font-weight: bold;
                padding: 10px 16px;
            }
            QTableWidget {
                font-size: 17px;
            }
            QHeaderView::section {
                font-size: 17px;
                font-weight: bold;
                padding: 5px;
            }
        """)

        # Layout chính của tab
        main_layout = QtWidgets.QHBoxLayout(self)
        left_layout = QtWidgets.QVBoxLayout()
        right_layout = QtWidgets.QVBoxLayout()

        # Bảng hiển thị danh sách phụ tùng của phiếu nhập hiện tại (bên trái)
        self.table = QtWidgets.QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "Mã phụ tùng", "Tên phụ tùng", "Số lượng",
            "Giá nhập", "Ngày nhập", "Mô tả", "Hành động" # Cột "Hành động" chứa nút "Sửa"
        ])
        
        # Thiết lập độ rộng cột cho bảng chính
        self.table.setColumnWidth(0, 120)  # Mã phụ tùng
        self.table.setColumnWidth(1, 200)  # Tên phụ tùng
        self.table.setColumnWidth(2, 100)  # Số lượng
        self.table.setColumnWidth(3, 120)  # Giá nhập
        self.table.setColumnWidth(4, 120)  # Ngày nhập
        self.table.setColumnWidth(5, 200)  # Mô tả
        self.table.setColumnWidth(6, 150)  # Hành động - tăng độ rộng để hiển thị đầy đủ nút
        
        # Thiết lập stretch cho các cột quan trọng
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)  # Tên phụ tùng
        self.table.horizontalHeader().setSectionResizeMode(5, QtWidgets.QHeaderView.Stretch)  # Mô tả
        
        left_layout.addWidget(self.table)

        # Vùng nhập liệu ghi chú cho phiếu nhập
        note_layout = QtWidgets.QHBoxLayout()
        note_label = QtWidgets.QLabel("Ghi chú phiếu nhập:")
        self.note_edit = QtWidgets.QLineEdit()
        note_layout.addWidget(note_label)
        note_layout.addWidget(self.note_edit)
        left_layout.addLayout(note_layout)

        # Layout chứa các nút "Thêm phụ tùng" và "Xóa phụ tùng" (áp dụng cho bảng bên trái)
        button_layout = QtWidgets.QHBoxLayout()
        add_part_button = QtWidgets.QPushButton("Thêm phụ tùng")
        add_part_button.clicked.connect(self.addPart)
        button_layout.addWidget(add_part_button)
        delete_part_button = QtWidgets.QPushButton("Xóa phụ tùng")
        delete_part_button.clicked.connect(self.deleteSelectedPart)
        button_layout.addWidget(delete_part_button)
        left_layout.addLayout(button_layout)

        add_part_button.setStyleSheet("background-color: #4CAF50; color: white; border-radius: 5px;")
        delete_part_button.setStyleSheet("background-color: #f44336; color: white; border-radius: 5px;")

        # Nút "In phiếu" cho phiếu nhập hiện tại
        print_button = QtWidgets.QPushButton("In phiếu")
        print_button.clicked.connect(self.printTicket)
        left_layout.addWidget(print_button)
        print_button.setStyleSheet("background-color: #6c757d; color: white; border-radius: 5px;")

        # Nhãn hiển thị tổng giá trị của các phụ tùng trong phiếu nhập hiện tại
        self.total_value_label = QtWidgets.QLabel("Tổng giá trị hàng hóa nhập: ")
        left_layout.addWidget(self.total_value_label)

        # Nút "Lưu" để submit phiếu nhập và chi tiết vào cơ sở dữ liệu
        submit_button = QtWidgets.QPushButton("Lưu")
        submit_button.clicked.connect(self.submitTicket)
        left_layout.addWidget(submit_button)
        submit_button.setStyleSheet("background-color: #4CAF50; color: white; border-radius: 5px;")

        # Bảng hiển thị danh sách tất cả các phiếu nhập đã có (bên phải)
        self.import_list_table = QtWidgets.QTableWidget(0, 4)
        self.import_list_table.setHorizontalHeaderLabels([
            "Mã phiếu nhập", "Ngày nhập", "Tổng giá trị", "Ghi chú"
        ])
        
        # Thiết lập độ rộng cột cho bảng danh sách phiếu nhập
        self.import_list_table.setColumnWidth(0, 120)  # Mã phiếu nhập
        self.import_list_table.setColumnWidth(1, 120)  # Ngày nhập
        self.import_list_table.setColumnWidth(2, 150)  # Tổng giá trị
        self.import_list_table.setColumnWidth(3, 200)  # Ghi chú
        
        # Thiết lập stretch cho cột ghi chú
        self.import_list_table.horizontalHeader().setStretchLastSection(True)
        
        self.import_list_table.setMinimumWidth(400)
        self.loadImportTicketList() # Tải danh sách phiếu nhập khi khởi tạo

        # Các nút chức năng cho danh sách phiếu nhập (bên phải)
        self.delete_import_button = QtWidgets.QPushButton("Xóa phiếu nhập")
        self.delete_import_button.clicked.connect(self.deleteSelectedImportTicket)
        self.detail_import_button = QtWidgets.QPushButton("Xem chi tiết phiếu nhập")
        self.detail_import_button.clicked.connect(self.showImportTicketDetail)
        self.edit_import_button = QtWidgets.QPushButton("Sửa phiếu nhập")
        self.edit_import_button.clicked.connect(self.editImportTicket)

        self.delete_import_button.setStyleSheet("background-color: #f44336; color: white; border-radius: 5px;")
        self.detail_import_button.setStyleSheet("background-color: #008CBA; color: white; border-radius: 5px;")
        self.edit_import_button.setStyleSheet("background-color: #008CBA; color: white; border-radius: 5px;")

        right_layout.addWidget(self.import_list_table)
        right_layout.addWidget(self.delete_import_button)
        right_layout.addWidget(self.detail_import_button)
        right_layout.addWidget(self.edit_import_button)
        right_layout.addStretch()

        main_layout.addLayout(left_layout, stretch=2)
        main_layout.addLayout(right_layout, stretch=1)
        self.setLayout(main_layout)

    def loadImportTicketList(self):
        """
        Tải danh sách các phiếu nhập phụ tùng từ cơ sở dữ liệu và hiển thị lên bảng bên phải (self.import_list_table).
        """
        self.import_list_table.setRowCount(0)
        query = QSqlQuery("SELECT MAPHIEUNHAP, NGAYNHAP, TONGGIATRINHAP, GHICHU FROM PHIEUNHAPPHUTUNG ORDER BY MAPHIEUNHAP DESC")
        while query.next():
            row = self.import_list_table.rowCount()
            self.import_list_table.insertRow(row)
            self.import_list_table.setItem(row, 0, QtWidgets.QTableWidgetItem(str(query.value(0))))
            # Format ngày nhập để hiển thị thân thiện
            ngay = query.value(1)
            if hasattr(ngay, 'toString'):
                ngay_str = ngay.toString('dd/MM/yyyy')
            elif hasattr(ngay, 'strftime'):
                ngay_str = ngay.strftime('%d/%m/%Y')
            elif isinstance(ngay, str):
                ngay_str = ngay[:10]
            else:
                ngay_str = str(ngay)
            self.import_list_table.setItem(row, 1, QtWidgets.QTableWidgetItem(ngay_str))
            # Hiển thị tổng giá trị và ghi chú
            self.import_list_table.setItem(row, 2, QtWidgets.QTableWidgetItem(str(query.value(2))))
            self.import_list_table.setItem(row, 3, QtWidgets.QTableWidgetItem(str(query.value(3))))

    def addPart(self):
        """
        Mở một dialog mới để người dùng thêm thông tin về một phụ tùng.
        Dialog này bao gồm ComboBox để chọn phụ tùng có sẵn, số lượng, giá nhập, ngày nhập và mô tả.
        """
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("Thêm phụ tùng")
        layout = QtWidgets.QFormLayout()

        # ComboBox để chọn phụ tùng từ danh sách có sẵn trong DB
        part_combo = QtWidgets.QComboBox()
        part_map = {}  # Lưu trữ ánh xạ mã phụ tùng tới tên và mã nhà sản xuất
        query = QSqlQuery("SELECT MAPHUTUNG, TENPHUTUNG, MANHASANXUAT FROM PHUTUNG ORDER BY MAPHUTUNG")
        while query.next():
            maphutung = query.value(0)
            tenphutung = query.value(1)
            manhasanxuat = query.value(2)
            display_text = f"{maphutung} - {tenphutung}"
            part_combo.addItem(display_text, maphutung)
            part_map[maphutung] = (tenphutung, manhasanxuat)

        # Các trường nhập liệu cho số lượng, giá nhập, ngày nhập, mô tả
        quantity = QtWidgets.QSpinBox()
        import_price = QtWidgets.QDoubleSpinBox()
        import_price.setMaximum(100_000_000_000)
        import_date = QtWidgets.QDateEdit()
        import_date.setDate(QDate.currentDate())
        description = QtWidgets.QLineEdit()

        layout.addRow("Phụ tùng:", part_combo)
        layout.addRow("Số lượng:", quantity)
        layout.addRow("Giá nhập:", import_price)
        layout.addRow("Ngày nhập:", import_date)
        layout.addRow("Mô tả:", description)

        # Nút "Thêm" để lưu thông tin phụ tùng vào bảng (chưa lưu vào DB)
        submit_button = QtWidgets.QPushButton("Thêm")
        submit_button.clicked.connect(lambda: self.savePart(
            dialog, part_combo.currentData(), part_map.get(part_combo.currentData(), ("", ""))[0], quantity.value(),
            import_price.value(),
            import_date.date().toString("yyyy-MM-dd"), description.text()
        ))
        layout.addWidget(submit_button)
        submit_button.setStyleSheet("background-color: #4CAF50; color: white; border-radius: 5px;")

        dialog.setLayout(layout)
        dialog.exec_()

    def deleteSelectedPart(self):
        """
        Xóa phụ tùng đã chọn khỏi bảng bên trái (self.table).
        Hành động này chỉ xóa khỏi danh sách tạm thời, chưa tác động đến cơ sở dữ liệu.
        """
        selected = self.table.currentRow()
        if selected < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn phụ tùng để xóa!")
            return
        reply = QtWidgets.QMessageBox.question(
            self,
            "Xác nhận xóa",
            "Bạn có chắc muốn xóa phụ tùng này khỏi danh sách nhập?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        )
        if reply == QtWidgets.QMessageBox.Yes:
            self.table.removeRow(selected)
            self.is_dirty = True # Mark this dialog as dirty
            
            self.updateTotalValue()

    def savePart(self, dialog, part_code, part_name, quantity, import_price, import_date, description):
        # Kiểm tra số lượng > 0
        if quantity <= 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi nhập liệu", "Số lượng phải lớn hơn 0.")
            return
        for row in range(self.table.rowCount()):
            if self.table.item(row, 0).text() == str(part_code):
                QtWidgets.QMessageBox.warning(self, "Lỗi", "Vật tư phụ tùng này đã có trong danh sách. Vui lòng sửa lại vật tư phụ tùng đã thêm.")
                dialog.reject()
                return
        # Đảm bảo ngày nhập là chuỗi dd--MM--yyyy để hiển thị
        if hasattr(import_date, 'toString'):
            import_date_str = import_date.toString("dd--MM--yyyy")
        else:
            import_date_str = str(import_date)
        row_position = self.table.rowCount()
        self.table.insertRow(row_position)
        self.table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(part_code)))
        self.table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(part_name))
        self.table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(str(quantity)))
        self.table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(str(import_price)))
        self.table.setItem(row_position, 4, QtWidgets.QTableWidgetItem(import_date_str))
        self.table.setItem(row_position, 5, QtWidgets.QTableWidgetItem(description))
        self.addEditButtonToRow(row_position)
        dialog.accept()
        self.is_dirty = True
        self.updateTotalValue()

    def addEditButtonToRow(self, row_position):
        """
        Thêm nút "Sửa" vào cột "Hành động" của một hàng cụ thể trong bảng phụ tùng (bên trái).
        """
        edit_button = QtWidgets.QPushButton("Sửa")
        # Thêm style cho nút để đảm bảo hiển thị đẹp
        edit_button.setStyleSheet("""
            QPushButton {
                background-color: #008CBA;
                color: white;
                border: none;
                padding: 8px 12px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 14px;
                min-width: 60px;
            }
            QPushButton:hover {
                background-color: #007399;
            }
            QPushButton:pressed {
                background-color: #005f7f;
            }
        """)
        # Kết nối nút "Sửa" với hàm editPartInMainTable, truyền vào chỉ số hàng
        edit_button.clicked.connect(lambda: self.editPartInMainTable(row_position))
        self.table.setCellWidget(row_position, 6, edit_button)

    def editPartInMainTable(self, row):
        """
        Mở một dialog để chỉnh sửa thông tin của một phụ tùng đã có trong bảng bên trái.
        """
        # Lấy dữ liệu hiện tại của phụ tùng từ hàng được chọn
        part_code = self.table.item(row, 0).text()
        part_name = self.table.item(row, 1).text()
        quantity = int(self.table.item(row, 2).text())
        import_price = float(self.table.item(row, 3).text())
        description = self.table.item(row, 5).text()

        # Tạo dialog chỉnh sửa phụ tùng
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle(f"Sửa phụ tùng {part_name}")
        layout = QtWidgets.QFormLayout()

        # Hiển thị mã và tên phụ tùng (chỉ đọc)
        layout.addRow("Mã phụ tùng:", QtWidgets.QLabel(part_code))
        layout.addRow("Tên phụ tùng:", QtWidgets.QLabel(part_name))

        # Các trường nhập liệu có thể chỉnh sửa: số lượng, giá nhập, mô tả
        quantity_edit = QtWidgets.QSpinBox()
        quantity_edit.setMaximum(1_000_000) # Đặt giá trị tối đa hợp lý
        quantity_edit.setValue(quantity)

        import_price_edit = QtWidgets.QDoubleSpinBox()
        import_price_edit.setMaximum(100_000_000_000.00) # Đặt giá trị tối đa hợp lý
        import_price_edit.setDecimals(0) # Chỉ cho phép số nguyên nếu tiền tệ là VND
        import_price_edit.setValue(import_price)

        description_edit = QtWidgets.QLineEdit(description)

        layout.addRow("Số lượng:", quantity_edit)
        layout.addRow("Giá nhập:", import_price_edit)
        layout.addRow("Mô tả:", description_edit)

        # Nút "Lưu thay đổi" để cập nhật thông tin phụ tùng trong bảng
        submit_button = QtWidgets.QPushButton("Lưu thay đổi")
        submit_button.clicked.connect(lambda: self.updatePartInMainTable(
            dialog, row, part_code, part_name,
            quantity_edit.value(), import_price_edit.value(),
            self.table.item(row, 4).text(), description_edit.text()
        ))
        layout.addWidget(submit_button)
        submit_button.setStyleSheet("background-color: #4CAF50; color: white; border-radius: 5px;")

        dialog.setLayout(layout)
        dialog.exec_()

    def updatePartInMainTable(self, sub_dialog, row, part_code, part_name, quantity, import_price, import_date, description):
        if quantity < 1:
            QtWidgets.QMessageBox.warning(self, "Lỗi nhập liệu", "Số lượng tối thiểu là 1.")
            return
        # Chuyển ngày nhập sang dd/MM/yyyy
        if hasattr(import_date, 'toString'):
            import_date_str = import_date.toString("dd/MM/yyyy")
        elif isinstance(import_date, str):
            if len(import_date) == 10 and import_date[4] == '-' and import_date[7] == '-':
                y, m, d = import_date.split('-')
                import_date_str = f"{d}/{m}/{y}"
            elif '--' in import_date:
                d, m, y = import_date.split('--')
                import_date_str = f"{d}/{m}/{y}"
            else:
                import_date_str = import_date
        else:
            import_date_str = str(import_date)
        self.table.setItem(row, 0, QtWidgets.QTableWidgetItem(part_code))
        self.table.setItem(row, 1, QtWidgets.QTableWidgetItem(part_name))
        self.table.setItem(row, 2, QtWidgets.QTableWidgetItem(str(quantity)))
        self.table.setItem(row, 3, QtWidgets.QTableWidgetItem(str(import_price)))
        self.table.setItem(row, 4, QtWidgets.QTableWidgetItem(import_date_str))
        self.table.setItem(row, 5, QtWidgets.QTableWidgetItem(description))
        sub_dialog.accept()
        self.is_dirty = True
        self.updateTotalValue()

    def submitTicket(self):
        """
        Lưu phiếu nhập phụ tùng và các chi tiết phụ tùng vào cơ sở dữ liệu.
        Hàm này thực hiện một giao dịch (transaction) để đảm bảo tính toàn vẹn dữ liệu.
        Nó sẽ: kiểm tra dữ liệu, tạo mã phiếu mới, tính tổng giá trị, chèn vào PHIEUNHAPPHUTUNG, 
        chèn vào CHITIETPHIEUNHAP, và cập nhật số lượng tồn kho PHUTUNG.
        """
        if self.table.rowCount() == 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Chưa có phụ tùng nào để lưu!")
            return

        db = QtSql.QSqlDatabase.database()
        if not db.transaction():
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể bắt đầu giao dịch!")
            return

        try:
            query = QSqlQuery()
            query.exec_("SELECT ISNULL(MAX(MAPHIEUNHAP), 0) + 1 FROM PHIEUNHAPPHUTUNG")
            query.next()
            maphieunhap = query.value(0)
            
            # Lấy ngày nhập chung cho toàn bộ phiếu (sử dụng ngày của phụ tùng đầu tiên hoặc ngày hiện tại)
            ngaynhap = self.table.item(0, 4).text() if self.table.item(0, 4) else QDate.currentDate().toString("yyyy-MM-dd")
            ngaynhap_sql = self.to_sql_date(ngaynhap)
            if not ngaynhap_sql:
                QtWidgets.QMessageBox.warning(self, "Lỗi", f"Ngày nhập không hợp lệ: {ngaynhap}")
                db.rollback()
                return
                
            tonggiatrinhap = 0
            ghichu = self.note_edit.text()

            for row in range(self.table.rowCount()):
                try:
                    soluong = int(self.table.item(row, 2).text())
                    gianhap = float(self.table.item(row, 3).text())
                    tonggiatrinhap += soluong * gianhap
                except Exception:
                    pass

            # Lưu phiếu nhập chính
            query2 = QSqlQuery()
            query2.prepare("""
                INSERT INTO PHIEUNHAPPHUTUNG (MAPHIEUNHAP, NGAYNHAP, TONGGIATRINHAP, GHICHU)
                VALUES (?, ?, ?, ?)
            """)
            query2.addBindValue(maphieunhap)
            query2.addBindValue(ngaynhap_sql)
            query2.addBindValue(tonggiatrinhap)
            query2.addBindValue(ghichu)
            
            if not query2.exec_():
                raise Exception("Không thể lưu phiếu nhập!")

            # Lưu chi tiết phiếu nhập (không có ngày nhập riêng cho từng dòng)
            for row in range(self.table.rowCount()):
                maphutung = self.table.item(row, 0).text()
                soluong = int(self.table.item(row, 2).text())
                gianhap = float(self.table.item(row, 3).text())
                mota = self.table.item(row, 5).text()

                query3 = QSqlQuery()
                query3.prepare("""
                    INSERT INTO CHITIETPHIEUNHAP (MAPHIEUNHAP, MAPHUTUNG, SOLUONGNHAP, GIANHAP, MOTA)
                    VALUES (?, ?, ?, ?, ?)
                """)
                query3.addBindValue(maphieunhap)
                query3.addBindValue(maphutung)
                query3.addBindValue(soluong)
                query3.addBindValue(gianhap)
                query3.addBindValue(mota)
                
                if not query3.exec_():
                    raise Exception(f"Không thể lưu chi tiết phụ tùng mới cho dòng {row+1}!")

                # Cập nhật số lượng tồn kho
                query4 = QSqlQuery()
                query4.prepare("""
                    UPDATE PHUTUNG 
                    SET SOLUONG = SOLUONG + ? 
                    WHERE MAPHUTUNG = ?
                """)
                query4.addBindValue(soluong)
                query4.addBindValue(maphutung)
                
                if not query4.exec_():
                    raise Exception(f"Không thể cập nhật số lượng phụ tùng dòng {row+1}!")

            if not db.commit():
                raise Exception("Không thể hoàn tất giao dịch!")

            QtWidgets.QMessageBox.information(self, "Thành công", f"Đã lưu phiếu nhập #{maphieunhap} thành công!")
            self.table.setRowCount(0)
            self.updateTotalValue()
            self.note_edit.clear()
            self.loadImportTicketList()
            self.importTicketDeleted.emit()

        except Exception as e:
            db.rollback()
            QtWidgets.QMessageBox.warning(self, "Lỗi", str(e))

    def printTicket(self):
       
        printer = QPrinter(QPrinter.HighResolution)
        dialog = QPrintDialog(printer, self)
        if dialog.exec_() == QPrintDialog.Accepted:
            self.renderToPrinter(printer)

    def renderToPrinter(self, printer):
        
        painter = QtGui.QPainter(printer)
        screen_pixmap = self.grab()
        painter.drawPixmap(10, 10, screen_pixmap)
        painter.end()

    def deleteSelectedImportTicket(self):
        selected = self.import_list_table.currentRow()
        if selected < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn phiếu nhập để xóa!")
            return

        maphieunhap = self.import_list_table.item(selected, 0).text()
        reply = QtWidgets.QMessageBox.question(
            self,
            "Xác nhận xóa",
            f"Bạn có chắc muốn xóa phiếu nhập #{maphieunhap}?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        )

        if reply == QtWidgets.QMessageBox.Yes:
            
            db = QtSql.QSqlDatabase.database()
            if not db.transaction():
                QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể bắt đầu giao dịch!")
                return

            try:
                
                query_get_details = QSqlQuery()
                query_get_details.prepare("""
                    SELECT c.MAPHUTUNG, c.SOLUONGNHAP, p.SOLUONG as SOLUONGHIENTAI
                    FROM CHITIETPHIEUNHAP c
                    JOIN PHUTUNG p ON c.MAPHUTUNG = p.MAPHUTUNG
                    WHERE c.MAPHIEUNHAP = ?
                """)
                query_get_details.addBindValue(maphieunhap)
                
                if not query_get_details.exec_():
                    raise Exception("Không thể lấy thông tin chi tiết phiếu nhập!")

               
                while query_get_details.next():
                    maphutung = query_get_details.value(0)
                    soluongnhap = query_get_details.value(1)
                    soluonghientai = query_get_details.value(2)

                    
                    if (soluonghientai - soluongnhap) < 0:
                        raise Exception(f"Không thể xóa phiếu nhập vì số lượng phụ tùng trong kho ({soluonghientai}) nhỏ hơn số lượng nhập ({soluongnhap})!")

                    
                    query_update = QSqlQuery()
                    query_update.prepare("""
                        UPDATE PHUTUNG 
                        SET SOLUONG = SOLUONG - ? 
                        WHERE MAPHUTUNG = ?
                    """)
                    query_update.addBindValue(soluongnhap)
                    query_update.addBindValue(maphutung)
                    
                    if not query_update.exec_():
                        raise Exception(f"Không thể cập nhật số lượng phụ tùng!")

                
                query1 = QSqlQuery()
                query1.prepare("DELETE FROM CHITIETPHIEUNHAP WHERE MAPHIEUNHAP = ?")
                query1.addBindValue(maphieunhap)
                
                if not query1.exec_():
                    raise Exception("Không thể xóa chi tiết phiếu nhập!")

               
                query2 = QSqlQuery()
                query2.prepare("DELETE FROM PHIEUNHAPPHUTUNG WHERE MAPHIEUNHAP = ?")
                query2.addBindValue(maphieunhap)
                
                if not query2.exec_():
                    raise Exception("Không thể xóa phiếu nhập!")

                
                if not db.commit():
                    raise Exception("Không thể hoàn tất giao dịch!")

                QtWidgets.QMessageBox.information(self, "Thành công", f"Đã xóa phiếu nhập #{maphieunhap}!")
                self.loadImportTicketList()
                
                
                self.importTicketDeleted.emit()

            except Exception as e:
                db.rollback()
                QtWidgets.QMessageBox.warning(self, "Lỗi", str(e))

    def showImportTicketDetail(self):
        """Hiển thị chi tiết một phiếu nhập trong một dialog riêng."""
        selected = self.import_list_table.currentRow()
        if selected < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn phiếu nhập để xem chi tiết!")
            return

        maphieunhap = self.import_list_table.item(selected, 0).text()

        detail_dialog = QtWidgets.QDialog(self)
        detail_dialog.setWindowTitle(f"Chi tiết phiếu nhập #{maphieunhap}")
        detail_dialog.resize(1000, 600)  

        
        detail_dialog.setStyleSheet(self.styleSheet())

        layout = QtWidgets.QVBoxLayout()
        detail_table = QtWidgets.QTableWidget(0, 5)
        detail_table.setHorizontalHeaderLabels(["Mã phụ tùng", "Tên phụ tùng", "Số lượng nhập", "Giá nhập", "Mô tả"])
        # Lấy dữ liệu chi tiết phiếu nhập
        query = QSqlQuery()
        query.prepare("""
            SELECT c.MAPHUTUNG, p.TENPHUTUNG, c.SOLUONGNHAP, c.GIANHAP, c.MOTA
            FROM CHITIETPHIEUNHAP c
            JOIN PHUTUNG p ON c.MAPHUTUNG = p.MAPHUTUNG
            WHERE c.MAPHIEUNHAP = ?
        """)
        query.addBindValue(maphieunhap)
        query.exec_()
        while query.next():
            row = detail_table.rowCount()
            detail_table.insertRow(row)
            detail_table.setItem(row, 0, QtWidgets.QTableWidgetItem(str(query.value(0))))
            detail_table.setItem(row, 1, QtWidgets.QTableWidgetItem(str(query.value(1))))
            detail_table.setItem(row, 2, QtWidgets.QTableWidgetItem(str(query.value(2))))
            detail_table.setItem(row, 3, QtWidgets.QTableWidgetItem(str(query.value(3))))
            detail_table.setItem(row, 4, QtWidgets.QTableWidgetItem(str(query.value(4))))
        detail_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers) 
        layout.addWidget(detail_table)
        
        
        close_button = QtWidgets.QPushButton("Đóng")
        close_button.clicked.connect(detail_dialog.accept)
        close_button.setStyleSheet("background-color: #6c757d; color: white;")
        layout.addWidget(close_button)

        detail_dialog.setLayout(layout)
        detail_dialog.exec_()

    def editImportTicket(self):
        selected = self.import_list_table.currentRow()
        if selected < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn phiếu nhập để sửa!")
            return

        maphieunhap = self.import_list_table.item(selected, 0).text()
        
        
        dialog = EditImportTicketDialog(self, maphieunhap=maphieunhap)
        dialog.exec_()

    def canCloseTicket(self): 
        event = QtGui.QCloseEvent()
        self.closeEvent(event) 
        return event.isAccepted()

    def closeEvent(self, event): 
        if self.current_edit_dialog:
            
            self.current_edit_dialog.close() 
           
            if self.current_edit_dialog.result() == QtWidgets.QDialog.Accepted: 
                event.accept()
            else: 
                event.ignore()
        else:
            event.accept() 

    def updateTotalValue(self):
        
        total_value = 0
        for row in range(self.table.rowCount()):
            try:
                quantity = int(self.table.item(row, 2).text())
                import_price = float(self.table.item(row, 3).text())
                total_value += quantity * import_price
            except (ValueError, AttributeError):
                continue
        self.total_value_label.setText(f"Tổng giá trị hàng hóa nhập: {total_value:,.0f} VNĐ")
        return total_value 

    def saveEditChanges(self, edit_dialog, updated_table, new_import_date, new_note, maphieunhap):
        """
        Lưu thay đổi phiếu nhập vào database thực sự.
        Cập nhật PHIEUNHAPPHUTUNG và CHITIETPHIEUNHAP.
        Sau khi lưu, bảng lập phiếu nhập mới (self.table) sẽ được làm trống.
        """
        db = QtSql.QSqlDatabase.database()
        if not db.transaction():
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể bắt đầu giao dịch!")
            return False

        try:
            # Chuyển đổi ngày nhập về định dạng SQL
            ngaynhap_sql = self.to_sql_date(new_import_date)
            if not ngaynhap_sql:
                QtWidgets.QMessageBox.warning(self, "Lỗi", f"Ngày nhập không hợp lệ: {new_import_date}")
                db.rollback()
                return False

            # Tính tổng giá trị mới
            tonggiatrinhap = 0
            for row in range(updated_table.rowCount()):
                try:
                    soluong = int(updated_table.item(row, 2).text())
                    gianhap = float(updated_table.item(row, 3).text())
                    tonggiatrinhap += soluong * gianhap
                except Exception:
                    pass

            # Cập nhật phiếu nhập chính
            query_update_phieu = QSqlQuery()
            query_update_phieu.prepare("""
                UPDATE PHIEUNHAPPHUTUNG 
                SET NGAYNHAP = ?, TONGGIATRINHAP = ?, GHICHU = ?
                WHERE MAPHIEUNHAP = ?
            """)
            query_update_phieu.addBindValue(ngaynhap_sql)
            query_update_phieu.addBindValue(tonggiatrinhap)
            query_update_phieu.addBindValue(new_note)
            query_update_phieu.addBindValue(maphieunhap)
            
            if not query_update_phieu.exec_():
                raise Exception("Không thể cập nhật phiếu nhập!")

            # Lấy thông tin chi tiết cũ để tính toán số lượng cần trừ
            query_get_old_details = QSqlQuery()
            query_get_old_details.prepare("""
                SELECT MAPHUTUNG, SOLUONGNHAP 
                FROM CHITIETPHIEUNHAP 
                WHERE MAPHIEUNHAP = ?
            """)
            query_get_old_details.addBindValue(maphieunhap)
            query_get_old_details.exec_()
            
            old_details = {}
            while query_get_old_details.next():
                maphutung = query_get_old_details.value(0)
                soluongnhap = query_get_old_details.value(1)
                old_details[maphutung] = soluongnhap

            # Trừ số lượng cũ khỏi kho
            for maphutung, soluongnhap in old_details.items():
                query_subtract = QSqlQuery()
                query_subtract.prepare("""
                    UPDATE PHUTUNG 
                    SET SOLUONG = SOLUONG - ? 
                    WHERE MAPHUTUNG = ?
                """)
                query_subtract.addBindValue(soluongnhap)
                query_subtract.addBindValue(maphutung)
                
                if not query_subtract.exec_():
                    raise Exception(f"Không thể trừ số lượng phụ tùng {maphutung}!")

            # Xóa chi tiết cũ
            query_delete_old = QSqlQuery()
            query_delete_old.prepare("DELETE FROM CHITIETPHIEUNHAP WHERE MAPHIEUNHAP = ?")
            query_delete_old.addBindValue(maphieunhap)
            
            if not query_delete_old.exec_():
                raise Exception("Không thể xóa chi tiết phiếu nhập cũ!")

            # Thêm chi tiết mới
            for row in range(updated_table.rowCount()):
                maphutung = updated_table.item(row, 0).text()
                soluong = int(updated_table.item(row, 2).text())
                gianhap = float(updated_table.item(row, 3).text())
                mota = updated_table.item(row, 5).text()

                query_insert_detail = QSqlQuery()
                query_insert_detail.prepare("""
                    INSERT INTO CHITIETPHIEUNHAP (MAPHIEUNHAP, MAPHUTUNG, SOLUONGNHAP, GIANHAP, MOTA)
                    VALUES (?, ?, ?, ?, ?)
                """)
                query_insert_detail.addBindValue(maphieunhap)
                query_insert_detail.addBindValue(maphutung)
                query_insert_detail.addBindValue(soluong)
                query_insert_detail.addBindValue(gianhap)
                query_insert_detail.addBindValue(mota)
                
                if not query_insert_detail.exec_():
                    raise Exception(f"Không thể lưu chi tiết phụ tùng mới cho dòng {row+1}!")

                # Cộng số lượng mới vào kho
                query_add = QSqlQuery()
                query_add.prepare("""
                    UPDATE PHUTUNG 
                    SET SOLUONG = SOLUONG + ? 
                    WHERE MAPHUTUNG = ?
                """)
                query_add.addBindValue(soluong)
                query_add.addBindValue(maphutung)
                
                if not query_add.exec_():
                    raise Exception(f"Không thể cập nhật số lượng phụ tùng {maphutung}!")

            
            if not db.commit():
                raise Exception("Không thể hoàn tất giao dịch!")

            # Sau khi lưu, làm trống bảng lập phiếu nhập mới
            self.table.setRowCount(0)
            self.updateTotalValue()
            edit_dialog.is_dirty = False
            
            # Cập nhật lại danh sách phiếu nhập
            self.loadImportTicketList()
            
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã lưu thay đổi phiếu nhập vào database!")
            return True

        except Exception as e:
            db.rollback()
            QtWidgets.QMessageBox.warning(self, "Lỗi", f"Không thể lưu thay đổi: {str(e)}")
            return False

    def to_sql_date(self, date_str):
        # Nếu là QDate object thật
        if hasattr(date_str, 'toString'):
            return date_str.toString("yyyy-MM-dd")
        # Nếu là chuỗi QDate dạng PyQt5.QtCore.QDate
        if isinstance(date_str, str) and date_str.startswith("PyQt5.QtCore.QDate"):
            import re
            m = re.match(r"PyQt5\\.QtCore\\.QDate\\((\\d+), (\\d+), (\\d+)\\)", date_str)
            if m:
                y, mth, d = m.groups()
                return f"{y}-{int(mth):02d}-{int(d):02d}"
        # Nếu là dd--MM--yyyy thì chuyển về yyyy-MM-dd
        if date_str and "--" in date_str:
            try:
                d, m, y = date_str.split("--")
                return f"{y}-{m.zfill(2)}-{d.zfill(2)}"
            except Exception:
                pass
        # Nếu là MM/dd/yyyy (từ QDateEdit) thì chuyển về yyyy-MM-dd
        import re
        match = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", date_str)
        if match:
            mth, d, y = match.groups()
            return f"{y}-{int(mth):02d}-{int(d):02d}"
        # Nếu là yyyy-MM-dd thì giữ nguyên
        if isinstance(date_str, str) and re.match(r"\d{4}-\d{2}-\d{2}", date_str):
            return date_str
        # Nếu không nhận diện được, thử parse theo nhiều format khác
        try:
            from datetime import datetime
            # Thử parse với các format phổ biến
            for fmt in ["%d/%m/%Y", "%m/%d/%Y", "%Y-%m-%d", "%d-%m-%Y"]:
                try:
                    dt = datetime.strptime(date_str, fmt)
                    return dt.strftime("%Y-%m-%d")
                except ValueError:
                    continue
        except Exception:
            pass
        return ""  # fallback nếu không hợp lệ 