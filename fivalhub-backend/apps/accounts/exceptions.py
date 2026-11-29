class AuthFlowError(Exception):
    code = "AUTH_ERROR"
    status_code = 400

    def __init__(self, message=None):
        self.message = message or self.code
        super().__init__(self.message)


class InvalidCredentialsError(AuthFlowError):
    code = "INVALID_CREDENTIALS"
    status_code = 401


class EmailNotVerifiedError(AuthFlowError):
    code = "EMAIL_NOT_VERIFIED"
    status_code = 403


class AccountInactiveError(AuthFlowError):
    code = "ACCOUNT_INACTIVE"
    status_code = 403


class InvalidTokenError(AuthFlowError):
    code = "INVALID_TOKEN"
    status_code = 401


class EmailAlreadyExistsError(AuthFlowError):
    code = "EMAIL_ALREADY_EXISTS"
    status_code = 400
