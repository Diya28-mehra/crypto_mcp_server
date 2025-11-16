"""Main MCP server implementation for cryptocurrency data."""

import os
import json
from typing import Any
from mcp.server import Server
from mcp.types import Tool, TextContent
from dotenv import load_dotenv

from .data_fetcher import CryptoDataFetcher
from .exceptions import CryptoMCPError

load_dotenv()

# Server configuration
DEFAULT_EXCHANGE = os.getenv("DEFAULT_EXCHANGE", "binance")
CACHE_TTL = int(os.getenv("CACHE_TTL", "60"))

# Initialize server
app = Server("crypto-mcp-server")
data_fetcher = CryptoDataFetcher(exchange_id=DEFAULT_EXCHANGE, cache_ttl=CACHE_TTL)


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available MCP tools."""
    return [
        Tool(
            name="get_ticker",
            description="Get real-time ticker data for a cryptocurrency symbol",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "Trading pair symbol (e.g., BTC/USDT)"
                    }
                },
                "required": ["symbol"]
            }
        ),
        Tool(
            name="get_ohlcv",
            description="Get historical OHLCV (candlestick) data",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "Trading pair symbol (e.g., BTC/USDT)"
                    },
                    "timeframe": {
                        "type": "string",
                        "description": "Timeframe (1m, 5m, 1h, 1d, etc.)",
                        "default": "1d"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Number of candles to fetch",
                        "default": 100
                    }
                },
                "required": ["symbol"]
            }
        ),
        Tool(
            name="get_markets",
            description="Get list of all available trading markets",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_order_book",
            description="Get order book (bids/asks) for a symbol",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "Trading pair symbol (e.g., BTC/USDT)"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Number of orders to fetch",
                        "default": 20
                    }
                },
                "required": ["symbol"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""
    try:
        if name == "get_ticker":
            result = await data_fetcher.get_ticker(arguments["symbol"])
        elif name == "get_ohlcv":
            result = await data_fetcher.get_ohlcv(
                arguments["symbol"],
                arguments.get("timeframe", "1d"),
                arguments.get("limit", 100)
            )
        elif name == "get_markets":
            result = await data_fetcher.get_markets()
        elif name == "get_order_book":
            result = await data_fetcher.get_order_book(
                arguments["symbol"],
                arguments.get("limit", 20)
            )
        else:
            raise ValueError(f"Unknown tool: {name}")
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    except CryptoMCPError as e:
        return [TextContent(
            type="text",
            text=f"Error: {str(e)}"
        )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=f"Unexpected error: {str(e)}"
        )]


async def main():
    """Run the MCP server."""
    from mcp.server.stdio import stdio_server
    
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )
