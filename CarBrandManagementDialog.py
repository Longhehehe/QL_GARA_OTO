from PyQt5 import QtWidgets, QtCore, QtSql
from PyQt5.QtCore import Qt

class CarBrandManagementDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Quản lý Hiệu xe")
        self.resize(800, 600)
        self.initUI()
        self.loadCarModels()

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
            QLabel, QLineEdit, QListWidget {
                padding: 5px;
                font-size: 16px;
            }
        """)
        main_layout = QtWidgets.QVBoxLayout()

        
        add_model_group = QtWidgets.QGroupBox("Thêm hiệu xe mới")
        add_model_layout = QtWidgets.QHBoxLayout()
        self.new_model_edit = QtWidgets.QLineEdit()
        self.add_model_button = QtWidgets.QPushButton("Thêm hiệu xe")
        self.add_model_button.clicked.connect(self.addCarModel)
        self.add_model_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        add_model_layout.addWidget(self.new_model_edit)
        add_model_layout.addWidget(self.add_model_button)
        add_model_group.setLayout(add_model_layout)
        main_layout.addWidget(add_model_group)

        # List of Car Models Section
        list_model_group = QtWidgets.QGroupBox("Danh sách các hiệu xe")
        list_model_layout = QtWidgets.QVBoxLayout()
        self.model_list = QtWidgets.QListWidget()
        list_model_layout.addWidget(self.model_list)
        
        # Edit and Delete buttons for car models
        buttons_layout = QtWidgets.QHBoxLayout()
        self.edit_model_button = QtWidgets.QPushButton("Sửa hiệu xe")
        self.edit_model_button.clicked.connect(self.editCarModel)
        self.edit_model_button.setStyleSheet("""
            QPushButton {
                background-color: #008CBA;
                color: white;
            }
            QPushButton:hover {
                background-color: #007bb5;
            }
        """)
        buttons_layout.addWidget(self.edit_model_button)

        self.delete_model_button = QtWidgets.QPushButton("Xóa hiệu xe")
        self.delete_model_button.clicked.connect(self.deleteCarModel)
        self.delete_model_button.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        buttons_layout.addWidget(self.delete_model_button)
        list_model_layout.addLayout(buttons_layout)
        list_model_group.setLayout(list_model_layout)
        main_layout.addWidget(list_model_group)

        self.setLayout(main_layout)

    def addCarModel(self):
        model_name = self.new_model_edit.text().strip()
        if not model_name:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng nhập tên hiệu xe!")
            return

        query = QtSql.QSqlQuery()
        query.prepare("SELECT MAHIEUXE FROM HIEUXE WHERE TENHIEUXE = ?")
        query.addBindValue(model_name)
        query.exec_()
        if query.next():
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Hiệu xe đã tồn tại!")
            return

        query2 = QtSql.QSqlQuery()
        query2.exec_("SELECT ISNULL(MAX(MAHIEUXE), 0) + 1 FROM HIEUXE")
        query2.next()
        mahieuxe = query2.value(0)

        query3 = QtSql.QSqlQuery()
        query3.prepare("INSERT INTO HIEUXE (MAHIEUXE, TENHIEUXE) VALUES (?, ?)")
        query3.addBindValue(mahieuxe)
        query3.addBindValue(model_name)
        if query3.exec_():
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã thêm hiệu xe mới!")
            self.new_model_edit.clear()
            self.loadCarModels()
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể thêm hiệu xe!")

    def loadCarModels(self):
        self.model_list.clear()
        query = QtSql.QSqlQuery("SELECT MAHIEUXE, TENHIEUXE FROM HIEUXE ORDER BY TENHIEUXE")
        while query.next():
            mahieuxe = query.value(0)
            tenhieuxe = query.value(1)
            item = QtWidgets.QListWidgetItem(tenhieuxe)
            item.setData(Qt.UserRole, mahieuxe) 
            self.model_list.addItem(item)

    def editCarModel(self):
        selected_items = self.model_list.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn hiệu xe để sửa!")
            return
        
        selected_item = selected_items[0]
        current_mahieuxe = selected_item.data(Qt.UserRole)
        current_tenhieuxe = selected_item.text()

       
        edit_dialog = QtWidgets.QDialog(self)
        edit_dialog.setWindowTitle("Sửa hiệu xe")
        edit_dialog.setMinimumWidth(400)
        
        
        edit_dialog.setStyleSheet("""
            QDialog { font-size: 16px; }
            QLineEdit { padding: 5px; font-size: 16px; }
            QPushButton { padding: 10px; font-size: 16px; border-radius: 5px; }
        """)
        
        edit_layout = QtWidgets.QFormLayout()

        name_edit = QtWidgets.QLineEdit(current_tenhieuxe)
        edit_layout.addRow("Tên hiệu xe mới:", name_edit)

        save_button = QtWidgets.QPushButton("Lưu")
        save_button.clicked.connect(lambda: self.saveEditedCarModel(edit_dialog, current_mahieuxe, name_edit.text().strip()))
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        edit_layout.addWidget(save_button)

        edit_dialog.setLayout(edit_layout)
        edit_dialog.exec_()

    def saveEditedCarModel(self, dialog, mahieuxe, new_tenhieuxe):
        if not new_tenhieuxe:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên hiệu xe không được để trống!")
            return

       
        query_check = QtSql.QSqlQuery()
        query_check.prepare("SELECT MAHIEUXE FROM HIEUXE WHERE TENHIEUXE = ? AND MAHIEUXE != ?")
        query_check.addBindValue(new_tenhieuxe)
        query_check.addBindValue(mahieuxe)
        query_check.exec_()
        if query_check.next():
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên hiệu xe này đã tồn tại!")
            return

        query = QtSql.QSqlQuery()
        query.prepare("UPDATE HIEUXE SET TENHIEUXE = ? WHERE MAHIEUXE = ?")
        query.addBindValue(new_tenhieuxe)
        query.addBindValue(mahieuxe)
        if query.exec_():
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã cập nhật hiệu xe!")
            self.loadCarModels()
            dialog.accept()
        else:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể cập nhật hiệu xe!")

    def deleteCarModel(self):
        selected_items = self.model_list.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn hiệu xe để xóa!")
            return
        
        selected_item = selected_items[0]
        model_name = selected_item.text()
        mahieuxe = selected_item.data(Qt.UserRole) 

        query_check = QtSql.QSqlQuery()
        query_check.prepare("SELECT COUNT(*) FROM PHIEUTIEPNHAN WHERE MAHIEUXE = ?")
        query_check.addBindValue(mahieuxe)
        query_check.exec_()
        if query_check.next() and query_check.value(0) > 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", f"Hiệu xe '{model_name}' đang được sử dụng trong phiếu tiếp nhận, không thể xóa!")
            return

        reply = QtWidgets.QMessageBox.question(self, "Xác nhận xóa", f"Bạn có chắc muốn xóa hiệu xe '{model_name}'?",
                                                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
                                                QtWidgets.QMessageBox.No)

        if reply == QtWidgets.QMessageBox.Yes:
            query = QtSql.QSqlQuery()
            query.prepare("DELETE FROM HIEUXE WHERE MAHIEUXE = ?")
            query.addBindValue(mahieuxe)
            if query.exec_():
                QtWidgets.QMessageBox.information(self, "Thành công", "Đã xóa hiệu xe!")
                self.loadCarModels()
            else:
                QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể xóa hiệu xe!") 