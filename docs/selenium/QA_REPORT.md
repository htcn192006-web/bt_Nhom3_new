# Báo cáo kiểm thử Bài 2 — UniPortal

## Cơ sở và phạm vi

Expected Result được đối chiếu với SRS chính thức do người dùng cung cấp (`ktpm/SRS_BAI_2_DangNhap_GiayXacNhan.docx` trong archive). Bộ kiểm thử bao phủ giao diện hộp đen `/login` và `/certificates`: LG01–LG07, CE01–CE07, GN01–GN03. Mã case được liên kết tới test automation và implementation trong [traceability matrix](TRACEABILITY_MATRIX.md).

## Kết quả

Không có E2E scenario nào được thực thi trong workspace do thiếu Laravel `vendor/`, root `.env`, `selenium/.env`, app server và database Selenium được cấu hình. Dù đã kiểm tra source archive, nó không cung cấp config runtime hoặc dependencies; xác nhận rằng tài khoản/DB tồn tại không đủ để session này truy cập an toàn khi không có endpoint và cấu hình kết nối để xác minh. Không kết nối, seed, reset hoặc migrate DB. Vì vậy không có kết luận PASS hoặc bug được tái hiện; xem [execution report](TEST_EXECUTION_REPORT.md) để biết blocker cụ thể.

Đối chiếu tĩnh tìm thấy mismatch có điều kiện giữa SRS và các defect switch hiện có: thông báo identity không tồn tại (LG05), ngưỡng số lượng và độ dài nội dung “khác” (CE02). Các test giữ nguyên Expected Result của SRS; không nới lỏng để khớp defect pack. CE04 test kiểm tra duplicate tuần tự, còn race condition theo SRS chưa được chứng minh bằng Selenium. Chi tiết ở [bug log](BUG_LOG.md).

## Dữ liệu và an toàn

Seeder chỉ tạo tài khoản/hồ sơ synthetic trên database `software_testing_lab_selenium` hoặc `software_testing_lab_selenium_test`, và từ chối production/DB khác. Không dùng danh sách sinh viên đã import. Không commit `.env`, password, dữ liệu cá nhân hoặc evidence chưa được rà soát. Placeholder evidence: `selenium/evidence/README.md`.

## Tài liệu QA

- [Test cases](CERTIFICATE_REQUEST_TEST_CASES.md)
- [Traceability matrix](TRACEABILITY_MATRIX.md)
- [Test execution report](TEST_EXECUTION_REPORT.md)
- [Bug log](BUG_LOG.md)
