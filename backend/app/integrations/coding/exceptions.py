"""Internal exceptions for the coding integration layer.

These exceptions are raised by adapters and clients, then translated into
HTTP responses at the API boundary. They must never reach the user as
raw Python tracebacks.
"""


class CodingPlatformError(Exception):
    """Base class for all coding-platform errors."""


class PlatformUserNotFound(CodingPlatformError):
    """The requested user does not exist on the platform.

    Maps to HTTP 404.
    """

    def __init__(self, platform: str, username: str) -> None:
        self.platform = platform
        self.username = username
        super().__init__(f"User '{username}' not found on {platform}.")


class PlatformUnavailable(CodingPlatformError):
    """The upstream platform is unreachable or returned an unusable response.

    Maps to HTTP 502.
    """

    def __init__(self, platform: str, detail: str = "") -> None:
        self.platform = platform
        self.detail = detail
        msg = f"{platform} is currently unavailable."
        if detail:
            msg += f" Detail: {detail}"
        super().__init__(msg)


class PlatformTimeout(CodingPlatformError):
    """The upstream platform did not respond in time.

    Maps to HTTP 504.
    """

    def __init__(self, platform: str) -> None:
        self.platform = platform
        super().__init__(f"Request to {platform} timed out.")


class PlatformInvalidResponse(CodingPlatformError):
    """The upstream platform returned a response we cannot parse or trust.

    Maps to HTTP 502.
    """

    def __init__(self, platform: str, detail: str = "") -> None:
        self.platform = platform
        self.detail = detail
        msg = f"Received an invalid response from {platform}."
        if detail:
            msg += f" Detail: {detail}"
        super().__init__(msg)


class PlatformBadRequest(CodingPlatformError):
    """The request was rejected by the upstream platform (e.g. bad handle).

    Maps to HTTP 400.
    """

    def __init__(self, platform: str, detail: str = "") -> None:
        self.platform = platform
        self.detail = detail
        msg = f"Bad request to {platform}."
        if detail:
            msg += f" Detail: {detail}"
        super().__init__(msg)
