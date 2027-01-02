"""Kiểm thử validation form Giấy xác nhận (CE02, mục 2.1, GN01, GN02).

Mọi test ở đây đều có ít nhất một trường sai, nên theo SRS không được tạo bản ghi.
"""
import csv
from collections import Counter
from pathlib import Path

import pytest

from pages.login_page import LoginPage
from pages.certificate_page import CertificatePage
from config.settings import STUDENT_USERNAME, STUDENT_PASSWORD

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
RESULT_FILE = ROOT / "reports" / "ketqua_TV4.csv"


@pytest.fixture(scope="module", autouse=True)
def result_file():
    RESULT_FILE.parent.mkdir(exist_ok=True)
    with open(RESULT_FILE, "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerow(["TC ID", "Kết quả thực tế", "Trạng thái"])


def record(tc_id, messages, problems):
    actual = "Thông báo: " + (" | ".join(messages) or "(không có)")
    if problems:
        actual += ". Sai khác: " + "; ".join(problems)
    with open(RESULT_FILE, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(["CE_" + tc_id, actual, "Fail" if problems else "Pass"])

VALID = {
    "type": "enrollment",
    "purpose": "personal_file",
    "other_purpose": "",
    "quantity": "1",
    "email": "sinhvien@example.com",
    "delivery": "office",
    "confirmation": True,
}

# (mã TC, tên, dữ liệu thay đổi so với VALID, mã phản hồi mong đợi)
INVALID_CASES = [
    ("TC401", "Chưa chọn loại giấy", {"type": ""}, "CERT_TYPE_REQUIRED"),
    ("TC402", "Loại giấy ngoài danh sách", {"type": "abc"}, "CERT_TYPE_INVALID"),
    ("TC403", "Chưa chọn mục đích", {"purpose": ""}, "CERT_PURPOSE_REQUIRED"),
    ("TC404", "Mục đích ngoài danh sách", {"purpose": "abc"}, "CERT_PURPOSE_INVALID"),
    ("TC405", "Nội dung khác bỏ trống", {"purpose": "other"}, "CERT_OTHER_PURPOSE_REQUIRED"),
    ("TC406", "Nội dung khác 9 ký tự", {"purpose": "other", "other_purpose": "a" * 9}, "CERT_OTHER_PURPOSE_LENGTH"),
    ("TC407", "Nội dung khác 501 ký tự", {"purpose": "other", "other_purpose": "a" * 501}, "CERT_OTHER_PURPOSE_LENGTH"),
    ("TC408", "9 ký tự kèm khoảng trắng hai đầu", {"purpose": "other", "other_purpose": "   " + "a" * 9 + "   "}, "CERT_OTHER_PURPOSE_LENGTH"),
    ("TC409", "Số lượng bỏ trống", {"quantity": ""}, "CERT_QUANTITY_REQUIRED"),
    ("TC410", "Số lượng 0", {"quantity": "0"}, "CERT_QUANTITY_INVALID"),
    ("TC411", "Số lượng 6", {"quantity": "6"}, "CERT_QUANTITY_INVALID"),
    ("TC412", "Số lượng thập phân", {"quantity": "2.5"}, "CERT_QUANTITY_INVALID"),
    ("TC413", "Email bỏ trống", {"email": ""}, "CERT_EMAIL_REQUIRED"),
    ("TC414", "Email sai định dạng", {"email": "sinhvien"}, "CERT_EMAIL_INVALID"),
    ("TC415", "Chưa chọn hình thức nhận", {"delivery": ""}, "CERT_DELIVERY_REQUIRED"),
    ("TC416", "Hình thức nhận ngoài danh sách", {"delivery": "abc"}, "CERT_DELIVERY_INVALID"),
    ("TC417", "Chưa đánh dấu xác nhận", {"confirmation": False}, "CERT_CONFIRM_REQUIRED"),
]

# Giá trị biên HỢP LỆ: cố ý bỏ xác nhận để không tạo bản ghi,
# rồi kiểm tra trường đang xét không bị báo lỗi.
BOUNDARY_CASES = [
    ("TC418", "Số lượng 1", {"quantity": "1"}, "CERT_QUANTITY_"),
    ("TC419", "Số lượng 5", {"quantity": "5"}, "CERT_QUANTITY_"),
    ("TC420", "Nội dung khác 10 ký tự", {"purpose": "other", "other_purpose": "a" * 10}, "CERT_OTHER_PURPOSE_"),
    ("TC421", "Nội dung khác 500 ký tự", {"purpose": "other", "other_purpose": "a" * 500}, "CERT_OTHER_PURPOSE_"),
]


@pytest.fixture
def form(driver):
    if not STUDENT_USERNAME or not STUDENT_PASSWORD:
        pytest.skip("Chưa cấu hình tài khoản sinh viên")
    # Chrome được dùng chung giữa các test: xóa phiên cũ trước khi đăng nhập lại
    driver.delete_all_cookies()
    login = LoginPage(driver)
    login.open_login()
    login.login(STUDENT_USERNAME, STUDENT_PASSWORD)
    assert login.is_dashboard()
    page = CertificatePage(driver)
    page.open_certificate()
    page.find_visible("submit")
    return page


def visible_lines(page):
    # Bỏ khoảng trắng hai đầu để không nhầm nhãn cũ thành thông báo mới
    return Counter(line.strip() for line in page.page_text().splitlines() if line.strip())


def submit(page, data):
    for key in ("type", "purpose", "other_purpose", "quantity", "email"):
        page.set_value(key, data[key])
    page.choose_delivery(data["delivery"])
    page.set_confirmation(data["confirmation"])
    before = visible_lines(page)
    page.submit_without_browser_check()
    after = visible_lines(page)
    # Các dòng chữ mới xuất hiện sau khi gửi form
    # Chữ người dùng nhập trong ô "Nội dung khác" không phải thông báo
    typed = data["other_purpose"].strip()
    return [line for line in (after - before) if line != typed]


def save_evidence(page, tc_id):
    EVIDENCE.mkdir(exist_ok=True)
    page.driver.save_screenshot(str(EVIDENCE / f"CE_{tc_id}.png"))


@pytest.mark.parametrize(
    "tc_id, changes, code",
    [(c[0], c[2], c[3]) for c in INVALID_CASES],
    ids=[c[0] for c in INVALID_CASES],
)
def test_ce_invalid_input(form, tc_id, changes, code):
    data = {**VALID, **changes}
    messages = submit(form, data)
    save_evidence(form, tc_id)

    problems = []
    if code not in form.page_text():
        problems.append(f"không hiển thị mã {code}")
    if not messages:
        problems.append("không có thông báo lỗi")

    # CE02: các giá trị hợp lệ đã nhập phải được giữ lại
    for key in ("type", "purpose", "quantity", "email"):
        if key not in changes and form.get_value(key) != data[key]:
            problems.append(f"không giữ lại trường {key}")
    if "delivery" not in changes and form.get_delivery() != data["delivery"]:
        problems.append("không giữ lại hình thức nhận")

    record(tc_id, messages, problems)
    assert not problems, f"{problems} | Thông báo: {messages}"


@pytest.mark.parametrize(
    "tc_id, changes",
    [(c[0], c[2]) for c in BOUNDARY_CASES],
    ids=[c[0] for c in BOUNDARY_CASES],
)
def test_ce_valid_boundary(form, tc_id, changes):
    messages = submit(form, {**VALID, **changes, "confirmation": False})
    save_evidence(form, tc_id)

    # Chỉ được có đúng 1 lỗi: chưa đánh dấu xác nhận
    problems = []
    if len(messages) != 1 or "xác nhận" not in messages[0].lower():
        problems.append("thông báo khác với mong đợi (chỉ lỗi chưa xác nhận)")

    record(tc_id, messages, problems)
    assert not problems, f"{problems} | Thông báo: {messages}"
