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
   
    "type": "[data-testid='certificate-type']",
    "purpose": "[data-testid='purpose']",
    "other_purpose": "[data-testid='other-purpose']",
    "quantity": "[data-testid='quantity']",
    "email": "[data-testid='contact-email']",
    "delivery": "input[name='delivery_method']",
    "confirmation": "[data-testid='confirm-information']",
    "submit": "[data-testid='submit-request']",
    "reset": "[data-testid='reset-form']",
    "history": ".panel-head h2",
    "cancel": "[data-testid='confirm-cancel-button']",
}
