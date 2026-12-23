"""Typed Pydantic v2 models for all NexNum Carrier Wire routes, SSE, and webhooks."""

from __future__ import annotations

from datetime import datetime
from enum import IntEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ActivationStatusCode(IntEnum):
    """Valid lifecycle transition codes for `action=setStatus`."""

    READY = 1
    RETRY = 3
    COMPLETE = 6
    CANCEL = 8
    CANCEL_LEGACY = -1


class NexNumModel(BaseModel):
    """Base model permitting forward-compatible extra fields from the gateway."""

    model_config = ConfigDict(populate_by_name=True, extra="ignore")


class Balance(NexNumModel):
    """Response from `action=getBalance`."""

    status: str = "success"
    balance: float
    currency: str = "POINTS"
    display: str


class Country(NexNumModel):
    """Country catalog record from `action=getCountriesList`."""

    id: int
    name: str
    code: str
    flag_icon: str | None = Field(default=None, alias="flagIcon")
    country_icon: str | None = Field(default=None, alias="countryIcon")
    flag_url: str | None = None


class Service(NexNumModel):
    """Service catalog record from `action=getServicesList`."""

    id: int
    name: str
    code: str
    service_icon: str | None = Field(default=None, alias="serviceIcon")
    icon_url: str | None = None


class Provider(NexNumModel):
    """Active provider pool entry from `action=getOperatorsList`."""

    id: str
    name: str


class ProviderPrice(NexNumModel):
    """Per-provider price and live stock entry inside `getPrices`."""

    count: int = 0
    price: float = 0.0
    provider_id: str
    provider_name: str | None = None


class ServicePrice(NexNumModel):
    """Aggregated price and stock entry for a country/service pair in `getPrices`."""

    price: float = 0.0
    cost: float = 0.0
    count: int = 0
    providers: dict[str, ProviderPrice] = Field(default_factory=dict)


class RouteQuote(NexNumModel):
    """Flattened, enriched offer joining price matrix, catalog metadata, and logos."""

    country_id: int
    country_name: str | None = None
    country_code: str | None = None
    country_flag_url: str | None = None
    service_id: int
    service_name: str | None = None
    service_code: str | None = None
    service_icon_url: str | None = None
    provider_id: str
    provider_name: str | None = None
    price: float
    stock: int


class PurchasedNumber(NexNumModel):
    """Response from `action=getNumber`."""

    status: str = "success"
    activation_id: str = Field(alias="activationId")
    phone_number: str = Field(alias="phoneNumber")
    country: int | str | None = None
    service: int | str | None = None
    operator: str | None = "any"
    cost: float = 0.0

    @property
    def e164(self) -> str:
        """Return phone number prefixed with `+`."""
        cleaned = self.phone_number.strip()
        return cleaned if cleaned.startswith("+") else f"+{cleaned}"


class SmsReceipt(NexNumModel):
    """Individual SMS receipt returned by `getStatus` or `getNumbersStatus`."""

    id: str | None = None
    service_code: str | None = Field(default=None, alias="serviceCode")
    service_name: str | None = Field(default=None, alias="serviceName")
    code: str | None = None
    text: str | None = None
    content: str | None = None
    sender: str | None = None
    date_time: str | None = Field(default=None, alias="dateTime")
    received_at: str | None = Field(default=None, alias="receivedAt")

    @property
    def body(self) -> str:
        """Return the SMS body text regardless of gateway field name."""
        return self.text or self.content or ""


class ActivationStatusResponse(NexNumModel):
    """Response from `action=getStatus`."""

    status: str
    activation_id: str = Field(default="", alias="activationId")
    code: str | None = None
    phone_number: str | None = Field(default=None, alias="phoneNumber")
    full_sms: str | None = Field(default=None, alias="fullSms")
    sender: str | None = None
    message: str | None = None
    sms: list[SmsReceipt] = Field(default_factory=list)

    @property
    def is_ok(self) -> bool:
        """True once an OTP code has been received."""
        return self.status == "STATUS_OK"

    @property
    def is_waiting(self) -> bool:
        """True while awaiting SMS delivery."""
        return self.status.startswith("STATUS_WAIT")

    @property
    def is_terminal(self) -> bool:
        """True for `STATUS_OK`, `STATUS_CANCEL`, or `STATUS_TIMEOUT`."""
        return self.status in {"STATUS_OK", "STATUS_CANCEL", "STATUS_TIMEOUT"}


class StatusUpdateResult(NexNumModel):
    """Response from `action=setStatus`."""

    status: str = "success"
    message: str
    activation_id: str | None = Field(default=None, alias="activationId")


class ActiveOrder(NexNumModel):
    """Active activation entry from `action=getNumbersStatus`."""

    activation_id: str = ""
    phone: str
    country_id: int | None = Field(default=None, alias="countryId")
    country_name: str = Field(default="", alias="countryName")
    service_name: str = Field(default="", alias="serviceName")
    status: str
    sms: list[SmsReceipt] = Field(default_factory=list)

    @property
    def latest_code(self) -> str | None:
        """Most recent extracted OTP code, if any SMS arrived."""
        return self.sms[0].code if self.sms else None


class SseEvent(NexNumModel):
    """Single Server-Sent Event frame emitted by `action=watchStatus`."""

    event: str = "message"
    data: dict[str, Any] | str = ""
    raw: str = ""

    @property
    def status(self) -> str | None:
        if isinstance(self.data, dict):
            val = self.data.get("status")
            return str(val) if val is not None else None
        return None

    @property
    def code(self) -> str | None:
        if isinstance(self.data, dict):
            val = self.data.get("code")
            return str(val) if val else None
        return None

    @property
    def sender(self) -> str | None:
        if isinstance(self.data, dict):
            val = self.data.get("sender")
            return str(val) if val is not None else None
        return None

    @property
    def full_sms(self) -> str | None:
        if isinstance(self.data, dict):
            val = self.data.get("fullSms")
            return str(val) if val is not None else None
        return None

    @property
    def is_keepalive(self) -> bool:
        return self.event == "keepalive"

    @property
    def is_done(self) -> bool:
        return self.event == "done"

    @property
    def is_error(self) -> bool:
        return self.event == "error"


class WebhookEvent(NexNumModel):
    """Canonical outbound webhook envelope sent by `NexNum-Webhook/2.0`."""

    user_id: str = Field(alias="userId")
    event: str
    timestamp: datetime | str
    data: dict[str, Any] = Field(default_factory=dict)

    @property
    def activation_id(self) -> str | None:
        val = self.data.get("activationId")
        return str(val) if val is not None else None

    @property
    def phone_number(self) -> str | None:
        val = self.data.get("phoneNumber")
        return str(val) if val is not None else None

    @property
    def service_code(self) -> str | None:
        val = self.data.get("serviceCode")
        return str(val) if val is not None else None

    @property
    def otp_code(self) -> str | None:
        val = self.data.get("code")
        return str(val) if val is not None else None

    @property
    def sender(self) -> str | None:
        val = self.data.get("sender")
        return str(val) if val is not None else None

    @property
    def message(self) -> str | None:
        val = self.data.get("message")
        return str(val) if val is not None else None


PriceMatrix = dict[str, dict[str, ServicePrice]]
