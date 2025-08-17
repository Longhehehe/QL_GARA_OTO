from PyQt5 import QtWidgets
from PyQt5.QtSql import QSqlQuery
from datetime import datetime

class InventoryReport(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Báo cáo tồn")
        self.resize(1200, 700)
        self.initUI()

    def initUI(self):
       
        self.setStyleSheet("""
            QDialog {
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
            QLabel, QLineEdit, QComboBox, QSpinBox {
                padding: 5px;
                font-size: 16px;
            }
        """)
        main_layout = QtWidgets.QVBoxLayout()

        
        self.year_edit = QtWidgets.QSpinBox()
        self.year_edit.setRange(2000, 2100)
        self.year_edit.setValue(datetime.now().year)
        self.month_edit = QtWidgets.QComboBox()
        self.month_edit.addItems(["Tháng 1", "Tháng 2", "Tháng 3", "Tháng 4", "Tháng 5", "Tháng 6", "Tháng 7", "Tháng 8", "Tháng 9", "Tháng 10", "Tháng 11", "Tháng 12"])
        self.month_edit.setCurrentIndex(datetime.now().month - 1)
        search_button = QtWidgets.QPushButton("Tìm kiếm")
        search_button.clicked.connect(self.generateReport)
        search_button.setStyleSheet("QPushButton { background-color: #008CBA; color: white; } QPushButton:hover { background-color: #007bb5; }")

        
        date_layout = QtWidgets.QHBoxLayout()
        date_layout.addWidget(QtWidgets.QLabel("Năm:"))
        date_layout.addWidget(self.year_edit)
        date_layout.addWidget(QtWidgets.QLabel("Tháng:"))
        date_layout.addWidget(self.month_edit)
        date_layout.addWidget(search_button)
        main_layout.addLayout(date_layout)

        
        self.table = QtWidgets.QTableWidget(0, 6)  
        self.table.setHorizontalHeaderLabels(["STT", "Tên vật tư", "Mã vật tư", "Tồn đầu", "Phát sinh", "Tồn cuối"])
        
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)
        header.setSectionResizeMode(2, QtWidgets.QHeaderView.Stretch)
        header.setSectionResizeMode(3, QtWidgets.QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QtWidgets.QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QtWidgets.QHeaderView.ResizeToContents)

        main_layout.addWidget(self.table)

        self.setLayout(main_layout)

    def generateReport(self):
        
        year = self.year_edit.value()
        month = self.month_edit.currentIndex() + 1

        
        inventory_data = self.getInventoryData(year, month)

        self.table.setRowCount(0)  
        for index, item in enumerate(inventory_data, start=1):
            row_position = self.table.rowCount()
            self.table.insertRow(row_position)
            self.table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(index)))
            self.table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(item['name']))
            self.table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(item['code']))
            self.table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(str(item['beginning'])))
            self.table.setItem(row_position, 4, QtWidgets.QTableWidgetItem(str(item['added'])))
            self.table.setItem(row_position, 5, QtWidgets.QTableWidgetItem(str(item['ending'])))

    def getInventoryData(self, year, month):
        
        query = QSqlQuery()
        inventory_data = []

       
        query.exec_("SELECT MAPHUTUNG, TENPHUTUNG FROM PHUTUNG")
        while query.next():
            maphutung = query.value(0)
            tenphutung = query.value(1)
            
           
            beginning_query = QSqlQuery()
            beginning_query.prepare("""
                SELECT cbt.TONCUOI
                FROM CHITIETBAOCAOTON cbt
                JOIN BAOCAOTON bt ON cbt.MABAOCAO = bt.MABAOCAO
                WHERE cbt.MAPHUTUNG = ? 
                AND YEAR(bt.NGAYLAPBAOCAO) = ? 
                AND MONTH(bt.NGAYLAPBAOCAO) = ?
            """)
            
            
            prev_month = month - 1 if month > 1 else 12
            prev_year = year if month > 1 else year - 1
            
            beginning_query.addBindValue(maphutung)
            beginning_query.addBindValue(prev_year)
            beginning_query.addBindValue(prev_month)
            beginning_query.exec_()
            
            beginning = 0
            if beginning_query.next():
                beginning = beginning_query.value(0)
            else:
                
                calc_beginning_query = QSqlQuery()
                calc_beginning_query.prepare("""
                    WITH PreviousMonthData AS (
                        SELECT 
                            COALESCE(SUM(ctpn.SOLUONGNHAP), 0) as total_imported,
                            COALESCE(SUM(ctps.SOLUONG), 0) as total_used
                        FROM PHUTUNG p
                        LEFT JOIN CHITIETPHIEUNHAP ctpn ON p.MAPHUTUNG = ctpn.MAPHUTUNG
                        LEFT JOIN PHIEUNHAPPHUTUNG pnpt ON ctpn.MAPHIEUNHAP = pnpt.MAPHIEUNHAP
                        LEFT JOIN CHITIETPHIEUSUACHUA ctps ON p.MAPHUTUNG = ctps.MAPHUTUNG
                        LEFT JOIN PHIEUSUACHUA ps ON ctps.MAPHIEUSUA = ps.MAPHIEUSUA
                        WHERE p.MAPHUTUNG = ?
                        AND (
                            (YEAR(pnpt.NGAYNHAP) = ? AND MONTH(pnpt.NGAYNHAP) = ?)
                            OR (YEAR(ps.NGAYSUACHUA) = ? AND MONTH(ps.NGAYSUACHUA) = ?)
                        )
                    )
                    SELECT total_imported - total_used as beginning_inventory
                    FROM PreviousMonthData
                """)
                calc_beginning_query.addBindValue(maphutung)
                calc_beginning_query.addBindValue(prev_year)
                calc_beginning_query.addBindValue(prev_month)
                calc_beginning_query.addBindValue(prev_year)
                calc_beginning_query.addBindValue(prev_month)
                calc_beginning_query.exec_()
                
                if calc_beginning_query.next():
                    beginning = calc_beginning_query.value(0) or 0

            
            added_query = QSqlQuery()
            added_query.prepare("""
                SELECT COALESCE(SUM(ctpn.SOLUONGNHAP), 0)
                FROM CHITIETPHIEUNHAP ctpn
                JOIN PHIEUNHAPPHUTUNG pnpt ON ctpn.MAPHIEUNHAP = pnpt.MAPHIEUNHAP
                WHERE ctpn.MAPHUTUNG = ?
                AND YEAR(pnpt.NGAYNHAP) = ?
                AND MONTH(pnpt.NGAYNHAP) = ?
            """)
            added_query.addBindValue(maphutung)
            added_query.addBindValue(year)
            added_query.addBindValue(month)
            added_query.exec_()
            
            added = 0
            if added_query.next():
                added = added_query.value(0)

            
            used_query = QSqlQuery()
            used_query.prepare("""
                SELECT COALESCE(SUM(ctps.SOLUONG), 0)
                FROM CHITIETPHIEUSUACHUA ctps
                JOIN PHIEUSUACHUA ps ON ctps.MAPHIEUSUA = ps.MAPHIEUSUA
                WHERE ctps.MAPHUTUNG = ?
                AND YEAR(ps.NGAYSUACHUA) = ?
                AND MONTH(ps.NGAYSUACHUA) = ?
            """)
            used_query.addBindValue(maphutung)
            used_query.addBindValue(year)
            used_query.addBindValue(month)
            used_query.exec_()
            
            used = 0
            if used_query.next():
                used = used_query.value(0)

           
            ending = beginning + added - used

            inventory_data.append({
                'name': tenphutung,
                'code': str(maphutung),
                'beginning': beginning,
                'added': added,
                'ending': ending
            })

        return inventory_data 