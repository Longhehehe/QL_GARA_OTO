from PyQt5 import QtWidgets, QtSql, QtCore

class LoginDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Đăng nhập")
        self.setFixedSize(600, 580)
        self.user_id = None
        self.user_permissions = []
        self.initUI()

    def initUI(self):
        layout = QtWidgets.QVBoxLayout()

        self.username_input = QtWidgets.QLineEdit()
        self.username_input.setPlaceholderText("Tên đăng nhập")
        layout.addWidget(self.username_input)

        self.password_input = QtWidgets.QLineEdit()
        self.password_input.setPlaceholderText("Mật khẩu")
        self.password_input.setEchoMode(QtWidgets.QLineEdit.Password)
        layout.addWidget(self.password_input)

        self.login_button = QtWidgets.QPushButton("Đăng nhập")
        self.login_button.clicked.connect(self.handleLogin)
        layout.addWidget(self.login_button)

        self.message_label = QtWidgets.QLabel("")
        self.message_label.setStyleSheet("color: red")
        layout.addWidget(self.message_label)

        layout.addStretch()
        self.setLayout(layout)

    def handleLogin(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not username or not password:
            self.message_label.setText("Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu.")
            return

        query = QtSql.QSqlQuery()
        query.prepare("SELECT MatKhau, MaTaiKhoan, HoTen, IsActive FROM TAIKHOAN WHERE TenDangNhap = ?")
        query.addBindValue(username)

        if not query.exec_():
            self.message_label.setText(f"Lỗi truy vấn cơ sở dữ liệu: {query.lastError().text()}")
            return

        if query.next():
            stored_password = query.value(0)
            user_id = query.value(1)
            user_name = query.value(2)
            is_active = query.value(3)

            if not is_active:
                self.message_label.setText("Tài khoản của bạn đã bị vô hiệu hóa.")
                return

            if password == stored_password:
                self.message_label.setText("")
                QtWidgets.QMessageBox.information(self, "Thành công", "Đăng nhập thành công!")
                
                # Lưu thông tin người dùng
                self.user_id = user_id
                
                # Lấy danh sách quyền của người dùng
                permissions_query = QtSql.QSqlQuery()
                permissions_query.prepare("""
                    SELECT DISTINCT q.MaQuyen
                    FROM dbo.TAIKHOAN_VAITRO tv
                    JOIN dbo.VAITRO_QUYEN vq ON tv.MaVaiTro = vq.MaVaiTro
                    JOIN dbo.QUYEN q ON vq.MaQuyen = q.MaQuyen
                    WHERE tv.MaTaiKhoan = ?
                """)
                permissions_query.addBindValue(user_id)
                
                if permissions_query.exec_():
                    while permissions_query.next():
                        self.user_permissions.append(permissions_query.value(0))
                
                self.accept()
            else:
                self.message_label.setText("Tên đăng nhập hoặc mật khẩu không đúng.")
        else:
            self.message_label.setText("Tên đăng nhập hoặc mật khẩu không đúng.") 