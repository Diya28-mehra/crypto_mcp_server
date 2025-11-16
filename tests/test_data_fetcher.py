"""Tests for data fetcher module."""

import pytest
from unittest.mock import Mock, patch
from crypto_mcp_server.data_fetcher import CryptoDataFetcher
from crypto_mcp_server.exceptions import ExchangeError, InvalidSymbolError


def test_data_fetcher_initialization():
    """Test data fetcher initialization."""
    fetcher = CryptoDataFetcher(exchange_id="binance", cache_ttl=60)
    assert fetcher.exchange_id == "binance"
    assert fetcher.cache.default_ttl == 60


def test_invalid_exchange():
    """Test invalid exchange raises error."""
    fetcher = CryptoDataFetcher(exchange_id="invalid_exchange")
    with pytest.raises(ExchangeError):
        _ = fetcher.exchange


@pytest.mark.asyncio
async def test_get_ticker_with_cache(data_fetcher):
    """Test ticker fetching with caching."""
    mock_ticker = {"symbol": "BTC/USDT", "last": 50000}
    
    with patch.object(data_fetcher.exchange, 'fetch_ticker', return_value=mock_ticker):
        # First call - should fetch from exchange
        result1 = await data_fetcher.get_ticker("BTC/USDT")
        assert result1 == mock_ticker
        
        # Second call - should use cache
        result2 = await data_fetcher.get_ticker("BTC/USDT")
        assert result2 == mock_ticker
        
        # Verify exchange was called only once
        assert data_fetcher.exchange.fetch_ticker.call_count == 1


@pytest.mark.asyncio
async def test_get_ohlcv(data_fetcher):
    """Test OHLCV data fetching."""
    mock_ohlcv = [[1234567890, 50000, 51000, 49000, 50500, 100]]
    
    with patch.object(data_fetcher.exchange, 'fetch_ohlcv', return_value=mock_ohlcv):
        result = await data_fetcher.get_ohlcv("BTC/USDT", "1d", 100)
        assert result == mock_ohlcv


@pytest.mark.asyncio
async def test_get_markets(data_fetcher):
    """Test markets fetching."""
    mock_markets = [{"symbol": "BTC/USDT", "active": True}]
    
    with patch.object(data_fetcher.exchange, 'fetch_markets', return_value=mock_markets):
        result = await data_fetcher.get_markets()
        assert result == mock_markets


@pytest.mark.asyncio
async def test_get_order_book(data_fetcher):
    """Test order book fetching."""
    mock_order_book = {"bids": [[50000, 1]], "asks": [[50100, 1]]}
    
    with patch.object(data_fetcher.exchange, 'fetch_order_book', return_value=mock_order_book):
        result = await data_fetcher.get_order_book("BTC/USDT", 20)
        assert result == mock_order_book
