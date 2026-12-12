class AppException(Exception):
    """Ngoại lệ gốc cho toàn bộ ứng dụng."""

    def __init__(self, message: str, status_code: int = 400, error_code: str = "BAD_REQUEST"):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(message)


class UnauthorizedException(AppException):
    def __init__(self, message: str = "Xác thực không hợp lệ hoặc phiên đã hết hạn."):
        super().__init__(message=message, status_code=401, error_code="UNAUTHORIZED")


class ForbiddenException(AppException):
    def __init__(self, message: str = "Bạn không có quyền thực hiện thao tác này."):
        super().__init__(message=message, status_code=403, error_code="FORBIDDEN")


class NotFoundException(AppException):
    def __init__(self, message: str = "Không tìm thấy dữ liệu yêu cầu."):
        super().__init__(message=message, status_code=404, error_code="NOT_FOUND")


class ConfigurationException(AppException):
    def __init__(self, message: str = "Lỗi cấu hình hệ thống."):
        super().__init__(message=message, status_code=500, error_code="CONFIG_ERROR")

class ValidationException(AppException):
    def __init__(self, message: str = "Dữ liệu đầu vào không hợp lệ."):
        super().__init__(message=message, status_code=400, error_code="VALIDATION_ERROR")