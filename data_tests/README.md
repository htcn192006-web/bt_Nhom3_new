
# Dữ liệu kiểm thử chức năng đăng nhập

## 1. Nguồn dữ liệu

Dữ liệu tài khoản được lấy từ bảng `users`
trong cơ sở dữ liệu `software_testing_lab_selenium`.

Sử dụng 4 tài khoản sinh viên đầu tiên:

- sv001 – Nguyễn Minh An
- sv002 – Trần Thu Bình
- sv003 – Lê Hoàng Chi
- sv004 – Phạm Gia Dũng

## 2. Mật khẩu kiểm thử

Mật khẩu kiểm thử được cung cấp là:

Lab@12345

Mật khẩu này được sử dụng cho cả 4 tài khoản
trong bộ dữ liệu kiểm thử.

Lưu ý: Mật khẩu trong cơ sở dữ liệu được lưu
dưới dạng bcrypt hash. Cần xác minh mật khẩu
thực tế trước khi kết luận đăng nhập thành công.

## 3. Phạm vi sử dụng

File login_accounts.json được sử dụng để:

- Kiểm thử đăng nhập thành công.
- Kiểm thử đăng nhập với mật khẩu sai.
- Kiểm thử đăng nhập với tài khoản không tồn tại.

Chỉ sử dụng dữ liệu trong môi trường kiểm thử.
Không đưa mật khẩu thật lên kho mã nguồn công khai.
