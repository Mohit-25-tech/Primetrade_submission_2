"""Application-specific exceptions."""


class TradingBotError(Exception):
    """Base exception for trading bot failures."""


class ValidationError(TradingBotError):
    """Raised when CLI or business input validation fails."""


class BinanceAPIError(TradingBotError):
    """Raised when Binance returns a handled API error response."""


class NetworkError(TradingBotError):
    """Raised when the Binance API cannot be reached."""

