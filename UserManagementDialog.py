from PyQt5 import QtWidgets, QtCore, QtSql
from PyQt5.QtCore import Qt

class UserManagementDialog(QtWidgets.QDialog):
    def __init__(self, db_connection, parent=None):
        super().__init__(parent)
        self.db = db_connection 
        self.setWindowTitle("Quản lý Tài khoản và Phân quyền")
        self.resize(900, 700)
        self.initUI()
        self.loadUsers()
        self.loadRoles()
        self.loadPermissions() 
        self.setStyleSheet("""
            QGroupBox {
                font-size: 18px;
                font-weight: bold;
                padding-top: 18px;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 6px 12px 4px 12px;
                margin-top: 0;
                background: transparent;
            }
            QTabBar::tab {
                font-size: 16px;
                padding: 10px 40px;
                min-width: 260px;
                max-width: 400px;
            }
        """)
    def initUI(self):
        main_layout = QtWidgets.QHBoxLayout()
        
        
        left_layout = QtWidgets.QVBoxLayout()
        user_group = QtWidgets.QGroupBox("Quản lý Tài khoản")
        user_layout = QtWidgets.QVBoxLayout()

        
        user_form_layout = QtWidgets.QFormLayout()
        self.user_id_label = QtWidgets.QLabel("Mã tài khoản (tự động): ")
        self.username_input = QtWidgets.QLineEdit()
        self.password_input = QtWidgets.QLineEdit()
        self.password_input.setEchoMode(QtWidgets.QLineEdit.Password)
        self.fullname_input = QtWidgets.QLineEdit()
        self.is_active_checkbox = QtWidgets.QCheckBox("Hoạt động")
        self.is_active_checkbox.setChecked(True) 

        user_form_layout.addRow("Mã tài khoản:", self.user_id_label)
        user_form_layout.addRow("Tên đăng nhập:", self.username_input)
        user_form_layout.addRow("Mật khẩu:", self.password_input)
        user_form_layout.addRow("Họ tên:", self.fullname_input)
        user_form_layout.addRow("Trạng thái:", self.is_active_checkbox)

        
        user_buttons_layout = QtWidgets.QHBoxLayout()
        self.add_user_button = QtWidgets.QPushButton("Thêm Tài khoản")
        self.add_user_button.clicked.connect(self.addUser)
        self.add_user_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; border-radius: 5px; padding: 5px; } QPushButton:hover { background-color: #45a049; }")
        user_buttons_layout.addWidget(self.add_user_button)

        self.edit_user_button = QtWidgets.QPushButton("Sửa Tài khoản")
        self.edit_user_button.clicked.connect(self.editUser)
        self.edit_user_button.setStyleSheet("QPushButton { background-color: #008CBA; color: white; border-radius: 5px; padding: 5px; } QPushButton:hover { background-color: #007bb5; }")
        user_buttons_layout.addWidget(self.edit_user_button)

        self.delete_user_button = QtWidgets.QPushButton("Xóa Tài khoản")
        self.delete_user_button.clicked.connect(self.deleteUser)
        self.delete_user_button.setStyleSheet("QPushButton { background-color: #f44336; color: white; border-radius: 5px; padding: 5px; } QPushButton:hover { background-color: #da190b; }")
        user_buttons_layout.addWidget(self.delete_user_button)

        user_layout.addLayout(user_form_layout)
        user_layout.addLayout(user_buttons_layout)

        
        self.user_table = QtWidgets.QTableWidget(0, 5) 
        self.user_table.setHorizontalHeaderLabels(["Mã TK", "Tên đăng nhập", "Họ tên", "Hoạt động", "Ngày tạo"])
        self.user_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.user_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.user_table.itemSelectionChanged.connect(self.displayUserDetailsAndRoles)
        self.user_table.setColumnWidth(1, 160)
        user_layout.addWidget(self.user_table)

        user_group.setLayout(user_layout)
        left_layout.addWidget(user_group)

        
        right_tab_widget = QtWidgets.QTabWidget()
        role_group = QtWidgets.QGroupBox("Phân quyền cho Tài khoản")
        role_group.setLayout(QtWidgets.QVBoxLayout()) 
        role_group.layout().addWidget(right_tab_widget) 

        
        role_assignment_widget = QtWidgets.QWidget()
        role_assignment_layout = QtWidgets.QVBoxLayout(role_assignment_widget)
        self.selected_user_label = QtWidgets.QLabel("Chọn tài khoản để phân quyền")
        font = self.selected_user_label.font()
        font.setBold(True)
        self.selected_user_label.setFont(font)
        role_assignment_layout.addWidget(self.selected_user_label)
        self.roles_list = QtWidgets.QListWidget()
        self.roles_list.setSelectionMode(QtWidgets.QAbstractItemView.MultiSelection) 
        role_assignment_layout.addWidget(self.roles_list)
        self.save_roles_button = QtWidgets.QPushButton("Lưu Quyền")
        self.save_roles_button.clicked.connect(self.saveUserRoles)
        self.save_roles_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; border-radius: 5px; padding: 5px; } QPushButton:hover { background-color: #45a049; }")
        self.save_roles_button.setEnabled(False) 
        role_assignment_layout.addWidget(self.save_roles_button)
        right_tab_widget.addTab(role_assignment_widget, "Phân quyền cho Tài khoản")

        
        role_permission_management_widget = QtWidgets.QWidget()
        self.role_permission_management_layout = QtWidgets.QVBoxLayout(role_permission_management_widget)
        
        self.initRolePermissionManagementUI() 

        right_tab_widget.addTab(role_permission_management_widget, "Quản lý Vai trò và Quyền")

        main_layout.addLayout(left_layout)
        main_layout.addWidget(role_group) 
        self.setLayout(main_layout)

    def initRolePermissionManagementUI(self):
        
        role_management_group = QtWidgets.QGroupBox("Quản lý Vai trò")
        role_management_layout = QtWidgets.QVBoxLayout()

        role_form_layout = QtWidgets.QFormLayout()
        self.role_id_label = QtWidgets.QLabel("Mã vai trò (tự động): ")
        self.role_name_input = QtWidgets.QLineEdit()
        role_form_layout.addRow("Mã vai trò:", self.role_id_label)
        role_form_layout.addRow("Tên vai trò:", self.role_name_input)
        role_management_layout.addLayout(role_form_layout)

        role_buttons_layout = QtWidgets.QHBoxLayout()
        self.add_role_button = QtWidgets.QPushButton("Thêm Vai trò")
        self.add_role_button.clicked.connect(self.addRole)
        self.add_role_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; border-radius: 5px; padding: 5px; } QPushButton:hover { background-color: #45a049; }")
        role_buttons_layout.addWidget(self.add_role_button)

        self.edit_role_button = QtWidgets.QPushButton("Sửa Vai trò")
        self.edit_role_button.clicked.connect(self.editRole)
        self.edit_role_button.setStyleSheet("QPushButton { background-color: #008CBA; color: white; border-radius: 5px; padding: 5px; } QPushButton:hover { background-color: #007bb5; }")
        role_buttons_layout.addWidget(self.edit_role_button)

        self.delete_role_button = QtWidgets.QPushButton("Xóa Vai trò")
        self.delete_role_button.clicked.connect(self.deleteRole)
        self.delete_role_button.setStyleSheet("QPushButton { background-color: #f44336; color: white; border-radius: 5px; padding: 5px; } QPushButton:hover { background-color: #da190b; }")
        role_buttons_layout.addWidget(self.delete_role_button)
        role_management_layout.addLayout(role_buttons_layout)

        self.role_table = QtWidgets.QTableWidget(0, 2) 
        self.role_table.setHorizontalHeaderLabels(["Mã Vai trò", "Tên Vai trò"])
        self.role_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.role_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.role_table.itemSelectionChanged.connect(self.displayRoleDetailsAndPermissions)
        self.role_table.setColumnWidth(1, 180)
        role_management_layout.addWidget(self.role_table)
        role_management_group.setLayout(role_management_layout)
        self.role_permission_management_layout.addWidget(role_management_group)

        
        permission_assignment_group = QtWidgets.QGroupBox("Phân quyền cho Vai trò")
        permission_assignment_layout = QtWidgets.QVBoxLayout()

        self.selected_role_label = QtWidgets.QLabel("Chọn vai trò để phân quyền")
        font = self.selected_role_label.font()
        font.setBold(True)
        self.selected_role_label.setFont(font)
        permission_assignment_layout.addWidget(self.selected_role_label)

        self.permissions_list = QtWidgets.QListWidget()
        self.permissions_list.setSelectionMode(QtWidgets.QAbstractItemView.MultiSelection)
        permission_assignment_layout.addWidget(self.permissions_list)

        self.save_permissions_button = QtWidgets.QPushButton("Lưu Quyền Vai trò")
        self.save_permissions_button.clicked.connect(self.saveRolePermissions)
        self.save_permissions_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; border-radius: 5px; padding: 5px; } QPushButton:hover { background-color: #45a049; }")
        self.save_permissions_button.setEnabled(False) 
        permission_assignment_layout.addWidget(self.save_permissions_button)

        permission_assignment_group.setLayout(permission_assignment_layout)
        self.role_permission_management_layout.addWidget(permission_assignment_group)
       
    def loadUsers(self):
        
        try:
            
            self.user_table.setRowCount(0)
            
            
            query = QtSql.QSqlQuery(self.db)
            query.prepare("""
                SELECT MaTaiKhoan, TenDangNhap, HoTen, IsActive, NgayTao
                FROM dbo.TAIKHOAN
                ORDER BY MaTaiKhoan
            """)
            
            if not query.exec_():
                error = query.lastError()
                QtWidgets.QMessageBox.critical(self, "Lỗi", f"Không thể tải danh sách người dùng: {error.text()}")
                return
                
            
            while query.next():
                row = self.user_table.rowCount()
                self.user_table.insertRow(row)
                
                
                self.user_table.setItem(row, 0, QtWidgets.QTableWidgetItem(str(query.value(0))))  # MaTaiKhoan
                self.user_table.setItem(row, 1, QtWidgets.QTableWidgetItem(query.value(1)))      # TenDangNhap
                self.user_table.setItem(row, 2, QtWidgets.QTableWidgetItem(query.value(2)))      # HoTen
                self.user_table.setItem(row, 3, QtWidgets.QTableWidgetItem("Có" if query.value(3) else "Không"))  # IsActive
                
                
                ngay_tao = query.value(4)
                ngay_tao_str = ""
                if hasattr(ngay_tao, 'toString'):
                    ngay_tao_str = ngay_tao.toString("dd/MM/yyyy")
                elif hasattr(ngay_tao, 'strftime'):
                    ngay_tao_str = ngay_tao.strftime("%d/%m/%Y")
                elif isinstance(ngay_tao, str):
                    ngay_tao_str = ngay_tao[:10]
                else:
                    ngay_tao_str = str(ngay_tao)
                self.user_table.setItem(row, 4, QtWidgets.QTableWidgetItem(ngay_tao_str))  # NgayTao
                
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi không xác định: {str(e)}")

    def loadRoles(self):
        
        try:
            
            self.roles_list.clear()
            self.role_table.setRowCount(0)
            
            
            query = QtSql.QSqlQuery(self.db)
            query.prepare("""
                SELECT MaVaiTro, TenVaiTro
                FROM dbo.VAITRO
                ORDER BY MaVaiTro
            """)
            
            if not query.exec_():
                error = query.lastError()
                QtWidgets.QMessageBox.critical(self, "Lỗi", f"Không thể tải danh sách vai trò: {error.text()}")
                return
                
            
            while query.next():
                role_id = query.value(0)
                role_name = query.value(1)
                
                
                item_list = QtWidgets.QListWidgetItem(role_name)
                item_list.setData(Qt.UserRole, role_id)
                self.roles_list.addItem(item_list)

                
                row = self.role_table.rowCount()
                self.role_table.insertRow(row)
                self.role_table.setItem(row, 0, QtWidgets.QTableWidgetItem(str(role_id)))
                self.role_table.setItem(row, 1, QtWidgets.QTableWidgetItem(role_name))
                
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi không xác định khi tải vai trò: {str(e)}")

    def loadPermissions(self):
        
        try:
            self.permissions_list.clear()
            query = QtSql.QSqlQuery(self.db)
            query.prepare("""
                SELECT MaQuyen, TenQuyen
                FROM dbo.QUYEN
                ORDER BY MaQuyen
            """)
            if not query.exec_():
                error = query.lastError()
                QtWidgets.QMessageBox.critical(self, "Lỗi", f"Không thể tải danh sách quyền: {error.text()}")
                return
            while query.next():
                permission_id = query.value(0)
                permission_name = query.value(1)
                item = QtWidgets.QListWidgetItem(permission_name)
                item.setData(Qt.UserRole, permission_id)
                self.permissions_list.addItem(item)
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi không xác định khi tải quyền: {str(e)}")

    def displayUserDetailsAndRoles(self):
        selected_items = self.user_table.selectedItems()
        if not selected_items:
            self.clearUserForm()
            self.selected_user_label.setText("Chọn tài khoản để phân quyền")
            self.save_roles_button.setEnabled(False)
            for i in range(self.roles_list.count()):
                self.roles_list.item(i).setSelected(False)
            return
        
        selected_row = selected_items[0].row()
        user_id = int(self.user_table.item(selected_row, 0).text())
        username = self.user_table.item(selected_row, 1).text()
        fullname = self.user_table.item(selected_row, 2).text()
        is_active_text = self.user_table.item(selected_row, 3).text()
        is_active = True if is_active_text == "Có" else False

        self.user_id_label.setText(f"Mã tài khoản (tự động): {user_id}")
        self.username_input.setText(username)
        self.password_input.clear() 
        self.fullname_input.setText(fullname)
        self.is_active_checkbox.setChecked(is_active)

        self.selected_user_label.setText(f"Phân quyền cho: {username}")
        self.save_roles_button.setEnabled(True)

        current_user_roles = []
        if not self.db.isOpen():
            QtWidgets.QMessageBox.critical(self, "Lỗi kết nối", "Kết nối cơ sở dữ liệu đã đóng hoặc không hợp lệ.")
            return

        query = QtSql.QSqlQuery(self.db) 
        query.prepare("SELECT MaVaiTro FROM dbo.TAIKHOAN_VAITRO WHERE MaTaiKhoan = ?")
        query.addBindValue(user_id)
        if not query.exec_(): 
            error_text = query.lastError().text()
            db_error = query.lastError().databaseText()
            driver_error = query.lastError().driverText()
            full_error_message = f"Không thể tải vai trò người dùng: {error_text}\nDatabase Error: {db_error}\nDriver Error: {driver_error}"
            QtWidgets.QMessageBox.critical(self, "Lỗi", full_error_message)
            print(f"ERROR: {full_error_message}")
            query.finish()
            del query 
            return

        while query.next():
            current_user_roles.append(query.value(0))
        query.finish() 
        del query 
        
        for i in range(self.roles_list.count()):
            item = self.roles_list.item(i)
            ma_vai_tro = item.data(Qt.UserRole)
            item.setSelected(ma_vai_tro in current_user_roles)

    def clearUserForm(self):
        self.user_id_label.setText("Mã tài khoản (tự động): ")
        self.username_input.clear()
        self.password_input.clear()
        self.fullname_input.clear()
        self.is_active_checkbox.setChecked(True)

    def addUser(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        fullname = self.fullname_input.text().strip()
        is_active = 1 if self.is_active_checkbox.isChecked() else 0

        if not username or not password:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên đăng nhập và mật khẩu không được để trống!")
            return
        
        if not self.db.isOpen():
            QtWidgets.QMessageBox.critical(self, "Lỗi kết nối", "Kết nối cơ sở dữ liệu đã đóng hoặc không hợp lệ.")
            return

        query = QtSql.QSqlQuery(self.db)
        query.prepare("SELECT MaTaiKhoan FROM dbo.TAIKHOAN WHERE TenDangNhap = ?")
        query.addBindValue(username)
        if not query.exec_():
            error_text = query.lastError().text()
            db_error = query.lastError().databaseText()
            driver_error = query.lastError().driverText()
            full_error_message = f"Không thể kiểm tra tên đăng nhập: {error_text}\nDatabase Error: {db_error}\nDriver Error: {driver_error}"
            QtWidgets.QMessageBox.warning(self, "Lỗi", full_error_message)
            print(f"ERROR: {full_error_message}")
            query.finish()
            del query 
            return
        if query.next():
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên đăng nhập đã tồn tại!")
            query.finish()
            del query 
            return
        query.finish()
        del query 

        query2 = QtSql.QSqlQuery(self.db)
        query2.prepare("SELECT ISNULL(MAX(MaTaiKhoan), 0) + 1 FROM dbo.TAIKHOAN")
        if not query2.exec_(): 
            error_text = query2.lastError().text()
            db_error = query2.lastError().databaseText()
            driver_error = query2.lastError().driverText()
            full_error_message = f"Không thể lấy mã tài khoản mới: {error_text}\nDatabase Error: {db_error}\nDriver Error: {driver_error}"
            QtWidgets.QMessageBox.warning(self, "Lỗi", full_error_message)
            print(f"ERROR: {full_error_message}")
            query2.finish()
            del query2 
            return
        query2.next()
        new_user_id = query2.value(0)
        query2.finish()
        del query2 

        query3 = QtSql.QSqlQuery(self.db)
        query3.prepare("INSERT INTO dbo.TAIKHOAN (MaTaiKhoan, TenDangNhap, MatKhau, HoTen, NgayTao, IsActive) VALUES (?, ?, ?, ?, GETDATE(), ?)")
        query3.addBindValue(new_user_id)
        query3.addBindValue(username)
        query3.addBindValue(password) 
        query3.addBindValue(fullname)
        query3.addBindValue(is_active)
        if not query3.exec_(): 
            error_text = query3.lastError().text()
            db_error = query3.lastError().databaseText()
            driver_error = query3.lastError().driverText()
            full_error_message = f"Không thể thêm tài khoản: {error_text}\nDatabase Error: {db_error}\nDriver Error: {driver_error}"
            QtWidgets.QMessageBox.warning(self, "Lỗi", full_error_message)
            print(f"ERROR: {full_error_message}")
            query3.finish()
            del query3 
            return

        QtWidgets.QMessageBox.information(self, "Thành công", "Đã thêm tài khoản mới!")
        self.clearUserForm()
        self.loadUsers()
        query3.finish()
        del query3 

    def editUser(self):
        selected_items = self.user_table.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn tài khoản để sửa!")
            return

        selected_row = selected_items[0].row()
        user_id = int(self.user_table.item(selected_row, 0).text())
        username = self.username_input.text().strip()
        password = self.password_input.text().strip() 
        fullname = self.fullname_input.text().strip()
        is_active = 1 if self.is_active_checkbox.isChecked() else 0

        if not username:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên đăng nhập không được để trống!")
            return

        if not self.db.isOpen():
            QtWidgets.QMessageBox.critical(self, "Lỗi kết nối", "Kết nối cơ sở dữ liệu đã đóng hoặc không hợp lệ.")
            return

        query_check = QtSql.QSqlQuery(self.db)
        query_check.prepare("SELECT MaTaiKhoan FROM dbo.TAIKHOAN WHERE TenDangNhap = ? AND MaTaiKhoan != ?")
        query_check.addBindValue(username)
        query_check.addBindValue(user_id)
        if not query_check.exec_():
            error_text = query_check.lastError().text()
            db_error = query_check.lastError().databaseText()
            driver_error = query_check.lastError().driverText()
            full_error_message = f"Không thể kiểm tra tên đăng nhập: {error_text}\nDatabase Error: {db_error}\nDriver Error: {driver_error}"
            QtWidgets.QMessageBox.warning(self, "Lỗi", full_error_message)
            print(f"ERROR: {full_error_message}")
            query_check.finish()
            del query_check 
            return
        if query_check.next():
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên đăng nhập đã tồn tại cho tài khoản khác!")
            query_check.finish()
            del query_check 
            return
        query_check.finish()
        del query_check 

        query_update = QtSql.QSqlQuery(self.db)
        if password: 
            query_update.prepare("UPDATE dbo.TAIKHOAN SET TenDangNhap = ?, MatKhau = ?, HoTen = ?, IsActive = ? WHERE MaTaiKhoan = ?")
            query_update.addBindValue(username)
            query_update.addBindValue(password)
            query_update.addBindValue(fullname)
            query_update.addBindValue(is_active)
            query_update.addBindValue(user_id)
        else: 
            query_update.prepare("UPDATE dbo.TAIKHOAN SET TenDangNhap = ?, HoTen = ?, IsActive = ? WHERE MaTaiKhoan = ?")
            query_update.addBindValue(username)
            query_update.addBindValue(fullname)
            query_update.addBindValue(is_active)
            query_update.addBindValue(user_id)
        if not query_update.exec_(): 
            error_text = query_update.lastError().text()
            db_error = query_update.lastError().databaseText()
            driver_error = query_update.lastError().driverText()
            full_error_message = f"Không thể cập nhật tài khoản: {error_text}\nDatabase Error: {db_error}\nDriver Error: {driver_error}"
            QtWidgets.QMessageBox.warning(self, "Lỗi", full_error_message)
            print(f"ERROR: {full_error_message}")
            query_update.finish()
            del query_update 
            return

        QtWidgets.QMessageBox.information(self, "Thành công", "Đã cập nhật tài khoản!")
        self.clearUserForm()
        self.loadUsers()
        query_update.finish()
        del query_update 

    def deleteUser(self):
        selected_items = self.user_table.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn tài khoản để xóa!")
            return

        selected_row = selected_items[0].row()
        user_id = int(self.user_table.item(selected_row, 0).text())
        username = self.user_table.item(selected_row, 1).text()

        if user_id == 1: 
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Không thể xóa tài khoản Admin mặc định.")
            return

        reply = QtWidgets.QMessageBox.question(self, "Xác nhận xóa", f"Bạn có chắc muốn xóa tài khoản '{username}'?",
                                                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
                                                QtWidgets.QMessageBox.No)

        if reply == QtWidgets.QMessageBox.Yes:
            if not self.db.isOpen():
                QtWidgets.QMessageBox.critical(self, "Lỗi kết nối", "Kết nối cơ sở dữ liệu đã đóng hoặc không hợp lệ.")
                return

            if not self.db.transaction():
                QtWidgets.QMessageBox.critical(self, "Lỗi", "Không thể bắt đầu giao dịch!")
                return
            try:
                # Delete roles first
                query_delete_roles = QtSql.QSqlQuery(self.db)
                query_delete_roles.prepare("DELETE FROM dbo.TAIKHOAN_VAITRO WHERE MaTaiKhoan = ?")
                query_delete_roles.addBindValue(user_id)
                if not query_delete_roles.exec_():
                    raise Exception(query_delete_roles.lastError().text())
                query_delete_roles.finish()
                del query_delete_roles 

                # Then delete user account
                query_delete_user = QtSql.QSqlQuery(self.db)
                query_delete_user.prepare("DELETE FROM dbo.TAIKHOAN WHERE MaTaiKhoan = ?")
                query_delete_user.addBindValue(user_id)
                if not query_delete_user.exec_():
                    raise Exception(query_delete_user.lastError().text())
                query_delete_user.finish()
                del query_delete_user 
                
                self.db.commit()
                QtWidgets.QMessageBox.information(self, "Thành công", "Đã xóa tài khoản!")
                self.clearUserForm()
                self.loadUsers()
            except Exception as e:
                self.db.rollback()
                QtWidgets.QMessageBox.critical(self, "Lỗi", f"Không thể xóa tài khoản: {str(e)}")

    def saveUserRoles(self):
        selected_items = self.user_table.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn tài khoản để phân quyền!")
            return
        
        selected_row = selected_items[0].row()
        user_id = int(self.user_table.item(selected_row, 0).text())

        # Get selected roles from the list widget
        selected_roles_ma = [item.data(Qt.UserRole) for item in self.roles_list.selectedItems()]

        if not self.db.isOpen():
            QtWidgets.QMessageBox.critical(self, "Lỗi kết nối", "Kết nối cơ sở dữ liệu đã đóng hoặc không hợp lệ.")
            return

        if not self.db.transaction():
            QtWidgets.QMessageBox.critical(self, "Lỗi", "Không thể bắt đầu giao dịch!")
            return

        try:
            # Delete existing roles for the user
            query_delete = QtSql.QSqlQuery(self.db)
            query_delete.prepare("DELETE FROM dbo.TAIKHOAN_VAITRO WHERE MaTaiKhoan = ?")
            query_delete.addBindValue(user_id)
            if not query_delete.exec_():
                raise Exception(query_delete.lastError().text())
            query_delete.finish()
            del query_delete 

            # Insert new selected roles
            for role_id in selected_roles_ma:
                query_insert = QtSql.QSqlQuery(self.db)
                query_insert.prepare("INSERT INTO dbo.TAIKHOAN_VAITRO (MaTaiKhoan, MaVaiTro) VALUES (?, ?)")
                query_insert.addBindValue(user_id)
                query_insert.addBindValue(role_id)
                if not query_insert.exec_():
                    raise Exception(query_insert.lastError().text())
                query_insert.finish()
                del query_insert 
            
            self.db.commit()
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã lưu phân quyền cho tài khoản!")
        except Exception as e:
            self.db.rollback()
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Không thể lưu phân quyền: {str(e)}")

    def displayRoleDetailsAndPermissions(self):
        selected_items = self.role_table.selectedItems()
        if not selected_items:
            self.clearRoleForm()
            self.selected_role_label.setText("Chọn vai trò để phân quyền")
            self.save_permissions_button.setEnabled(False)
            for i in range(self.permissions_list.count()):
                self.permissions_list.item(i).setSelected(False)
            return
        
        selected_row = selected_items[0].row()
        role_id = int(self.role_table.item(selected_row, 0).text())
        role_name = self.role_table.item(selected_row, 1).text()

        self.role_id_label.setText(f"Mã vai trò (tự động): {role_id}")
        self.role_name_input.setText(role_name)
        self.selected_role_label.setText(f"Phân quyền cho vai trò: {role_name}")
        self.save_permissions_button.setEnabled(True)

        current_role_permissions = []
        if not self.db.isOpen():
            QtWidgets.QMessageBox.critical(self, "Lỗi kết nối", "Kết nối cơ sở dữ liệu đã đóng hoặc không hợp lệ.")
            return

        query = QtSql.QSqlQuery(self.db) 
        sql_query_string = "SELECT MaQuyen FROM dbo.VAITRO_QUYEN WHERE MaVaiTro = ?"
        print(f"DEBUG: Executing query in displayRoleDetailsAndPermissions: {sql_query_string} with role_id: {role_id}")
        query.prepare(sql_query_string)
        query.addBindValue(role_id)
        if not query.exec_():
            error_text = query.lastError().text()
            db_error = query.lastError().databaseText()
            driver_error = query.lastError().driverText()
            full_error_message = f"Không thể tải quyền của vai trò: {error_text}\nDatabase Error: {db_error}\nDriver Error: {driver_error}"
            QtWidgets.QMessageBox.critical(self, "Lỗi", full_error_message)
            print(f"ERROR in displayRoleDetailsAndPermissions: {full_error_message}")
            query.finish()
            del query 
            return

        while query.next():
            current_role_permissions.append(query.value(0))
        query.finish() 
        del query 
        
        for i in range(self.permissions_list.count()):
            item = self.permissions_list.item(i)
            ma_quyen = item.data(Qt.UserRole)
            item.setSelected(ma_quyen in current_role_permissions)

    def clearRoleForm(self):
        self.role_id_label.setText("Mã vai trò (tự động): ")
        self.role_name_input.clear()

    def addRole(self):
        role_name = self.role_name_input.text().strip()

        if not role_name:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên vai trò không được để trống!")
            return
        
        if not self.db.isOpen():
            QtWidgets.QMessageBox.critical(self, "Lỗi kết nối", "Kết nối cơ sở dữ liệu đã đóng hoặc không hợp lệ.")
            return

        query = QtSql.QSqlQuery(self.db)
        query.prepare("SELECT MaVaiTro FROM dbo.VAITRO WHERE TenVaiTro = ?")
        query.addBindValue(role_name)
        if not query.exec_():
            error_text = query.lastError().text()
            db_error = query.lastError().databaseText()
            driver_error = query.lastError().driverText()
            full_error_message = f"Không thể kiểm tra tên vai trò: {error_text}\nDatabase Error: {db_error}\nDriver Error: {driver_error}"
            QtWidgets.QMessageBox.warning(self, "Lỗi", full_error_message)
            print(f"ERROR: {full_error_message}")
            query.finish()
            del query 
            return
        if query.next():
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên vai trò đã tồn tại!")
            query.finish()
            del query 
            return
        query.finish()
        del query 

        query2 = QtSql.QSqlQuery(self.db)
        query2.prepare("SELECT ISNULL(MAX(MaVaiTro), 0) + 1 FROM dbo.VAITRO")
        if not query2.exec_():
            error_text = query2.lastError().text()
            db_error = query2.lastError().databaseText()
            driver_error = query2.lastError().driverText()
            full_error_message = f"Không thể lấy mã vai trò mới: {error_text}\nDatabase Error: {db_error}\nDriver Error: {driver_error}"
            QtWidgets.QMessageBox.warning(self, "Lỗi", full_error_message)
            print(f"ERROR: {full_error_message}")
            query2.finish()
            del query2 
            return
        query2.next()
        new_role_id = query2.value(0)
        query2.finish()
        del query2 

        query3 = QtSql.QSqlQuery(self.db)
        query3.prepare("INSERT INTO dbo.VAITRO (MaVaiTro, TenVaiTro) VALUES (?, ?)")
        query3.addBindValue(new_role_id)
        query3.addBindValue(role_name)
        if not query3.exec_():
            error_text = query3.lastError().text()
            db_error = query3.lastError().databaseText()
            driver_error = query3.lastError().driverText()
            full_error_message = f"Không thể thêm vai trò: {error_text}\nDatabase Error: {db_error}\nDriver Error: {driver_error}"
            QtWidgets.QMessageBox.warning(self, "Lỗi", full_error_message)
            print(f"ERROR: {full_error_message}")
            query3.finish()
            del query3 
            return

        QtWidgets.QMessageBox.information(self, "Thành công", "Đã thêm vai trò mới!")
        self.clearRoleForm()
        self.loadRoles()
        query3.finish()
        del query3 

    def editRole(self):
        selected_items = self.role_table.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn vai trò để sửa!")
            return

        selected_row = selected_items[0].row()
        role_id = int(self.role_table.item(selected_row, 0).text())
        role_name = self.role_name_input.text().strip()

        if not role_name:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên vai trò không được để trống!")
            return

        if not self.db.isOpen():
            QtWidgets.QMessageBox.critical(self, "Lỗi kết nối", "Kết nối cơ sở dữ liệu đã đóng hoặc không hợp lệ.")
            return

        query_check = QtSql.QSqlQuery(self.db)
        query_check.prepare("SELECT MaVaiTro FROM dbo.VAITRO WHERE TenVaiTro = ? AND MaVaiTro != ?")
        query_check.addBindValue(role_name)
        query_check.addBindValue(role_id)
        if not query_check.exec_():
            error_text = query_check.lastError().text()
            db_error = query_check.lastError().databaseText()
            driver_error = query_check.lastError().driverText()
            full_error_message = f"Không thể kiểm tra tên vai trò: {error_text}\nDatabase Error: {db_error}\nDriver Error: {driver_error}"
            QtWidgets.QMessageBox.warning(self, "Lỗi", full_error_message)
            print(f"ERROR: {full_error_message}")
            query_check.finish()
            del query_check 
            return
        if query_check.next():
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Tên vai trò đã tồn tại cho vai trò khác!")
            query_check.finish()
            del query_check 
            return
        query_check.finish()
        del query_check 

        query_update = QtSql.QSqlQuery(self.db)
        query_update.prepare("UPDATE dbo.VAITRO SET TenVaiTro = ? WHERE MaVaiTro = ?")
        query_update.addBindValue(role_name)
        query_update.addBindValue(role_id)
        if not query_update.exec_(): 
            error_text = query_update.lastError().text()
            db_error = query_update.lastError().databaseText()
            driver_error = query_update.lastError().driverText()
            full_error_message = f"Không thể cập nhật vai trò: {error_text}\nDatabase Error: {db_error}\nDriver Error: {driver_error}"
            QtWidgets.QMessageBox.warning(self, "Lỗi", full_error_message)
            print(f"ERROR: {full_error_message}")
            query_update.finish()
            del query_update 
            return

        QtWidgets.QMessageBox.information(self, "Thành công", "Đã cập nhật vai trò!")
        self.clearRoleForm()
        self.loadRoles()
        query_update.finish()
        del query_update 

    def deleteRole(self):
        selected_items = self.role_table.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn vai trò để xóa!")
            return

        selected_row = selected_items[0].row()
        role_id = int(self.role_table.item(selected_row, 0).text())
        role_name = self.role_table.item(selected_row, 1).text()

        reply = QtWidgets.QMessageBox.question(self, "Xác nhận xóa", f"Bạn có chắc muốn xóa vai trò '{role_name}'?",
                                                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
                                                QtWidgets.QMessageBox.No)

        if reply == QtWidgets.QMessageBox.Yes:
            if not self.db.isOpen():
                QtWidgets.QMessageBox.critical(self, "Lỗi kết nối", "Kết nối cơ sở dữ liệu đã đóng hoặc không hợp lệ.")
                return

            if not self.db.transaction():
                QtWidgets.QMessageBox.critical(self, "Lỗi", "Không thể bắt đầu giao dịch!")
                return
            try:
                # Delete from VAITRO_QUYEN first
                query_delete_permissions = QtSql.QSqlQuery(self.db)
                query_delete_permissions.prepare("DELETE FROM dbo.VAITRO_QUYEN WHERE MaVaiTro = ?")
                query_delete_permissions.addBindValue(role_id)
                if not query_delete_permissions.exec_():
                    raise Exception(query_delete_permissions.lastError().text())
                query_delete_permissions.finish()
                del query_delete_permissions 

                # Delete from TAIKHOAN_VAITRO
                query_delete_user_roles = QtSql.QSqlQuery(self.db)
                query_delete_user_roles.prepare("DELETE FROM dbo.TAIKHOAN_VAITRO WHERE MaVaiTro = ?")
                query_delete_user_roles.addBindValue(role_id)
                if not query_delete_user_roles.exec_():
                    raise Exception(query_delete_user_roles.lastError().text())
                query_delete_user_roles.finish()
                del query_delete_user_roles 

                # Then delete role itself
                query_delete_role = QtSql.QSqlQuery(self.db)
                query_delete_role.prepare("DELETE FROM dbo.VAITRO WHERE MaVaiTro = ?")
                query_delete_role.addBindValue(role_id)
                if not query_delete_role.exec_():
                    raise Exception(query_delete_role.lastError().text())
                query_delete_role.finish()
                del query_delete_role 
                
                self.db.commit()
                QtWidgets.QMessageBox.information(self, "Thành công", "Đã xóa vai trò!")
                self.clearRoleForm()
                self.loadRoles()
            except Exception as e:
                self.db.rollback()
                QtWidgets.QMessageBox.critical(self, "Lỗi", f"Không thể xóa vai trò: {str(e)}")

    def saveRolePermissions(self):
        selected_items = self.role_table.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn vai trò để phân quyền!")
            return
        
        selected_row = selected_items[0].row()
        role_id = int(self.role_table.item(selected_row, 0).text())

        selected_permissions_ma = [item.data(Qt.UserRole) for item in self.permissions_list.selectedItems()]

        if not self.db.isOpen():
            QtWidgets.QMessageBox.critical(self, "Lỗi kết nối", "Kết nối cơ sở dữ liệu đã đóng hoặc không hợp lệ.")
            return

        if not self.db.transaction():
            QtWidgets.QMessageBox.critical(self, "Lỗi", "Không thể bắt đầu giao dịch!")
            return

        try:
            # Delete existing permissions for the role
            query_delete = QtSql.QSqlQuery(self.db)
            query_delete.prepare("DELETE FROM dbo.VAITRO_QUYEN WHERE MaVaiTro = ?")
            query_delete.addBindValue(role_id)
            if not query_delete.exec_():
                raise Exception(query_delete.lastError().text())
            query_delete.finish()
            del query_delete 

            # Insert new selected permissions
            for permission_id in selected_permissions_ma:
                query_insert = QtSql.QSqlQuery(self.db)
                query_insert.prepare("INSERT INTO dbo.VAITRO_QUYEN (MaVaiTro, MaQuyen) VALUES (?, ?)")
                query_insert.addBindValue(role_id)
                query_insert.addBindValue(permission_id)
                if not query_insert.exec_():
                    raise Exception(query_insert.lastError().text())
                query_insert.finish()
                del query_insert 
            
            self.db.commit()
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã lưu quyền cho vai trò!")
        except Exception as e:
            self.db.rollback()
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Không thể lưu quyền vai trò: {str(e)}")