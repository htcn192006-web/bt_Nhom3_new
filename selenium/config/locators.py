"""
Thay các giá trị None bằng selector HTML thực tế
lấy từ Chrome DevTools của ứng dụng UniPortal.

Không sử dụng selector minh họa khi chưa xác minh.
"""

LOGIN = {
    "username": "[data-testid='login-username']",
    "password": "[data-testid='login-password']",
    "remember": "input[name='remember']",
    "submit": "[data-testid='login-submit']",
    "errors": "[data-testid='login-error']",
}

CERTIFICATE = {
    # Form đăng ký
    "form": "[data-testid='certificate-request-form']",
    "student_code": "[data-testid='student-code']",
    "student_name": "[data-testid='student-name']",
    "type": "[data-testid='certificate-type']",
    "purpose": "[data-testid='purpose']",
    "other_purpose": "[data-testid='other-purpose']",
    "quantity": "[data-testid='quantity']",
    "email": "[data-testid='contact-email']",
    "delivery": "input[name='delivery_method']",
    "delivery_office": "[data-testid='delivery-office']",
    "delivery_email": "[data-testid='delivery-email']",
    "confirmation": "[data-testid='confirm-information']",
    "submit": "[data-testid='submit-request']",
    "reset": "[data-testid='reset-form']",

    # Bảng lịch sử yêu cầu
    "history": ".panel-head h2",
    "history_table": "[data-testid='request-history-table']",
    "history_rows": "[data-testid='request-row']",
    "row_code": "[data-testid='request-code']",
    "row_type": "[data-testid='request-certificate-type']",
    "row_purpose": "[data-testid='request-purpose']",
    "row_quantity": "[data-testid='request-quantity']",
    "row_email": "[data-testid='request-contact-email']",
    "row_delivery": "[data-testid='request-delivery-method']",
    "row_created_at": "[data-testid='request-created-at']",
    "row_status": "[data-testid='request-status']",

    # Hộp thoại hủy yêu cầu (<dialog>)
    "cancel_modal": "[data-testid='cancel-confirmation-modal']",
    "cancel": "[data-testid='confirm-cancel-button']",
    "dismiss_cancel": "[data-testid='dismiss-cancel-button']",
    "cancel_form": "#cancel-certificate-form",

    # Đăng xuất (để đổi tài khoản test GN03)
    "logout_btn": "form[action$='/logout'] button.logout",
}