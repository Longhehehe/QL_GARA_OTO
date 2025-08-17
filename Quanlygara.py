import asyncio
import sys
import io
import codecs
sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer)
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from PyQt5 import QtCore, QtSql, QtWidgets
from PyQt5.QtCore import QDate
from PyQt5.QtGui import QIcon, QCloseEvent
from PyQt5.QtPrintSupport import QPrinter, QPrintDialog
from PyQt5.QtSql import QSqlQuery

from Tiep_nhan_bao_tri_xe import ReceiveMaintenanceRequest, CustomerInfoWidget
from Phieu_sua_chua import CreateRepairTicket
from Phieu_nhap_phu_tung import CreateImportTicket
from Tra_cuu_xe import CarLookup
from PaymentListWidget import PaymentListWidget
from Phieu_thu_tien import CreateReceipt
from RepairListWidget import RepairListWidget
from Doanh_so import SalesStatistics
from inventory_report import InventoryReport
from Settings import Settings
from Kho_phu_tung import SparePartsInventory
from PyQt5.QtGui import QPixmap
from CustomerReceipts import CustomerReceiptsWidget
from UserManagementDialog import UserManagementDialog
from LoginDialog import LoginDialog

class MainApp(QtWidgets.QMainWindow):
    def __init__(self, current_user_id, current_user_permissions, db_connection):
        super().__init__()
        self.setWindowTitle("Hệ thống quản lý gara ô tô")
        self.setWindowIcon(QIcon('car_icon.jpg'))
        self.setWindowState(QtCore.Qt.WindowMaximized)
        self.showMaximized()
        self.setGeometry(0, 0, self.screen().size().width(), self.screen().size().height())
        self.setStyleSheet("""
            QWidget {
                background-color: #f0f0f0;
                color: #333;
                font-size: 14px;
            }
            QPushButton#addCustomerButton, 
            QPushButton#findCustomerButton, 
            QPushButton#filterButton,
            QPushButton#viewAllButton,
            QPushButton#viewDetailButton,
            QPushButton#editRepairButton,
            QPushButton#deleteRepairButton,
            QPushButton#viewAllRepairsButton {
                color: white;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton#addCustomerButton { background-color: #27a9e3; }
            QPushButton#findCustomerButton { background-color: #1abc9c; }
            QPushButton#filterButton { background-color: #3498db; }
            QPushButton#viewAllButton { background-color: #95a5a6; }
            QPushButton#viewDetailButton { background-color: #3498db; }
            QPushButton#editRepairButton { background-color: #f39c12; }
            QPushButton#deleteRepairButton { background-color: #e74c3c; }
            QPushButton#viewAllRepairsButton { background-color: #2980b9; }
            QGroupBox {
                font-weight: bold;
                margin-top: 1em;
            }
            QHeaderView::section {
                font-weight: bold;
                font-size: 17px;
                background: #f8f8f8;
                padding: 6px;
            }
        """)
        self.current_user_id = current_user_id
        self.current_user_permissions = current_user_permissions
        self.db_connection = db_connection
        self.tasks = [
            {"name": "Tiếp nhận bảo trì xe", "class": ReceiveMaintenanceRequest, "required_permissions": [1]},
            {"name": "Phiếu nhập phụ tùng", "class": CreateImportTicket, "required_permissions": [2]},
            {"name": "Tra cứu xe", "class": CarLookup, "required_permissions": [3]},
            {"name": "Phiếu tính tiền", "class": PaymentListWidget, "required_permissions": [4]},
            {"name": "Khách hàng", "class": CustomerReceiptsWidget, "required_permissions": [5]},
            {"name": "Phiếu sửa chữa", "class": RepairListWidget, "required_permissions": [6]},
            {"name": "Doanh số", "class": SalesStatistics, "required_permissions": [7]},
            {"name": "Báo cáo tồn", "class": InventoryReport, "required_permissions": [8]},
            {"name": "Kho phụ tùng", "class": SparePartsInventory, "required_permissions": [9]},
            {"name": "Cài đặt", "class": Settings, "required_permissions": [10]},
            {"name": "Quản lý Tài khoản", "class": UserManagementDialog, "required_permissions": [11]},
        ]
        self.initUI()

    def initUI(self):
        main_layout = QtWidgets.QHBoxLayout()
        left_layout = QtWidgets.QVBoxLayout()
        self.left_widget = QtWidgets.QWidget()
        self.left_widget.setLayout(left_layout)
        self.left_widget.setFixedWidth(250)

        for task in self.tasks:
            if "required_permissions" in task:
                has_permission = False
                for perm_id in task["required_permissions"]:
                    if perm_id in self.current_user_permissions:
                        has_permission = True
                        break
                if not has_permission:
                    continue
            button = QtWidgets.QPushButton(task["name"])
            button.setStyleSheet("""
                QPushButton { 
                    font-size: 18px; 
                    font-weight: bold;
                    padding: 15px; 
                    background-color: #4CAF50; 
                    color: white; 
                    border-radius: 5px; 
                } 
                QPushButton:hover { 
                    background-color: #45a049; 
                }
            """)
            button.clicked.connect(lambda _, t=task: self.openTaskTab(t["class"], t["name"]))
            left_layout.addWidget(button)
        left_layout.addStretch()

        logout_button = QtWidgets.QPushButton("Đăng xuất")
        logout_button.setStyleSheet("""
            QPushButton { 
                font-size: 18px; 
                font-weight: bold;
                padding: 15px; 
                background-color: #dc3545; 
                color: white; 
                border-radius: 5px; 
            } 
            QPushButton:hover { 
                background-color: #c82333; 
            }
        """)
        logout_button.clicked.connect(self.logout)
        left_layout.addWidget(logout_button)

        self.tab_widget = QtWidgets.QTabWidget()
        self.tab_widget.setStyleSheet("QTabBar::tab { font-size: 14px; font-weight: bold; padding: 10px; min-width: 250px; }")
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.tabCloseRequested.connect(self.closeTab)

        self.banner_label = QtWidgets.QLabel()
        pixmap = QPixmap("banner_uit.png").scaled(600, 400, aspectRatioMode=QtCore.Qt.KeepAspectRatio)
        self.banner_label.setPixmap(pixmap)
        self.banner_label.setAlignment(QtCore.Qt.AlignCenter)
        self.banner_tab = QtWidgets.QWidget()
        banner_layout = QtWidgets.QVBoxLayout()
        banner_layout.addWidget(self.banner_label)
        self.banner_tab.setLayout(banner_layout)
        self.tab_widget.addTab(self.banner_tab, "")
        self.tab_widget.setTabEnabled(0, False)

        main_layout.addWidget(self.left_widget)
        main_layout.addWidget(self.tab_widget, stretch=1)

        central_widget = QtWidgets.QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

    def logout(self):
        reply = QtWidgets.QMessageBox.question(self, "Xác nhận đăng xuất",
                                             "Bạn có chắc chắn muốn đăng xuất không?",
                                             QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No)
        if reply == QtWidgets.QMessageBox.Yes:
            from LoginDialog import LoginDialog
            login_dialog = LoginDialog()
            self.hide()
            if login_dialog.exec_() == QtWidgets.QDialog.Accepted:
                self.current_user_id = login_dialog.user_id
                self.current_user_permissions = login_dialog.user_permissions
                self.show()
            else:
                QtWidgets.QApplication.instance().quit()

    def openTaskTab(self, task_class, tab_name, maphieu=None, is_edit_mode=False):
        for i in range(self.tab_widget.count() - 1, -1, -1):
            if self.tab_widget.isTabEnabled(i):
                if not self.closeTab(i):
                    return
        if self.tab_widget.count() == 1 and not self.tab_widget.isTabEnabled(0):
            self.tab_widget.removeTab(0)
        if task_class == CreateRepairTicket:
            widget = task_class(self, maphieu=maphieu, is_edit_mode=is_edit_mode)
        elif task_class == RepairListWidget: 
            widget = task_class(self, main_app_instance=self)
        elif task_class == UserManagementDialog:
            widget = task_class(self.db_connection, self) 
        else:
            widget = task_class(self)
        if isinstance(widget, SparePartsInventory):
            widget.initialize_data()
        self.tab_widget.addTab(widget, tab_name)
        self.tab_widget.setCurrentWidget(widget)

    def closeTab(self, index):
        widget = self.tab_widget.widget(index)
        removed = False
        if hasattr(widget, 'canCloseTicket'):
            if widget.canCloseTicket():          
                self.tab_widget.removeTab(index)
                removed = True
            else:                                
                return False
        else:
            self.tab_widget.removeTab(index)
            removed = True
        if self.tab_widget.count() == 0:
            self.tab_widget.addTab(self.banner_tab, "")
            self.tab_widget.setTabEnabled(0, False)
        return removed

    def loadMaintenanceRequests(self, date_filter=None, month_filter=None, year_filter=None):
        self.table.setRowCount(0)
        query_string = """
            SELECT p.MAPHIEU, k.TENKHACHHANG, p.BIENSO, h.TENHIEUXE, p.NGAYTIEPNHAN
            FROM PHIEUTIEPNHAN p
            JOIN KHACHHANG k ON p.MAKHACHHANG = k.MAKHACHHANG
            JOIN HIEUXE h ON p.MAHIEUXE = h.MAHIEUXE
        """
        where_clauses = []
        bind_values = []
        if date_filter:
            where_clauses.append("p.NGAYTIEPNHAN = ?")
            bind_values.append(date_filter)
        elif month_filter is not None and year_filter is not None:
            where_clauses.append("MONTH(p.NGAYTIEPNHAN) = ? AND YEAR(p.NGAYTIEPNHAN) = ?")
            bind_values.append(month_filter)
            bind_values.append(year_filter)
        if where_clauses:
            query_string += " WHERE " + " AND ".join(where_clauses)
        query_string += " ORDER BY p.NGAYTIEPNHAN DESC"
        query = QtSql.QSqlQuery() 
        query.prepare(query_string)
        for value in bind_values:
            query.addBindValue(value)
        if not query.exec_():
            QtWidgets.QMessageBox.warning(self, "Lỗi tải dữ liệu", f"Không thể tải dữ liệu phiếu tiếp nhận.\nLỗi: {query.lastError().text()}")
            return
        while query.next():
            row_position = self.table.rowCount()
            self.table.insertRow(row_position)
            self.table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(query.value(0))))
            self.table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(query.value(1)))
            self.table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(query.value(2)))
            self.table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(query.value(3)))
            ngay = query.value(4)
            if hasattr(ngay, 'toString'):
                ngay_str = ngay.toString("dd/MM/yyyy")
            elif hasattr(ngay, 'strftime'):
                ngay_str = ngay.strftime("%d/%m/%Y")
            elif isinstance(ngay, str):
                ngay_str = ngay[:10]
            else:
                ngay_str = str(ngay)
            self.table.setItem(row_position, 4, QtWidgets.QTableWidgetItem(ngay_str))
            maphieu_current = query.value(0)
            status_query = QtSql.QSqlQuery()
            status_query.prepare("SELECT COUNT(*) FROM PHIEUSUACHUA WHERE MAPHIEU = ?")
            status_query.addBindValue(maphieu_current)
            status_text = "Chưa lập phiếu sửa chữa"
            if status_query.exec_() and status_query.next():
                if status_query.value(0) > 0:
                    status_text = "Đã lập phiếu sửa chữa"
            self.table.setItem(row_position, 5, QtWidgets.QTableWidgetItem(status_text))

    def applyFilter(self):
        if self.filter_by_date_radio.isChecked():
            selected_date = self.filter_date_edit.date().toString("yyyy-MM-dd")
            self.loadMaintenanceRequests(date_filter=selected_date)
        elif self.filter_by_month_radio.isChecked():
            selected_month = self.filter_month_spinbox.value()
            selected_year = self.filter_year_spinbox.value()
            self.loadMaintenanceRequests(month_filter=selected_month, year_filter=selected_year)
        else:
            self.loadMaintenanceRequests()

    def getSelectedCustomerId(self):
        return self.customerInfo.getSelectedCustomerId()

    def updateTotalValue(self, table, total_value_label):
        total_value = 0
        for row in range(table.rowCount()):
            try:
                quantity = int(table.item(row, 2).text())
                import_price = float(table.item(row, 3).text())
                total_value += quantity * import_price
            except (ValueError, AttributeError):
                continue
        total_value_label.setText(f"Tổng giá trị: {total_value:,.0f} VNĐ")
        return total_value

    def submitTicket(self):
        ngaynhap = self.table.item(0, 4).text() if self.table.item(0, 4) else QDate.currentDate().toString("yyyy-MM-dd")
        if "--" in ngaynhap:
            try:
                d, m, y = ngaynhap.split("--")
                ngaynhap = f"{y}-{m}-{d}"
            except Exception:
                pass

    def saveEditChanges(self, edit_dialog, updated_table, new_import_date, new_note, maphieunhap):
        self.table.setRowCount(0)
        self.updateTotalValue()
        edit_dialog.is_dirty = False
        QtWidgets.QMessageBox.information(self, "Thành công", "Đã lưu thay đổi phiếu nhập (chỉ cập nhật giao diện, chưa lưu DB thực sự)!")

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    if not QtSql.QSqlDatabase.isDriverAvailable('QODBC'):
        print('Driver QODBC không khả dụng!')
        QtWidgets.QMessageBox.critical(None, "Lỗi Driver", "Driver QODBC không khả dụng! Vui lòng cài đặt ODBC Driver cho SQL Server.")
        sys.exit(1)
    db = QtSql.QSqlDatabase.addDatabase('QODBC')
    connection_string = (
        'Driver={ODBC Driver 18 for SQL Server};'
        'Server=LONG;'
        'Database=QLGARAOTO;'
        'UID=sa;'
        'PWD=longquangle045#;'
        'Encrypt=optional;'
        'TrustServerCertificate=yes;'
        'MultipleActiveResultSets=true;'
    )
    connection_string = ''.join(connection_string)
    db.setDatabaseName(connection_string)
    if not db.open():
        print('Không thể kết nối SQL Server!')
        print('Lỗi:', db.lastError().text())
        QtWidgets.QMessageBox.critical(None, "Lỗi kết nối cơ sở dữ liệu", 
            "Không thể kết nối đến cơ sở dữ liệu.\n"
            "Vui lòng kiểm tra:\n"
            "1. SQL Server đã được cài đặt và đang chạy\n"
            "2. ODBC Driver 18 đã được cài đặt\n"
            "3. Tài khoản 'sa' có quyền truy cập\n"
            "4. Mật khẩu đã được nhập chính xác")
        sys.exit(1)
    else:
        print('Kết nối SQL Server thành công!'.encode('utf-8').decode('utf-8'))
        login_dialog = LoginDialog()
        if login_dialog.exec_() == QtWidgets.QDialog.Accepted:
            main_window = MainApp(login_dialog.user_id, login_dialog.user_permissions, db)
            main_window.show()
            main_window.raise_()
            main_window.activateWindow()
            sys.exit(app.exec_())
        else:
            sys.exit(0)
