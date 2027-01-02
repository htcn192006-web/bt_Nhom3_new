
import pytest
from selenium import webdriver

from pages.login_page import LoginPage


@pytest.fixture(scope="session")
def driver():
    options = webdriver.ChromeOptions()

    # Hiển thị Chrome, không chạy Headless
    driver = webdriver.Chrome(options=options)
    driver.maximize_window()

    print("\n[KHỞI ĐỘNG] Chrome đã được mở.")

    yield driver

    print("\n[HOÀN TẤT] Đã thực hiện xong toàn bộ kiểm thử.")

    driver.quit()

    print("[ĐÓNG TRÌNH DUYỆT] Chrome đã đóng.")


@pytest.fixture
def login_page(driver):
    """
    Chuẩn bị trạng thái đăng nhập độc lập cho mỗi test case.

    - Xóa cookie phiên trước đó.
    - Khởi tạo LoginPage.
    - Mở lại trang đăng nhập.
    """

    driver.delete_all_cookies()

    page = LoginPage(driver)

    page.open_login()

    print("\n[CHUẨN BỊ] Đã mở trang đăng nhập cho test case.")

    return page


@pytest.fixture(autouse=True)
def show_test_progress(request):
    test_name = request.node.name
    test_description = request.node.obj.__doc__ or ""

    print("\n")
    print("=" * 70)
    print(f"BAT DAU KIEM THU: {test_name}")
    print(f"NOI DUNG: {test_description.strip()}")
    print("=" * 70)

    yield

    print(f"\nKET THUC KIEM THU: {test_name}")
    print("=" * 70)
