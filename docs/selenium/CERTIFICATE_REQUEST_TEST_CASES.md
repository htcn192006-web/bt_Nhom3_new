# Bộ test case Selenium — Đăng nhập và giấy xác nhận

## Cơ sở kỳ vọng

Expected Result bám theo SRS chính thức do người dùng cung cấp: `ktpm/SRS_BAI_2_DangNhap_GiayXacNhan.docx` trong archive `ktpm.rar`. SRS quy định hành vi hộp đen ở `/login` và `/certificates`; các dòng dưới đây không điều chỉnh kết quả để khớp lỗi có chủ ý trong defect pack. Mã kiểm thử nằm trong `selenium/tests/test_login.py` và `selenium/tests/test_certificates.py`; trace SRS-to-code ở [traceability matrix](TRACEABILITY_MATRIX.md).

Mọi tài khoản và email kiểm thử là synthetic (`.test`) do `SeleniumTestSeeder` tạo chỉ trên database Selenium riêng. Không dùng tài khoản sinh viên đã import.

## Đăng nhập

| ID | Dữ liệu / thao tác | Expected Result theo SRS |
|---|---|---|
| LG01 | Username/email rỗng; username/email dài 51 ký tự | Form không xác thực; lần lượt báo “Vui lòng nhập thông tin username” hoặc “Username có nhiều nhất 50 ký tự”. |
| LG02 | Password rỗng; password dài 51 ký tự | Form không xác thực; lần lượt báo “Vui lòng nhập thông tin password” hoặc “Password có nhiều nhất 50 ký tự”. |
| LG03 | Thiếu username/password hoặc vượt giới hạn | Không tạo session; thông báo tương ứng hiển thị trên trang đăng nhập với `role=alert`. |
| LG04 | Sinh viên hợp lệ bằng username/email, gửi bằng nút/Enter | Tạo session và chuyển tới `/dashboard`. Bốn tổ hợp được tham số hóa. |
| LG05 | Identity không tồn tại và username đúng nhưng mật khẩu sai | Không tạo session; cả hai trường hợp cùng hiển thị “Thông tin đăng nhập không hợp lệ.” |
| LG06 | Chọn “Ghi nhớ phiên đăng nhập”, đóng rồi mở lại Chrome với cùng profile | Session còn dùng được và trang `/dashboard` không chuyển về login, trừ logout/hết hạn cookie. |
| LG07 | Nhập password rồi gửi thông tin không hợp lệ | Ô password có `type=password`; password không xuất hiện trong URL hoặc thông báo lỗi. |

## Giấy xác nhận

| ID | Dữ liệu / thao tác | Expected Result theo SRS |
|---|---|---|
| CE01 | Guest, user không phải student, student có thêm `student_id` giả trong POST | Chỉ student được truy cập và gửi. Server lấy student từ session; input `student_id` của client không thay đổi chủ sở hữu. |
| CE02 | Trạng thái/giá trị ban đầu; mọi field: loại giấy, mục đích, mục đích khác (thiếu, 9 và 501 Unicode), số lượng (thiếu, 0, 1.5, 6), email (thiếu/sai), hình thức nhận (thiếu/sai), checkbox xác nhận | Select/radio option khớp SRS, ban đầu chưa chọn; lỗi cạnh đúng field có mã SRS `CERT_*`; không tạo bản ghi. Khi một field sai, các giá trị hợp lệ khác được giữ lại. Chọn lại mục đích khác làm mất nội dung cũ; “Nhập lại” khôi phục giá trị ban đầu và không đổi history. |
| CE03 | Form hợp lệ với nội dung `other` có 10 ký tự Unicode sau trim và thêm `student_id` giả; thêm case biên quantity 5 và nội dung 500 Unicode chars | Tạo đúng một yêu cầu, `pending`, chuyển về danh sách và hiện `CERT_REQUEST_CREATED`; history hiển thị mã sinh viên từ session, dữ liệu request đã trim và đúng các field đã gửi. |
| CE04 | Gửi loại giấy đã có pending request | Bị từ chối với `CERT_REQUEST_DUPLICATE`, không tạo dòng thứ hai. Tính đồng thời của nhiều request được ghi là chưa được kiểm chứng bằng Selenium; xem [traceability](TRACEABILITY_MATRIX.md). |
| CE05 | Student có các history row với created_at mới/cũ và hai row cùng timestamp | Chỉ hiển thị đúng field của SRS; sắp xếp `created_at DESC`, tie-break `id DESC`. Fixture tạo timestamp bằng nhau để kiểm tra tie-break. |
| CE06 | Student thứ ba tạo, hủy pending, rồi gửi lại cùng loại | Hủy hiện `CERT_REQUEST_CANCELLED`, chuyển thành `cancelled` nhưng còn trong history; có thể đăng ký lại loại đó. |
| CE07 | Hủy request completed; student khác hủy request pending; nhấn “Không” trong dialog | Request không-pending trả `CERT_CANCEL_NOT_ALLOWED`; request của người khác trả HTTP 404; “Không” đóng dialog nhưng không đổi trạng thái. |

## Quy định chung

| ID | Kiểm tra | Expected Result theo SRS |
|---|---|---|
| GN01 | Gửi form không hợp lệ | Trả lại trang web có thông báo rõ ràng. |
| GN02 | Kiểm tra thông báo validation hiển thị | Thông báo hiện trên giao diện, dễ đọc và được nhận diện bằng `role=alert`. |
| GN03 | Sinh viên thứ hai xem history | Không nhìn thấy request của sinh viên thứ nhất. |

Tổng cộng **17 mã case**; các tổ hợp dữ liệu tham số hóa được thống kê riêng trong [execution report](TEST_EXECUTION_REPORT.md). SRS không yêu cầu email được gửi hoặc quy trình duyệt request; các chức năng đó không thuộc phạm vi.
