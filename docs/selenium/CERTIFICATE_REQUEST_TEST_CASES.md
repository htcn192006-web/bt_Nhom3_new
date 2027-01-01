# Bộ test case Selenium — Đăng nhập và giấy xác nhận

## Cơ sở và giới hạn

Các Expected Result dưới đây được đối chiếu với hành vi hiện có trong `routes/web.php`, `AuthController`, `CertificateRequestController`, `CertificateRequestService`, `CertificateRequest`, migration `certificate_requests` và các Blade view. Trong snapshot này không tìm thấy tài liệu SRS Bài 2 riêng (README có tham chiếu tới các tài liệu bài 2 nhưng các file đó không có trong repo). Vì vậy đây là trace theo contract trong mã nguồn, chưa phải xác nhận đầy đủ với SRS chính thức. Không suy diễn thêm kết quả ngoài những hành vi thể hiện trong mã.

Tất cả tài khoản/địa chỉ email dùng trong ca chạy là dữ liệu giả do `SeleniumTestSeeder` tạo ra trong DB Selenium chuyên biệt; không sử dụng danh sách sinh viên nhập sẵn.

## Login

| ID | Mục tiêu / dữ liệu | Bước thực hiện | Expected Result theo mã nguồn |
|---|---|---|---|
| LG01 | Trang đăng nhập và kiểu che mật khẩu | Mở `/login`; kiểm tra form, username, password, nút gửi và thuộc tính `type` | Các control hiển thị; password có `type=password`. |
| LG02 | Bỏ trống cả hai trường | Gửi form rỗng | Ở lại trang đăng nhập; các trường username/password được đánh dấu lỗi; thông báo xác thực bắt buộc xuất hiện. |
| LG03 | Username dài 51 ký tự | Nhập username 51 ký tự và gửi | Bị từ chối với thông báo username tối đa 50 ký tự. |
| LG04 | Password dài 51 ký tự | Nhập username hợp lệ về định dạng, password 51 ký tự và gửi | Bị từ chối với thông báo password tối đa 50 ký tự. |
| LG05 | Đăng nhập bằng username đúng | Dùng `qa-student-001` và mật khẩu cấu hình cục bộ | Đăng nhập thành công và tới dashboard. |
| LG06 | Đăng nhập bằng email đúng | Dùng email `.test` của fixture và mật khẩu cấu hình cục bộ | Đăng nhập thành công và tới dashboard. |
| LG07 | Thông tin đăng nhập sai | Dùng username không có trong fixture và mật khẩu giả | Ở lại login, có thông báo lỗi; password không xuất hiện trong thông báo hoặc URL. |

## Giấy xác nhận và luồng chung

| ID | Mục tiêu / dữ liệu | Bước thực hiện | Expected Result theo mã nguồn |
|---|---|---|---|
| CE01 | Trang đăng ký / lịch sử | Đăng nhập bằng tài khoản sinh viên; mở `/certificates` | Trang có form, bảng lịch sử và đúng các option loại giấy/mục đích hiện định nghĩa trong model. |
| CE02 | Các trường bắt buộc | Xóa email, không chọn loại giấy/mục đích/hình thức nhận, không nhập số lượng, không xác nhận rồi gửi | Mỗi trường bắt buộc có thông báo lỗi; không tạo yêu cầu thành công. |
| CE03 | Biên/kiểu số lượng | Gửi với số lượng `0`, `1.5` và `6`, các trường khác hợp lệ | Cả ba lần đều bị từ chối; số lượng phải là số nguyên từ 1 đến 5. |
| CE04 | Email sai định dạng | Nhập `not-an-email`, các trường khác hợp lệ rồi gửi | Trường email có lỗi định dạng; không tạo yêu cầu. |
| CE05 | Biên độ dài mục đích khác | Chọn “Mục đích khác”; gửi lần lượt 9 và 501 ký tự | Cả hai lần báo lỗi; yêu cầu tối thiểu 10 và tối đa 500 ký tự sau khi bỏ khoảng trắng hai đầu. |
| CE06 | Tạo yêu cầu hợp lệ | Tạo giấy học phí, mục đích hợp lệ, số lượng 1, email `.test`, chọn hình thức nhận và xác nhận | Có thông báo `CERT_REQUEST_CREATED`; yêu cầu mới xuất hiện trong lịch sử với trạng thái chờ xử lý. |
| CE07 | Trùng yêu cầu đang chờ | Gửi thêm loại giấy đang có yêu cầu `SELENIUM-PENDING-001` ở trạng thái pending | Bị từ chối với mã `CERT_REQUEST_DUPLICATE`; không tạo yêu cầu thứ hai cùng loại đang chờ. |
| GN01 | Chưa đăng nhập | Mở trực tiếp `/certificates` | Middleware auth chuyển người dùng về `/login`. |
| GN02 | Hủy yêu cầu pending | Trong lịch sử, mở hủy với `SELENIUM-PENDING-001`, xác nhận | Yêu cầu chuyển thành `cancelled`, vẫn còn trong lịch sử và không còn nút hủy. |
| GN03 | Cô lập lịch sử giữa hai sinh viên | Đăng nhập bằng `qa-student-002`, mở trang giấy xác nhận | Lịch sử không hiển thị yêu cầu của `qa-student-001`; fixture thứ hai có lịch sử rỗng. |

`CE03` có ba giá trị, `CE05` có hai; 17 mã case tương ứng 20 lần thực thi khi chạy đầy đủ.
