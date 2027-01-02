# Traceability matrix — Bài 2

**Nguồn:** SRS chính thức `ktpm/SRS_BAI_2_DangNhap_GiayXacNhan.docx` được đọc từ archive do người dùng cung cấp. File SRS không được thêm vào repository. Case definitions: [test case catalog](CERTIFICATE_REQUEST_TEST_CASES.md).

| SRS | Expected Result / requirement | Automation coverage | Implementation trace / findings |
|---|---|---|---|
| LG01 | Username/email bắt buộc, tối đa 50 ký tự | `test_LG01_username_or_email_is_required_and_limited` (required, 51 chars) | `AuthController::store`, `/login` form |
| LG02 | Password bắt buộc, tối đa 50 ký tự | `test_LG02_password_is_required_and_limited` (required, 51 chars) | `AuthController::store`, login Blade |
| LG03 | Input sai không xác thực và hiện lỗi tương ứng | `test_LG03_invalid_input_shows_the_matching_login_error` | Login validation errors rendered with `role=alert` |
| LG04 | Username/email + nút/Enter hợp lệ tạo session và tới `/dashboard` | `test_LG04_valid_student_credentials_create_session_and_open_dashboard` (4 combinations) | `AuthController::store`, login form |
| LG05 | Identity lạ và password sai dùng cùng exact message | `test_LG05_unknown_identity_and_wrong_password_use_the_same_message` | **Conditional SRS mismatch:** `AuthController::store` returns `Tài khoản không tồn tại.` when defect `auth_user_enumeration` is active |
| LG06 | Remember cookie restores session after browser restart | `test_LG06_remember_cookie_restores_session_after_browser_restart` | `Auth::login(..., remember)`; browser-profile restart E2E required |
| LG07 | Password masked; absent from URL/error | `test_LG07_password_is_masked_and_never_echoed` | `resources/views/auth/login.blade.php`, POST validation |
| CE01 | Student-only view/submit; identity comes from session, not client `student_id` | `test_CE01_only_authenticated_students_can_view_and_submit`; spoofed ID in CE03 | `CertificateRequestController::index/store`; role gate is 403 |
| CE02 | Allowed values and initial selections; every field validated with field-specific SRS error; preserve valid values; reset returns initial form without changing history | `test_CE02_initial_form_state_and_allowed_values_match_srs`; `test_CE02_each_invalid_field_returns_its_srs_error_code` (16 inputs); retention/reset tests | Controller validation codes/messages, Blade errors, `public/js/certificate-requests.js`. **Conditional mismatch:** defect switches can relax quantity max or other-purpose minimum |
| CE03 | Invalid input creates no row; valid input creates pending, redirects and shows `CERT_REQUEST_CREATED` | Invalid-input row-count assertions in CE02; `test_CE03_valid_request_uses_session_student_and_shows_created_status`; max quantity 5 / other-purpose length 500 in `test_CE03_accepts_maximum_quantity_and_other_purpose_length` | `CertificateRequestController::store`, `CertificateRequestService::create` |
| CE04 | At most one pending per student/type; duplicate returns `CERT_REQUEST_DUPLICATE`, including concurrent submit | `test_CE04_duplicate_pending_type_is_rejected` checks sequential duplicate only | Service locks student row in transaction. Concurrent scenario **not proven by Selenium**; no test currently races parallel POSTs |
| CE05 | Own history only; `created_at DESC`, then `id DESC`; all eight specified columns | `test_CE05_history_shows_required_fields_and_sorts_newest_first`; seeded equal timestamp checks id tie-break | `CertificateRequestController::index`, history Blade |
| CE06 | Owner may cancel pending, retain cancelled row, show `CERT_REQUEST_CANCELLED`, register same type again | `test_CE06_cancelled_request_remains_in_history_and_can_be_registered_again` | `CertificateRequestController::destroy`, `CertificateRequestService::cancel` |
| CE07 | Nonpending cancellation returns `CERT_CANCEL_NOT_ALLOWED`; cross-owner returns 404; “Không” leaves data unchanged | Three `test_CE07_*` tests | Controller ownership/status checks and cancel dialog script |
| GN01 | Invalid form returns page with clear message | `test_GN01_invalid_form_returns_page_with_clear_field_message` | Certificate controller validation redirect |
| GN02 | User can read UI validation message | `test_GN02_user_can_read_validation_notification` | Blade error element with `role=alert` |
| GN03 | One student cannot see another’s history | `test_GN03_history_is_scoped_to_the_authenticated_student` | Student relation used by `CertificateRequestController::index` |

## Fixtures and boundaries

`SeleniumTestSeeder` creates synthetic accounts `qa-student-001`–`003` and `qa-staff-001`, plus history rows only for student 001. It is restricted to `software_testing_lab_selenium` / `software_testing_lab_selenium_test` and refuses production. The two newer fixture requests share a timestamp to exercise `id DESC`; the pending row is older. Rerunning the seeder resets requests for the three synthetic students only.

SRS does not specify email delivery or request approval; these are excluded. Selenium does not provide evidence for the concurrent CE04 requirement. E2E status and SRS mismatch findings are detailed in the [execution report](TEST_EXECUTION_REPORT.md) and [bug log](BUG_LOG.md).
