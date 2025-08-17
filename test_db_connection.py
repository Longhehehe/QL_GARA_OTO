from PyQt5 import QtSql, QtWidgets
import sys

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)

    if not QtSql.QSqlDatabase.isDriverAvailable('QODBC'):
        print('Driver QODBC không khả dụng!')
        QtWidgets.QMessageBox.critical(None, "Lỗi Driver", "Driver QODBC không khả dụng! Vui lòng cài đặt ODBC Driver cho SQL Server.")
        sys.exit(1)
        
    db = QtSql.QSqlDatabase.addDatabase('QODBC')
    connection_string = (
        'Driver={ODBC Driver 18 for SQL Server};'
        'Server=LONG;' # <<< Đảm bảo tên máy chủ này đúng
        'Database=QLGARAOTO;' # <<< Đảm bảo tên cơ sở dữ liệu này đúng
        'Trusted_Connection=yes;' # <<< Kiểm tra xem đây có phải là phương thức xác thực chính xác không
    )
    db.setDatabaseName(connection_string)

    if not db.open():
        print('Không thể kết nối SQL Server!')
        print('Lỗi:', db.lastError().text())
        QtWidgets.QMessageBox.critical(None, "Lỗi kết nối cơ sở dữ liệu", "Không thể kết nối đến cơ sở dữ liệu.\\nVui lòng kiểm tra lại cấu hình kết nối.")
        sys.exit(1)
    else:
        print('Kết nối SQL Server thành công!')

        
        print("\n--- Thử tải danh sách tài khoản ---")
        query = QtSql.QSqlQuery(db)
        query.prepare("SELECT MaTaiKhoan, TenDangNhap, HoTen FROM TAIKHOAN ORDER BY MaTaiKhoan")

        if not query.exec_():
            print(f"Lỗi khi tải danh sách tài khoản: {query.lastError().text()}")
            QtWidgets.QMessageBox.critical(None, "Lỗi tải tài khoản", f"Không thể tải danh sách tài khoản: {query.lastError().text()}")
        else:
            print("Tải danh sách tài khoản thành công:")
            while query.next():
                print(f"  ID: {query.value(0)}, Username: {query.value(1)}, FullName: {query.value(2)}")
        query.finish()
        del query

        
        print("\n--- Thử tải danh sách vai trò ---")
        query_roles = QtSql.QSqlQuery(db)
        query_roles.prepare("SELECT MaVaiTro, TenVaiTro FROM VAITRO ORDER BY TenVaiTro")

        if not query_roles.exec_():
            print(f"Lỗi khi tải danh sách vai trò: {query_roles.lastError().text()}")
            QtWidgets.QMessageBox.critical(None, "Lỗi tải vai trò", f"Không thể tải danh sách vai trò: {query_roles.lastError().text()}")
        else:
            print("Tải danh sách vai trò thành công:")
            while query_roles.next():
                print(f"  ID: {query_roles.value(0)}, Role: {query_roles.value(1)}")
        query_roles.finish()
        del query_roles

        db.close()
        print("\nKết nối cơ sở dữ liệu đã đóng.")
    
    sys.exit(app.exec_())