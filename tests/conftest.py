"""Pytest configuration and fixtures."""

import pytest
from crypto_mcp_server.cache import Cache
from crypto_mcp_server.data_fetcher import CryptoDataFetcher


@pytest.fixture
def cache():
    """Create a cache instance for testing."""
    return Cache(default_ttl=60)


@pytest.fixture
def data_fetcher():
    """Create a data fetcher instance for testing."""
    return CryptoDataFetcher(exchange_id="binance", cache_ttl=60)
