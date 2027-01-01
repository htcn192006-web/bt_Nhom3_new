# Báo cáo kiểm thử Bài 2 — UniPortal

## Tóm tắt

Bộ Selenium/POM được thiết kế bao phủ luồng đăng nhập và đăng ký/quản lý giấy xác nhận với 17 mã case (LG01–LG07, CE01–CE07, GN01–GN03); CE03 có ba giá trị và CE05 hai độ dài, thành 20 scenario executions. Pytest collection xác nhận đủ 20 test; chưa chạy E2E vì Laravel thiếu `vendor/`, `.env` và server. Test data là synthetic và chỉ seed vào database Selenium chuyên biệt. Không đưa tài khoản, mật khẩu, evidence có dữ liệu thật hoặc file môi trường vào Git.

## Tài liệu đi kèm

- [Danh sách test case](CERTIFICATE_REQUEST_TEST_CASES.md)
- [Traceability matrix](TRACEABILITY_MATRIX.md)
- [Test execution report](TEST_EXECUTION_REPORT.md)
- [Bug log](BUG_LOG.md)
- Evidence placeholder: `selenium/evidence/README.md`

## Kết luận và giới hạn

Không có tài liệu SRS Bài 2 riêng trong snapshot repo nên hiện chỉ có thể trace tới contract thực thi trong mã nguồn. Trạng thái thực thi phải lấy từ [test execution report](TEST_EXECUTION_REPORT.md) sau khi chạy trên ứng dụng và Chrome/WebDriver; không suy luận PASS từ việc viết test hoặc lỗi khởi tạo môi trường.
