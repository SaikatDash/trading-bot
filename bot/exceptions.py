"""Custom exceptions used by the trading bot."""


class TradingBotError(Exception):
    """Base exception for expected trading bot failures."""


class ValidationError(TradingBotError):
    """Raised when user input fails validation."""


class BinanceAPIError(TradingBotError):
    """Raised when Binance returns an unsuccessful API response."""


class ConfigurationError(TradingBotError):
    """Raised when required configuration is missing or invalid."""

