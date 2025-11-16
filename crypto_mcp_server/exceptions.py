"""Custom exceptions for the crypto MCP server."""


class CryptoMCPError(Exception):
    """Base exception for crypto MCP server."""
    pass


class ExchangeError(CryptoMCPError):
    """Exception raised for exchange-related errors."""
    pass


class InvalidSymbolError(CryptoMCPError):
    """Exception raised for invalid trading symbols."""
    pass


class DataFetchError(CryptoMCPError):
    """Exception raised when data fetching fails."""
    pass
