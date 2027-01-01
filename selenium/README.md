# UniPortal Selenium QA (Bài 2)

## Phạm vi và nguồn kỳ vọng

Bộ Selenium/POM bao phủ giao diện hộp đen `/login` và `/certificates` theo SRS Bài 2 chính thức do người dùng cung cấp (`ktpm/SRS_BAI_2_DangNhap_GiayXacNhan.docx` trong archive). Mã case: `LG01`–`LG07`, `CE01`–`CE07`, `GN01`–`GN03`. Expected Result giữ nguyên yêu cầu SRS, không điều chỉnh để khớp defect pack. Traceability và các sai khác tĩnh có điều kiện ở `docs/selenium/TRACEABILITY_MATRIX.md` và `docs/selenium/BUG_LOG.md`.

## Yêu cầu môi trường

- PHP/Composer và ứng dụng Laravel đã migrate.
- Database MySQL riêng, tên chính xác `software_testing_lab_selenium` hoặc `software_testing_lab_selenium_test`.
- Python 3.10+, Google Chrome; Selenium Manager cần tìm/tải được ChromeDriver phù hợp.
- Tài khoản kiểm thử chỉ dùng cho database Selenium cục bộ; không dùng lại tài khoản/mật khẩu sinh viên thật.

## Cài đặt an toàn

1. Nếu chưa có `.env`, tạo từ `.env.example`; cài dependencies PHP và tạo application key nếu chưa có:

   ```powershell
   Copy-Item .env.example .env
   composer install
   php artisan key:generate
   ```

   Nếu `.env` đã tồn tại, không ghi đè bằng lệnh `Copy-Item`.
2. Cấu hình `.env` ở root Laravel với `DB_DATABASE` là tên database riêng ở trên, `LAB_DEFECT_PACK=reference`, và mật khẩu cục bộ `SELENIUM_TEST_PASSWORD`, `SELENIUM_SECOND_TEST_PASSWORD`, `SELENIUM_THIRD_TEST_PASSWORD`, `SELENIUM_STAFF_PASSWORD`. `reference` chạy baseline theo SRS; `.env.example` mặc định chọn `classroom`, có thể bật các defect có chủ ý khiến test LG05/CE02 fail theo expected của SRS. Không dùng database chung, production hoặc có dữ liệu cá nhân. Không đưa `.env` vào Git.
3. Xác nhận cấu hình database trỏ đúng database Selenium riêng, chạy migration rồi chỉ seed tài khoản QA giả:

   ```powershell
   php artisan config:clear
   php artisan migrate
   php artisan db:seed --class="Database\Seeders\SeleniumTestSeeder"
   ```

   Seeder từ chối môi trường production và mọi database ngoài hai tên đã nêu. Seeder tạo `qa-student-001`–`003`, một user `qa-staff-001` không phải sinh viên, email `.test`, tên giả và history mẫu. Chạy lại sẽ reset certificate requests của ba tài khoản synthetic; không gọi `DatabaseSeeder`, không chạm tới tài khoản nhập sẵn.
4. Copy `selenium\.env.example` thành `selenium\.env`, cấu hình `BASE_URL`, `HEADLESS`, username/password/email cho ba tài khoản student và password cho non-student synthetic account. Các password trong hai file `.env` cục bộ phải khớp. Không commit `.env`.
5. Mở cửa sổ PowerShell khác và chạy ứng dụng:

   ```powershell
   php artisan serve --host=127.0.0.1 --port=8000
   ```

6. Cài đặt và chạy test:

   ```powershell
   Set-Location selenium
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   python -m pytest
   ```

   Chạy riêng một case bằng ID, ví dụ `python -m pytest -m "case_id('CE06')"`. Đặt `HEADLESS=true` để chạy không giao diện. Mặc định không chụp screenshot, lưu page source hoặc tạo HTML report.

## Trạng thái, lỗi và dữ liệu

- `PASSED`: scenario chạy được và mọi assertion đạt.
- `FAILED`: app khả dụng nhưng hành vi thực tế trái Expected Result; xác nhận tái hiện trước khi ghi bug nghiệp vụ.
- `SKIPPED`: chưa cấu hình tài khoản synthetic mà case yêu cầu.
- `ERROR` / lỗi setup: browser, WebDriver, ứng dụng hoặc automation ngăn assertion hợp lệ. Không đổi nhãn thành lỗi nghiệp vụ hay pass.

Không dùng tài khoản sinh viên được import hoặc dữ liệu cá nhân cho các test này. Seeder chỉ tạo tài khoản synthetic `qa-student-*` và `qa-staff-001`. Reset bằng cách chạy lại seeder có guard trên database Selenium riêng; không chạy `migrate:fresh` trên database ứng dụng dùng chung/đang có dữ liệu. Artifacts nằm trong `selenium/reports/` và `selenium/evidence/`; file capture sinh ra được Git ignore. Trước khi giữ evidence, kiểm tra không có dữ liệu cá nhân, credentials, cookie phiên hoặc token.

## Tài liệu QA

- [Test cases](../docs/selenium/CERTIFICATE_REQUEST_TEST_CASES.md)
- [Traceability matrix](../docs/selenium/TRACEABILITY_MATRIX.md)
- [Test execution report](../docs/selenium/TEST_EXECUTION_REPORT.md)
- [Bug log](../docs/selenium/BUG_LOG.md)
- [QA report](../docs/selenium/QA_REPORT.md)
- Evidence placeholders: `selenium/evidence/README.md`