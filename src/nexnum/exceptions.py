"""Typed exception hierarchy for NexNum API, SSE, and webhook errors."""

from __future__ import annotations

from typing import Any


class NexNumError(Exception):
    """Base class for all errors raised by the `nexnum` SDK."""


class NexNumNetworkError(NexNumError):
    """Raised when an HTTP transport error or timeout occurs."""


class NexNumAPIError(NexNumError):
    """Raised when the Carrier Wire gateway returns a structured or wire error token."""

    def __init__(
        self,
        code: str,
        message: str | None = None,
        *,
        http_status: int | None = None,
        retryable: bool = False,
        raw: Any = None,
    ) -> None:
        self.code = code
        self.http_status = http_status
        self.retryable = retryable
        self.raw = raw
        display = message or code
        super().__init__(f"[{code}] {display}")


class AuthenticationError(NexNumAPIError):
    """Raised on `NO_KEY` or `BAD_KEY`."""


class MissingKeyError(AuthenticationError):
    """Raised when no API key was supplied (`NO_KEY`)."""


class InvalidKeyError(AuthenticationError):
    """Raised when the API key is invalid, revoked, or under-scoped (`BAD_KEY`)."""


class NoNumbersError(NexNumAPIError):
    """Raised when no SIM inventory matches the request or `maxPrice` cap (`NO_NUMBERS`)."""


class InsufficientBalanceError(NexNumAPIError):
    """Raised when wallet credit cannot cover the route (`NO_BALANCE`)."""


class BadServiceError(NexNumAPIError):
    """Raised on unrecognized service or country identifier (`BAD_SERVICE`)."""


class ActivationNotFoundError(NexNumAPIError):
    """Raised when the activation ID does not exist or belongs to another account."""


class EarlyCancelDeniedError(NexNumAPIError):
    """Raised when the upstream carrier requires a wait period before cancellation."""


class BadStatusError(NexNumAPIError):
    """Raised on invalid status transition (e.g. cancelling after SMS arrived)."""


class RateLimitError(NexNumAPIError):
    """Raised when account request or purchase concurrency limits are hit."""


class ServiceUnavailableError(NexNumAPIError):
    """Raised when upstream carrier or purchase admission is temporarily unavailable."""


class OtpTimeoutError(NexNumError):
    """Raised when `wait_for_otp()` reaches its timeout without receiving a code."""


class ActivationCancelledError(NexNumError):
    """Raised when an activation transitions to `STATUS_CANCEL` or `STATUS_TIMEOUT`."""

    def __init__(self, status: str, activation_id: str) -> None:
        self.status = status
        self.activation_id = activation_id
        super().__init__(f"Activation {activation_id} ended with {status}")


class WebhookSignatureError(NexNumError):
    """Raised when an outbound webhook fails HMAC-SHA256 or timestamp validation."""


_ERROR_MAP: dict[str, tuple[type[NexNumAPIError], bool]] = {
    "NO_KEY": (MissingKeyError, False),
    "BAD_KEY": (InvalidKeyError, False),
    "NO_NUMBERS": (NoNumbersError, False),
    "NO_BALANCE": (InsufficientBalanceError, False),
    "BAD_SERVICE": (BadServiceError, False),
    "NO_ACTIVATION": (ActivationNotFoundError, False),
    "EARLY_CANCEL_DENIED": (EarlyCancelDeniedError, True),
    "BAD_STATUS": (BadStatusError, False),
    "RATE_LIMIT_EXCEEDED": (RateLimitError, True),
    "TRY_LATER": (ServiceUnavailableError, True),
    "ERROR_SERVICE_UNAVAILABLE": (ServiceUnavailableError, True),
    "ERROR_SQL": (ServiceUnavailableError, True),
    "INTERNAL_ERROR": (ServiceUnavailableError, True),
}


def raise_for_wire_error(
    code: str,
    message: str | None = None,
    *,
    http_status: int | None = None,
    raw: Any = None,
) -> NexNumAPIError:
    """Instantiate the most specific NexNumAPIError subclass for a wire error token."""
    normalized = code.strip().upper()
    exc_cls, retryable = _ERROR_MAP.get(normalized, (NexNumAPIError, False))
    return exc_cls(
        normalized,
        message or normalized,
        http_status=http_status,
        retryable=retryable,
        raw=raw,
    )
