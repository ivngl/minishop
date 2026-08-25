class AppException(Exception):
    pass


class NotFoundError(AppException):
    pass


class ConflictError(AppException):
    pass


class UnauthorizedError(AppException):
    pass


class ForbiddenError(AppException):
    pass
