"""Small in-memory callback state to keep callback_data short."""

from __future__ import annotations

from hashlib import sha1

from ..utils.persian_text import normalize_persian

_QUERIES: dict[str, str] = {}
_VALUES: dict[str, str] = {}


def remember_query(query: str) -> str:
    normalized = normalize_persian(query)
    token = sha1(normalized.encode("utf-8")).hexdigest()[:12]
    _QUERIES[token] = normalized
    return token


def get_query(token: str) -> str | None:
    return _QUERIES.get(token)


def remember_value(value: str) -> str:
    normalized = normalize_persian(value)
    token = sha1(normalized.encode("utf-8")).hexdigest()[:12]
    _VALUES[token] = normalized
    return token


def get_value(token: str) -> str | None:
    return _VALUES.get(token)
