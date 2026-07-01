"""Small Binance USDT-M Futures Testnet REST client."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
import hashlib
import hmac
import json
import os
from pathlib import Path
import time
from typing import Any
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .exceptions import BinanceAPIError, ConfigurationError


TESTNET_BASE_URL = "https://testnet.binancefuture.com"
PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class BinanceCredentials:
    api_key: str
    api_secret: str

    @classmethod
    def from_environment(cls) -> "BinanceCredentials":
        load_env_file()
        api_key = os.getenv("BINANCE_API_KEY", "").strip()
        api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
        if not api_key or not api_secret:
            raise ConfigurationError(
                "Set BINANCE_API_KEY and BINANCE_API_SECRET before placing live testnet orders."
            )
        return cls(api_key=api_key, api_secret=api_secret)


class BinanceFuturesClient:
    def __init__(
        self,
        credentials: BinanceCredentials,
        logger,
        base_url: str = TESTNET_BASE_URL,
        recv_window: int = 5000,
        timeout: int = 10,
    ) -> None:
        self.credentials = credentials
        self.base_url = base_url.rstrip("/")
        self.recv_window = recv_window
        self.timeout = timeout
        self.logger = logger

    def get_server_time(self) -> int:
        with urlopen(f"{self.base_url}/fapi/v1/time", timeout=self.timeout) as response:
            return int(json.loads(response.read().decode("utf-8"))["serverTime"])

    def place_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        signed_payload = self._signed_payload(payload)
        safe_payload = self._mask_sensitive(signed_payload)
        self.logger.info("API request POST /fapi/v1/order %s", json.dumps(safe_payload))

        try:
            query_string = urlencode(signed_payload)
            request = Request(
                f"{self.base_url}/fapi/v1/order?{query_string}",
                method="POST",
                headers={"X-MBX-APIKEY": self.credentials.api_key},
            )
            with urlopen(request, timeout=self.timeout) as response:
                status_code = response.status
                response_data = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            status_code = exc.code
            raw_body = exc.read().decode("utf-8", errors="replace")
            try:
                response_data = json.loads(raw_body)
            except ValueError:
                response_data = {"raw": raw_body}
        except URLError as exc:
            self.logger.exception("Network error while placing order")
            raise BinanceAPIError(f"Network error while placing order: {exc}") from exc

        self.logger.info(
            "API response status=%s body=%s",
            status_code,
            json.dumps(response_data, default=str),
        )

        if status_code >= 400:
            message = response_data.get("msg", response_data)
            if status_code == 401:
                message = (
                    f"{message}. Check that you are using Binance Futures Testnet API credentials, "
                    "the key has Futures permissions enabled, and any IP restriction allows this machine."
                )
            raise BinanceAPIError(f"Binance API error {status_code}: {message}")

        return response_data

    def _signed_payload(self, payload: dict[str, Any]) -> dict[str, str]:
        normalized = {
            key: self._format_value(value)
            for key, value in payload.items()
            if value is not None
        }
        normalized["recvWindow"] = str(self.recv_window)
        normalized["timestamp"] = str(self._timestamp())
        query_string = urlencode(normalized)
        signature = hmac.new(
            self.credentials.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        normalized["signature"] = signature
        return normalized

    def _timestamp(self) -> int:
        try:
            return self.get_server_time()
        except (HTTPError, URLError, TimeoutError):
            return int(time.time() * 1000)

    @staticmethod
    def _format_value(value: Any) -> str:
        if isinstance(value, Decimal):
            return format(value.normalize(), "f")
        return str(value)

    @staticmethod
    def _mask_sensitive(payload: dict[str, str]) -> dict[str, str]:
        safe_payload = dict(payload)
        if "signature" in safe_payload:
            safe_payload["signature"] = "***"
        return safe_payload


def load_env_file(path: Path | None = None) -> None:
    env_path = path or PROJECT_ROOT / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value
