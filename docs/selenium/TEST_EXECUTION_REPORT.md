# Test execution report — Bài 2

## Phạm vi

- Login: LG01–LG07.
- Giấy xác nhận: CE01–CE07 và GN01–GN03.
- CE03 chạy ba đầu vào (`0`, `1.5`, `6`) và CE05 hai độ dài (`9`, `501`), vì vậy 17 mã case tạo 20 scenario executions.

## Kết quả kiểm tra trong workspace

| Trạng thái | Số lượng | Ghi chú |
|---|---:|---|
| PASSED | 0 | Chưa thực thi scenario nào. |
| FAILED | 0 | Không ghi nhận lỗi nghiệp vụ vì chưa chạy test trên ứng dụng. |
| SKIPPED | 0 | Chưa chạy pytest scenario; không đánh dấu test chưa chạy thành skipped/pass. |
| ERROR / môi trường | 0 | Chưa phát sinh test error; app prerequisite được xác định trước khi chạy suite. |
| NOT RUN | 20 | 20 scenario execution chưa chạy do ứng dụng chưa sẵn sàng. |

**Kiểm tra đã thực hiện:** `python -m pytest --collect-only -q` thu thập đủ 18 test; Chrome/WebDriver khởi chạy và mở `about:blank` thành công. Đây chỉ là kiểm tra collection/driver, không phải execution của test case.

**Lý do chưa chạy E2E:** Chrome có sẵn nhưng Laravel không khởi động được vì `vendor/` và root `.env` không có, và endpoint `http://127.0.0.1:8000/login` không khả dụng. Không có fixture account/database để kiểm thử luồng nghiệp vụ. Không tạo `.env`, không migrate/seeding DB và không ghi nhận test fail do environment thành bug sản phẩm.

Khi đủ prerequisite, cập nhật ngày, lệnh, phiên bản trình duyệt, base URL (không chứa thông tin xác thực) và số lượng mỗi trạng thái. Không ghi password, session/token, dữ liệu người học thật hoặc output HTML/screenshot có dữ liệu cá nhân vào báo cáo.

## Hạn chế

Không tìm thấy SRS Bài 2 riêng trong snapshot repository. Kỳ vọng đã được rà soát với routes/views/controllers/service/schema hiện có; cần đối chiếu lại khi có tài liệu SRS chuẩn. Báo cáo không xem test bị lỗi môi trường/automation là bug nghiệp vụ và không đánh dấu case bỏ qua là pass.
