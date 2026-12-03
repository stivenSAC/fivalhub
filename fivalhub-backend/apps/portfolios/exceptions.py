class PortfolioDomainError(Exception):
    code = "PORTFOLIO_ERROR"

    def __init__(self, message: str, *, code: str | None = None):
        super().__init__(message)
        if code:
            self.code = code
        self.message = message


class InsufficientPositionError(PortfolioDomainError):
    code = "INSUFFICIENT_POSITION"


class MissingFXRateError(PortfolioDomainError):
    code = "MISSING_FX_RATE"
