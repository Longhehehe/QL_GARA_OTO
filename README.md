# Ứng dụng Quản lý Gara Ô tô

Ứng dụng quản lý gara ô tô với các chức năng chính:
- Quản lý thông tin xe và khách hàng
- Quản lý dịch vụ sửa chữa
- Quản lý nhân viên và phân công công việc
- Quản lý hóa đơn và thanh toán
- Báo cáo thống kê

## 1. Yêu cầu hệ thống
- Python 3.7 trở lên
- Microsoft SQL Server (bản Express/Standard/Developer đều được)
- pip (Python package manager)

## 2. Cài đặt driver kết nối SQL Server

App sử dụng **pyodbc** để kết nối với Microsoft SQL Server.

### Cài đặt pyodbc:
```bash
pip install pyodbc
```

### Cài đặt ODBC Driver cho SQL Server
- Tải và cài đặt **ODBC Driver 17 for SQL Server** (hoặc bản mới hơn) tại:
  - [Download ODBC Driver for SQL Server](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)
- Sau khi cài đặt, kiểm tra trong ODBC Data Sources (Windows) phải có mục "ODBC Driver 17 for SQL Server" hoặc tương tự.

## 3. Cài đặt các thư viện Python cần thiết

```bash
pip install -r requirements.txt
```

Nếu chưa có file `requirements.txt`, bạn có thể cài đặt các thư viện chính:
```bash
pip install pyqt5 pyodbc
```

## 4. Cấu hình kết nối cơ sở dữ liệu

- Mở file cấu hình (ví dụ: `Settings.py` hoặc file cấu hình kết nối trong app).
- Sửa các thông số kết nối cho phù hợp với SQL Server của bạn:
  - **Server**: Tên máy chủ SQL Server (ví dụ: `localhost\\SQLEXPRESS`)
  - **Database**: QLGARAOTO
  - **User**: Tài khoản SQL Server
  - **Password**: Mật khẩu SQL Server

Ví dụ chuỗi kết nối:
```python
conn_str = 'DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=QLGARAOTO;UID=sa;PWD=your_password'
```

## 5. Khởi tạo cơ sở dữ liệu

- Chạy script SQL tạo database và các bảng (file ví dụ: `database_setup.sql`) trên SQL Server Management Studio (SSMS) hoặc Azure Data Studio.
- Đảm bảo database và các bảng đã được tạo thành công trước khi chạy app.

## 6. Chạy ứng dụng

```bash
python Quanlygara.py
```

- Giao diện chính sẽ xuất hiện, đăng nhập bằng tài khoản quản trị hoặc tài khoản đã được tạo.

## 7. Lưu ý
- Đảm bảo SQL Server đang chạy và cho phép kết nối từ app.
- Nếu gặp lỗi kết nối, kiểm tra lại driver ODBC, thông tin tài khoản, firewall và cấu hình SQL Server.

## 8. Tài liệu tham khảo
- [PyQt Tutorial](https://www.pythontutorial.net/pyqt/)
- [ODBC Driver for SQL Server](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)
- [SQL Server Management Studio](https://learn.microsoft.com/en-us/ssms/sql-server-management-studio-ssms)

## Hướng dẫn sử dụng

1. Đăng nhập: Người dùng tự thêm mật khẩu và tài khoản vào microsoft sql server
2. Các chức năng chính:
- Tiếp nhận xe: Quản lý phiếu tiếp nhận xe
- Sửa chữa: Quản lý phiếu sửa chữa và phụ tùng
- Khách hàng: Quản lý thông tin khách hàng và xe
- TRA CỨU QUẢN LÝ XE
- Kho: Quản lý kho phụ tùng
- Báo cáo: Xem các báo cáo thống kê
- Cài đặt: Cấu hình THAMSO TRONG BẢNG THAM SỐ

## Hỗ trợ

Nếu có vấn đề hoặc cần hỗ trợ, vui lòng tạo issue trên repository. 

