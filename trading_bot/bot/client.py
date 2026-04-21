"""Low-level Binance Futures Testnet client."""

from __future__ import annotations

import hashlib
import hmac
import logging
import time
from typing import Any
from urllib.parse import urlencode
from urllib.parse import parse_qsl, urlsplit, urlunsplit

import requests

from .exceptions import BinanceAPIError, NetworkError


class BinanceFuturesTestnetClient:
    """Wrapper for Binance USDT-M Futures Testnet signed requests."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://testnet.binancefuture.com",
        timeout: int = 15,
    ) -> None:
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.logger = logging.getLogger(self.__class__.__name__)

    def _sign_params(self, params: dict[str, Any]) -> str:
        query_string = urlencode(params, doseq=True)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return f"{query_string}&signature={signature}"

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        signed: bool = False,
    ) -> dict[str, Any]:
        request_params = params.copy() if params else {}
        headers = {"X-MBX-APIKEY": self.api_key}
        url = f"{self.base_url}{path}"

        if signed:
            request_params["timestamp"] = int(time.time() * 1000)
            query_string = self._sign_params(request_params)
        else:
            query_string = urlencode(request_params, doseq=True)

        request_url = f"{url}?{query_string}" if query_string else url
        self.logger.info(
            "Binance request | method=%s url=%s",
            method,
            self.redact_url(request_url),
        )

        try:
            response = requests.request(
                method=method,
                url=request_url,
                headers=headers,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            self.logger.exception("Network failure while calling Binance.")
            raise NetworkError(f"Network failure while calling Binance: {exc}") from exc

        body_preview = response.text[:1000]
        self.logger.info(
            "Binance response | status_code=%s body=%s",
            response.status_code,
            body_preview,
        )

        try:
            payload = response.json()
        except ValueError:
            raise BinanceAPIError(
                f"Binance returned a non-JSON response: {body_preview}"
            ) from None

        if response.status_code >= 400:
            message = payload.get("msg", "Unknown Binance API error.")
            code = payload.get("code", "N/A")
            raise BinanceAPIError(f"Binance API error {code}: {message}")

        return payload

    @staticmethod
    def redact_url(url: str) -> str:
        """Hide sensitive query parameters before writing URLs to logs."""
        split_url = urlsplit(url)
        query_params = []
        for key, value in parse_qsl(split_url.query, keep_blank_values=True):
            if key.lower() == "signature":
                query_params.append((key, "[REDACTED]"))
            else:
                query_params.append((key, value))

        redacted_query = urlencode(query_params, doseq=True)
        return urlunsplit(
            (
                split_url.scheme,
                split_url.netloc,
                split_url.path,
                redacted_query,
                split_url.fragment,
            )
        )

    def ping(self) -> dict[str, Any]:
        return self._request("GET", "/fapi/v1/ping", signed=False)

    def place_order(self, params: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/fapi/v1/order", params=params, signed=True)
