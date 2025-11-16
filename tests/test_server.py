"""Tests for MCP server."""

import pytest
import json
from unittest.mock import AsyncMock, patch
from crypto_mcp_server.server import app, list_tools, call_tool


@pytest.mark.asyncio
async def test_list_tools():
    """Test listing available tools."""
    tools = await list_tools()
    assert len(tools) == 4
    
    tool_names = [tool.name for tool in tools]
    assert "get_ticker" in tool_names
    assert "get_ohlcv" in tool_names
    assert "get_markets" in tool_names
    assert "get_order_book" in tool_names


@pytest.mark.asyncio
async def test_call_tool_get_ticker():
    """Test calling get_ticker tool."""
    mock_ticker = {"symbol": "BTC/USDT", "last": 50000}
    
    with patch('crypto_mcp_server.server.data_fetcher.get_ticker', 
               new_callable=AsyncMock, return_value=mock_ticker):
        result = await call_tool("get_ticker", {"symbol": "BTC/USDT"})
        assert len(result) == 1
        assert result[0].type == "text"
        data = json.loads(result[0].text)
        assert data == mock_ticker


@pytest.mark.asyncio
async def test_call_tool_get_ohlcv():
    """Test calling get_ohlcv tool."""
    mock_ohlcv = [[1234567890, 50000, 51000, 49000, 50500, 100]]
    
    with patch('crypto_mcp_server.server.data_fetcher.get_ohlcv',
               new_callable=AsyncMock, return_value=mock_ohlcv):
        result = await call_tool("get_ohlcv", {
            "symbol": "BTC/USDT",
            "timeframe": "1d",
            "limit": 100
        })
        assert len(result) == 1
        data = json.loads(result[0].text)
        assert data == mock_ohlcv


@pytest.mark.asyncio
async def test_call_tool_unknown():
    """Test calling unknown tool."""
    result = await call_tool("unknown_tool", {})
    assert len(result) == 1
    assert "Unexpected error" in result[0].text


@pytest.mark.asyncio
async def test_call_tool_error_handling():
    """Test error handling in tool calls."""
    with patch('crypto_mcp_server.server.data_fetcher.get_ticker',
               new_callable=AsyncMock, side_effect=Exception("Test error")):
        result = await call_tool("get_ticker", {"symbol": "BTC/USDT"})
        assert len(result) == 1
        assert "Unexpected error" in result[0].text
