"""Tests for custom exceptions."""

import pytest
from crypto_mcp_server.exceptions import (
    CryptoMCPError,
    ExchangeError,
    InvalidSymbolError,
    DataFetchError
)


def test_exchange_error():
    """Test exchange error."""
    with pytest.raises(ExchangeError):
        raise ExchangeError("Exchange not found")


def test_invalid_symbol_error():
    """Test invalid symbol error."""
    with pytest.raises(InvalidSymbolError):
        raise InvalidSymbolError("Invalid symbol")


def test_data_fetch_error():
    """Test data fetch error."""
    with pytest.raises(DataFetchError):
        raise DataFetchError("Failed to fetch data")
