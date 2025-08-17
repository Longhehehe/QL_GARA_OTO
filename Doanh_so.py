from PyQt5 import QtWidgets, QtSql, QtCore
from PyQt5.QtCore import Qt

class SalesStatistics(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Doanh số")
        self.resize(1000, 600)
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
       
        self.year_edit.setValue(QtCore.QDate.currentDate().year())

        self.month_edit = QtWidgets.QComboBox()
        
        for i in range(1, 13):
             self.month_edit.addItem(f"Tháng {i}", i)
        
        self.month_edit.setCurrentIndex(QtCore.QDate.currentDate().month() - 1)

        search_button = QtWidgets.QPushButton("Tìm kiếm")
        search_button.clicked.connect(self.calculateStatistics)
        search_button.setStyleSheet("""
            QPushButton {
                background-color: #0078D7;
                color: white;
                border: 2px solid #005A9C;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #005A9C;
            }
            QPushButton:pressed {
                background-color: #003366;
            }
        """)

       
        date_layout = QtWidgets.QHBoxLayout()
        date_layout.addWidget(QtWidgets.QLabel("Năm:"))
        date_layout.addWidget(self.year_edit)
        date_layout.addWidget(QtWidgets.QLabel("Tháng:"))
        date_layout.addWidget(self.month_edit)
        date_layout.addWidget(search_button)
        date_layout.addStretch()
        main_layout.addLayout(date_layout)

       
        self.total_revenue_label = QtWidgets.QLabel("Tổng doanh thu: ")
        self.total_revenue_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #005A9C;")
        main_layout.addWidget(self.total_revenue_label)

        
        self.table = QtWidgets.QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Hiệu xe", "Số lượt sửa", "Thành tiền", "Tỉ lệ"])
        
        self.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        main_layout.addWidget(self.table)

        self.setLayout(main_layout)

    def calculateStatistics(self):
       
        year = self.year_edit.value()
       
        month = self.month_edit.currentData()

        query = QtSql.QSqlQuery()
        query_string = """
            SELECT
                h.TENHIEUXE,
                COUNT(ps.MAPHIEUSUA) AS SoLuotSua,
                SUM(ps.TONGTIENSUA) AS ThanhTien
            FROM
                PHIEUSUACHUA ps
            JOIN
                PHIEUTIEPNHAN ptn ON ps.MAPHIEU = ptn.MAPHIEU
            JOIN
                HIEUXE h ON ptn.MAHIEUXE = h.MAHIEUXE
            WHERE
                YEAR(ptn.NGAYTIEPNHAN) = ?
                AND MONTH(ptn.NGAYTIEPNHAN) = ?
            GROUP BY
                h.MAHIEUXE, h.TENHIEUXE
            ORDER BY
                h.TENHIEUXE;
        """

        query.prepare(query_string)
        query.addBindValue(year)
        query.addBindValue(month)

        self.table.setRowCount(0)  
        sales_data = []
        total_revenue = 0

        if query.exec_():
            while query.next():
                hieu_xe = query.value(0)
                so_luot_sua = query.value(1)
                thanh_tien = query.value(2)
                
                sales_data.append({
                    'hieu_xe': hieu_xe,
                    'so_luot_sua': so_luot_sua,
                    'thanh_tien': thanh_tien
                })
                total_revenue += thanh_tien

           
            for item in sales_data:
                row_position = self.table.rowCount()
                self.table.insertRow(row_position)
                self.table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(item['hieu_xe'])))
                self.table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(str(item['so_luot_sua'])))
                
                
                thanh_tien_item = QtWidgets.QTableWidgetItem(f"{item['thanh_tien']:,.0f} VNĐ")
                self.table.setItem(row_position, 2, thanh_tien_item)

                ratio = item['thanh_tien'] / total_revenue if total_revenue > 0 else 0
                self.table.setItem(row_position, 3, QtWidgets.QTableWidgetItem(f"{ratio:.2%}"))

           
            self.total_revenue_label.setText(f"Tổng doanh thu: {total_revenue:,.0f} VNĐ")

        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi truy vấn", f"Không thể tải dữ liệu doanh số.\nLỗi: {query.lastError().text()}")

   