"""Selectors verified against the UniPortal login and certificate views."""

LOGIN = {
    "username": "[data-testid='login-username']",
    "password": "[data-testid='login-password']",
    "remember": "input[name='remember']",
    "submit": "[data-testid='login-submit']",
    "errors": "[data-testid='login-error']",
    "form": "[data-testid='login-form']",
}

CERTIFICATE = {
    "form": "[data-testid='certificate-request-form']",
    "student_code": "[data-testid='student-code']",
    "student_name": "[data-testid='student-name']",
    "type": "[data-testid='certificate-type']",
    "purpose": "[data-testid='purpose']",
    "other_purpose": "[data-testid='other-purpose']",
    "quantity": "[data-testid='quantity']",
    "email": "[data-testid='contact-email']",
    "delivery": "input[name='delivery_method']",
    "confirmation": "[data-testid='confirm-information']",
    "submit": "[data-testid='submit-request']",
    "reset": "[data-testid='reset-form']",
    "history": "[data-testid='request-history-table']",
    "row": "[data-testid='request-row']",
    "success": "[data-testid='success-message']",
    "error": "[data-testid='error-message']",
    "cancel_button": "[data-testid='cancel-request-button']",
    "cancel_dialog": "[data-testid='cancel-confirmation-modal']",
    "cancel_confirm": "[data-testid='confirm-cancel-button']",
    "cancel_dismiss": "[data-testid='dismiss-cancel-button']",
    "empty_history": "[data-testid='history-empty-message']",
}
