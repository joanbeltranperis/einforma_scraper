class SessionExpiredError(Exception):
    """Raised when the API returns a 403, requiring a cookie refresh."""

    pass


class CompanyNotFoundError(Exception):
    """Raised when the CIF cannot be resolved to a company ID."""

    pass
