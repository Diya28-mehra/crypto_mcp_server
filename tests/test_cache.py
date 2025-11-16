"""Tests for cache module."""

import time
import pytest
from crypto_mcp_server.cache import Cache


def test_cache_set_and_get(cache):
    """Test basic cache set and get operations."""
    cache.set("key1", "value1")
    assert cache.get("key1") == "value1"


def test_cache_expiration(cache):
    """Test cache entry expiration."""
    cache.set("key1", "value1", ttl=1)
    assert cache.get("key1") == "value1"
    time.sleep(1.1)
    assert cache.get("key1") is None


def test_cache_miss(cache):
    """Test cache miss returns None."""
    assert cache.get("nonexistent") is None


def test_cache_clear(cache):
    """Test cache clear operation."""
    cache.set("key1", "value1")
    cache.set("key2", "value2")
    cache.clear()
    assert cache.get("key1") is None
    assert cache.get("key2") is None


def test_cache_overwrite(cache):
    """Test overwriting existing cache entry."""
    cache.set("key1", "value1")
    cache.set("key1", "value2")
    assert cache.get("key1") == "value2"
