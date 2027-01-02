# Bug log — Bài 2

Nguồn Expected Result là SRS chính thức `ktpm/SRS_BAI_2_DangNhap_GiayXacNhan.docx`. Chưa có lần chạy E2E trên ứng dụng trong môi trường này; các dòng dưới là sai khác có điều kiện phát hiện khi đối chiếu mã nguồn, không phải bug được tái hiện bằng browser.

| ID | Case | Expected theo SRS | Actual theo mã nguồn | Phân loại / trạng thái | Evidence |
|---|---|---|---|---|---|
| SRS-01 | LG05 | Username/email không tồn tại và password sai cùng báo “Thông tin đăng nhập không hợp lệ.” | Khi defect switch `auth_user_enumeration` active, identity không tồn tại báo “Tài khoản không tồn tại.”; sai password vẫn dùng thông báo SRS. | Functional / conditional mismatch; chưa E2E tái hiện | `app/Http/Controllers/AuthController.php`, LG05 test |
| SRS-02 | CE02 | Quantity từ 1–5; mục đích khác sau trim 10–500 Unicode chars | Defect switches `certificate_quantity_six` và `certificate_other_purpose_nine_characters` có thể cho phép quantity 6 hoặc chuỗi 9 chars. | Functional / conditional mismatch; chưa E2E tái hiện | `app/Http/Controllers/CertificateRequestController.php`, CE02 parameterized tests |
| GAP-01 | CE04 | Duplicate pending bị ngăn kể cả các POST đồng thời | Service có transaction/row lock, nhưng Selenium case hiện xác minh duplicate tuần tự, không race request song song. Chưa kết luận implementation fail. | Verification gap | `app/Services/CertificateRequestService.php`, CE04 test |

Không có bug được xác nhận từ E2E run. Phân biệt rõ sai khác trong code/defect pack với lỗi môi trường/automation; không biến setup failure hoặc test chưa chạy thành lỗi nghiệp vụ. Khi ghi nhận phát hiện mới, bổ sung môi trường không chứa credentials, bước tái hiện, Expected/Actual, classification, severity, status và evidence đã rà soát PII.
