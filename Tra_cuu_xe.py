from PyQt5 import QtWidgets, QtSql, QtGui
from PyQt5.QtCore import Qt

class CarLookup(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Tra cứu xe")
        self.resize(800, 400)
        self.initUI()

    def initUI(self):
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
                background-color: #008CBA; 
                color: white; 
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #007bb5;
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
        main_layout = QtWidgets.QVBoxLayout()

        # Inputs for search criteria
        self.license_edit = QtWidgets.QLineEdit()
        self.model_edit = QtWidgets.QLineEdit()
        self.owner_edit = QtWidgets.QLineEdit()
        
        search_button = QtWidgets.QPushButton("Tìm kiếm")
        search_button.clicked.connect(self.lookupCar)

        
        input_layout = QtWidgets.QGridLayout()
        input_layout.addWidget(QtWidgets.QLabel("Biển số:"), 0, 0)
        input_layout.addWidget(self.license_edit, 0, 1)
        input_layout.addWidget(QtWidgets.QLabel("Hiệu xe:"), 1, 0)
        input_layout.addWidget(self.model_edit, 1, 1)
        input_layout.addWidget(QtWidgets.QLabel("Chủ xe:"), 2, 0)
        input_layout.addWidget(self.owner_edit, 2, 1)
        input_layout.addWidget(search_button, 3, 0, 1, 2)
        main_layout.addLayout(input_layout)

        
        self.table = QtWidgets.QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Biển số", "Hiệu xe", "Chủ xe"])
        
        self.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)

        main_layout.addWidget(self.table)

        self.setLayout(main_layout)

    def lookupCar(self):
        
        license_plate = self.license_edit.text().strip()
        model = self.model_edit.text().strip()
        owner = self.owner_edit.text().strip()

        query_string = """
            SELECT p.BIENSO, h.TENHIEUXE, k.TENKHACHHANG
            FROM PHIEUTIEPNHAN p
            JOIN KHACHHANG k ON p.MAKHACHHANG = k.MAKHACHHANG
            JOIN HIEUXE h ON p.MAHIEUXE = h.MAHIEUXE
        """
        conditions = []
        bind_values = []

        if license_plate:
            conditions.append("p.BIENSO LIKE ?")
            bind_values.append(f"%{license_plate}%")

        if model:
            conditions.append("h.TENHIEUXE LIKE ?")
            bind_values.append(f"%{model}%")

        if owner:
            conditions.append("k.TENKHACHHANG LIKE ?")
            bind_values.append(f"%{owner}%")

        if conditions:
            query_string += " WHERE " + " AND ".join(conditions)

        
        query_string += " ORDER BY p.BIENSO, k.TENKHACHHANG"

        query = QtSql.QSqlQuery()
        query.prepare(query_string)

        for value in bind_values:
            query.addBindValue(value)

        self.table.setRowCount(0)  

        if query.exec_():
            while query.next():
                row_position = self.table.rowCount()
                self.table.insertRow(row_position)
                self.table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(str(query.value(0)))) # Bien so
                self.table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(str(query.value(1)))) # Hieu xe
                self.table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(str(query.value(2)))) # Chu xe
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi truy vấn", f"Không thể thực hiện tra cứu.\nLỗi: {query.lastError().text()}")

    def getCarData(self):
        
        
        return [
            {"license": "123ABC", "model": "Toyota Camry", "owner": "Nguyen Van A", "debt": "1000"},
            {"license": "456DEF", "model": "Honda Civic", "owner": "Tran Van B", "debt": "1000"},
            {"license": "789GHI", "model": "Ford Focus", "owner": "Le Thi C", "debt": "1500"}
        ] 