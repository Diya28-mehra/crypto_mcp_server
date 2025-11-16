"""Data fetcher for cryptocurrency market data using CCXT."""

import ccxt
from typing import Optional, List, Dict, Any
from .cache import Cache
from .exceptions import ExchangeError, InvalidSymbolError, DataFetchError


class CryptoDataFetcher:
    """Fetches cryptocurrency data from exchanges via CCXT."""
    
    def __init__(self, exchange_id: str = "binance", cache_ttl: int = 60):
        self.exchange_id = exchange_id
        self.cache = Cache(default_ttl=cache_ttl)
        self._exchange: Optional[ccxt.Exchange] = None
    
    @property
    def exchange(self) -> ccxt.Exchange:
        """Lazy load exchange instance."""
        if self._exchange is None:
            try:
                exchange_class = getattr(ccxt, self.exchange_id)
                self._exchange = exchange_class()
            except AttributeError:
                raise ExchangeError(f"Exchange '{self.exchange_id}' not supported")
        return self._exchange
    
    async def get_ticker(self, symbol: str) -> Dict[str, Any]:
        """Get current ticker data for a symbol."""
        cache_key = f"ticker:{self.exchange_id}:{symbol}"
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        try:
            ticker = self.exchange.fetch_ticker(symbol)
            self.cache.set(cache_key, ticker)
            return ticker
        except ccxt.BadSymbol:
            raise InvalidSymbolError(f"Invalid symbol: {symbol}")
        except Exception as e:
            raise DataFetchError(f"Failed to fetch ticker: {str(e)}")

    async def get_ohlcv(
        self, 
        symbol: str, 
        timeframe: str = "1d", 
        limit: int = 100
    ) -> List[List]:
        """Get historical OHLCV data."""
        cache_key = f"ohlcv:{self.exchange_id}:{symbol}:{timeframe}:{limit}"
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            self.cache.set(cache_key, ohlcv, ttl=300)  # 5 min cache
            return ohlcv
        except ccxt.BadSymbol:
            raise InvalidSymbolError(f"Invalid symbol: {symbol}")
        except Exception as e:
            raise DataFetchError(f"Failed to fetch OHLCV: {str(e)}")
    
    async def get_markets(self) -> List[Dict[str, Any]]:
        """Get all available markets on the exchange."""
        cache_key = f"markets:{self.exchange_id}"
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        try:
            markets = self.exchange.fetch_markets()
            self.cache.set(cache_key, markets, ttl=3600)  # 1 hour cache
            return markets
        except Exception as e:
            raise DataFetchError(f"Failed to fetch markets: {str(e)}")
    
    async def get_order_book(self, symbol: str, limit: int = 20) -> Dict[str, Any]:
        """Get order book for a symbol."""
        cache_key = f"orderbook:{self.exchange_id}:{symbol}:{limit}"
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        try:
            order_book = self.exchange.fetch_order_book(symbol, limit)
            self.cache.set(cache_key, order_book, ttl=10)  # 10 sec cache
            return order_book
        except ccxt.BadSymbol:
            raise InvalidSymbolError(f"Invalid symbol: {symbol}")
        except Exception as e:
            raise DataFetchError(f"Failed to fetch order book: {str(e)}")
