from PyQt5 import QtWidgets, QtCore, QtSql
from PyQt5.QtCore import Qt

class Settings(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.initUI()
        self.loadSettings()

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
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
            }
            QLabel, QSpinBox, QDoubleSpinBox {
                padding: 5px;
                font-size: 16px;
            }
        """)
        layout = QtWidgets.QVBoxLayout()
        
        
        max_cars_group = QtWidgets.QGroupBox("Số lượng xe tối đa sửa chữa trong ngày")
        max_cars_layout = QtWidgets.QHBoxLayout()
        
        self.max_cars_spinbox = QtWidgets.QSpinBox()
        self.max_cars_spinbox.setRange(0, 10000000)
        
        max_cars_layout.addWidget(self.max_cars_spinbox)
        max_cars_group.setLayout(max_cars_layout)
        
        
        profit_group = QtWidgets.QGroupBox("Phần trăm lợi nhuận trên mỗi phụ tùng")
        profit_layout = QtWidgets.QHBoxLayout()
        
        self.profit_spinbox = QtWidgets.QDoubleSpinBox()
        self.profit_spinbox.setRange(0, 1000000)
        
        self.profit_spinbox.setSuffix("%")
        
        profit_layout.addWidget(self.profit_spinbox)
        profit_group.setLayout(profit_layout)
        
        
        save_button = QtWidgets.QPushButton("Lưu cài đặt")
        save_button.clicked.connect(self.saveSettings)
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        
        
        self.car_brand_button = QtWidgets.QPushButton("Quản lý Hiệu xe")
        self.car_brand_button.clicked.connect(self.openCarBrandManagement)
        self.car_brand_button.setStyleSheet("""
            QPushButton {
                background-color: #008CBA;
                color: white;
            }
            QPushButton:hover {
                background-color: #007bb5;
            }
        """)
        layout.addWidget(self.car_brand_button)
        
        
        self.manufacturer_button = QtWidgets.QPushButton("Quản lý Nhà sản xuất")
        self.manufacturer_button.clicked.connect(self.openManufacturerManagement)
        self.manufacturer_button.setStyleSheet("""
            QPushButton {
                background-color: #008CBA;
                color: white;
            }
            QPushButton:hover {
                background-color: #007bb5;
            }
        """)
        layout.addWidget(self.manufacturer_button)
        
        
        self.labor_cost_button = QtWidgets.QPushButton("Quản lý Tiền công")
        self.labor_cost_button.clicked.connect(self.openLaborCostManagement)
        self.labor_cost_button.setStyleSheet("""
            QPushButton {
                background-color: #008CBA;
                color: white;
            }
            QPushButton:hover {
                background-color: #007bb5;
            }
        """)
        layout.addWidget(self.labor_cost_button)
        
        

        
        layout.addWidget(max_cars_group)
        layout.addWidget(profit_group)
        
        
        layout.addWidget(save_button)
        layout.addStretch(1)

        self.setLayout(layout)

    def loadSettings(self):
        query = QtSql.QSqlQuery()
        
        if not query.prepare("SELECT TENTHAMSO, GIATRI FROM THAMSO"):
            QtWidgets.QMessageBox.critical(self, "Lỗi Query", f"Không thể chuẩn bị câu lệnh truy vấn cài đặt.\\nLỗi: {query.lastError().text()}")
            return

        if not query.exec_():
            QtWidgets.QMessageBox.critical(self, "Lỗi Thực thi", f"Không thể tải cài đặt từ cơ sở dữ liệu.\\nLỗi: {query.lastError().text()}")
            return
            
        while query.next():
            try:
                param_name_val = query.value(0)
                param_value_val = query.value(1)

                
                if isinstance(param_name_val, str):
                    param_name = param_name_val.strip()
                else:
                    continue 

                if param_name == "SOLUONGXETOIDA":
                    
                    self.max_cars_spinbox.setValue(int(param_value_val))
                elif param_name == "TILELOINHUAN":
                   
                    self.profit_spinbox.setValue(float(param_value_val))

            except (ValueError, TypeError, AttributeError) as e:
                
                QtWidgets.QMessageBox.warning(self, "Lỗi Dữ liệu",
                    f"Không thể đọc giá trị cho cài đặt '{query.value(0)}'.\\n"
                    f"Giá trị: '{query.value(1)}'\\nLỗi: {e}")

    def saveSettings(self):
        max_cars = self.max_cars_spinbox.value()
        profit_margin = self.profit_spinbox.value()

        db = QtSql.QSqlDatabase.database()
        if not db.transaction():
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể bắt đầu giao dịch!")
            return
        try:
            
            query1 = QtSql.QSqlQuery()
            query1.prepare("UPDATE THAMSO SET GIATRI = ? WHERE TENTHAMSO = 'SOLUONGXETOIDA'")
            query1.addBindValue(str(max_cars))
            if not query1.exec_():
                raise Exception(query1.lastError().text())
            if query1.numRowsAffected() == 0:
                query_insert_max_cars = QtSql.QSqlQuery()
                query_insert_max_cars.prepare("INSERT INTO THAMSO (TENTHAMSO, GIATRI) VALUES ('SOLUONGXETOIDA', ?)")
                query_insert_max_cars.addBindValue(str(max_cars))
                if not query_insert_max_cars.exec_():
                    raise Exception(query_insert_max_cars.lastError().text())

            
            query2 = QtSql.QSqlQuery()
            query2.prepare("UPDATE THAMSO SET GIATRI = ? WHERE TENTHAMSO = 'TILELOINHUAN'")
            query2.addBindValue(str(int(profit_margin)))
            if not query2.exec_():
                raise Exception(query2.lastError().text())
            if query2.numRowsAffected() == 0:
                query_insert_profit = QtSql.QSqlQuery()
                query_insert_profit.prepare("INSERT INTO THAMSO (TENTHAMSO, GIATRI) VALUES ('TILELOINHUAN', ?)")
                query_insert_profit.addBindValue(str(int(profit_margin)))
                if not query_insert_profit.exec_():
                    raise Exception(query_insert_profit.lastError().text())
            
            db.commit()
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã lưu cài đặt!")
        except Exception as e:
            db.rollback()
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Không thể lưu cài đặt.\\nLỗi: {str(e)}")

    

    def openCarBrandManagement(self):
        from CarBrandManagementDialog import CarBrandManagementDialog
        dialog = CarBrandManagementDialog(self)
        dialog.exec_()

    def openManufacturerManagement(self):
        from ManufacturerManagementDialog import ManufacturerManagementDialog
        dialog = ManufacturerManagementDialog(self)
        dialog.exec_()

    def openLaborCostManagement(self):
        from LaborCostManagementDialog import LaborCostManagementDialog
        dialog = LaborCostManagementDialog(self)
        dialog.exec_() 