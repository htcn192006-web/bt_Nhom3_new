# Traceability matrix — Bài 2

> **Giới hạn:** không có file SRS Bài 2 riêng trong snapshot repo. Cột “contract trong mã” dẫn đến các route, validation rules, messages và service rules đang có; đây chưa phải đối chiếu với bản SRS ngoài repo.

| Contract quan sát được trong mã nguồn | Ca kiểm thử | Automation / assertion chính |
|---|---|---|
| Guest được truy cập GET `/login`; form có username, password, submit; password là input ẩn (`routes/web.php`, `resources/views/auth/login.blade.php`) | LG01 | Form/control hiển thị, `type=password`. |
| POST `/login` yêu cầu `login` và `password` (`AuthController::store`) | LG02 | Lỗi bắt buộc và `aria-invalid` cho cả hai trường. |
| Username và password tối đa 50 ký tự (`AuthController::store`) | LG03, LG04 | Giá trị 51 ký tự bị trả về lỗi validation tương ứng. |
| Login hỗ trợ username hoặc email; tài khoản active đúng mật khẩu tới dashboard (`AuthController::store`) | LG05, LG06 | Dashboard URL sau submit. |
| Sai thông tin không đăng nhập; password không được đưa vào URL/lỗi (`AuthController`, login view) | LG07 | Vẫn ở login, có lỗi, password không bị echo. |
| Chỉ nhóm auth truy cập `/certificates`; controller giới hạn role student (`routes/web.php`, `CertificateRequestController::index`) | CE01, GN01 | Student thấy form/history; guest bị redirect. |
| `certificate_type`, `purpose`, `quantity`, `contact_email`, `delivery_method`, `confirm_information` bắt buộc (`CertificateRequestController::store`) | CE02 | Lỗi hiện ở từng trường bắt buộc. |
| Số lượng nguyên trong khoảng 1–5 (`CertificateRequestController::store`) | CE03 | 0 và 6 bị từ chối. |
| Email phải đúng định dạng và không quá 254 ký tự (`CertificateRequestController::store`) | CE04 | Email sai định dạng bị từ chối. |
| `other_purpose` bắt buộc khi chọn `other`; độ dài 10–500 sau trim (`CertificateRequestController::store`, view) | CE05 | Tùy chọn mở trường; 9 ký tự bị từ chối. |
| Yêu cầu hợp lệ sinh mã `CERT-...`, trạng thái pending và thông báo `CERT_REQUEST_CREATED` (`CertificateRequestService::create`, controller) | CE06 | Mã success và row history pending có mã request. |
| Một student không thể có hai yêu cầu cùng loại ở trạng thái pending (`CertificateRequestService::create`) | CE07 | Lỗi domain code `CERT_REQUEST_DUPLICATE`. |
| Có thể hủy khi đang pending; đổi trạng thái thành cancelled và giữ trong lịch sử (`CertificateRequestService::cancel`, view) | GN02 | Row còn trong history, status cancelled, nút hủy biến mất. |
| History truy vấn theo student đang đăng nhập (`CertificateRequestController::index`) | GN03 | Fixture sinh viên thứ hai không thấy row sinh viên thứ nhất. |

## Dữ liệu kiểm thử

`SeleniumTestSeeder` tạo hai tài khoản synthetic (`qa-student-001`, `qa-student-002`) và hai yêu cầu mẫu (pending/completed) chỉ khi database là `software_testing_lab_selenium` hoặc `software_testing_lab_selenium_test`. Không dùng các hàng trong `DatabaseSeeder`, `ImportedStudentSeeder`, hay tài khoản từ ảnh đính kèm.
