"""Load and validate local synthetic OHLCV fixtures."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any


class FixtureValidationError(ValueError):
    """Raised when an offline fixture is unsafe or malformed."""


@dataclass(frozen=True)
class Candle:
    timestamp: datetime
    timestamp_text: str
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal


@dataclass(frozen=True)
class MarketFixture:
    fixture_id: str
    symbol: str
    interval: str
    digest: str
    candles: tuple[Candle, ...]


def _decimal(value: Any, field: str, index: int) -> Decimal:
    if isinstance(value, bool):
        raise FixtureValidationError(f"candle {index}: {field} must be numeric")
    try:
        number = Decimal(str(value))
    except (InvalidOperation, TypeError) as exc:
        raise FixtureValidationError(f"candle {index}: {field} must be numeric") from exc
    if not number.is_finite():
        raise FixtureValidationError(f"candle {index}: {field} must be finite")
    return number


def _parse_candle(raw: Any, index: int) -> Candle:
    if not isinstance(raw, dict):
        raise FixtureValidationError(f"candle {index}: expected an object")
    required = {"timestamp", "open", "high", "low", "close", "volume"}
    missing = sorted(required - raw.keys())
    if missing:
        raise FixtureValidationError(f"candle {index}: missing {', '.join(missing)}")
    timestamp_text = raw["timestamp"]
    if not isinstance(timestamp_text, str):
        raise FixtureValidationError(f"candle {index}: timestamp must be text")
    try:
        timestamp = datetime.fromisoformat(timestamp_text)
    except ValueError as exc:
        raise FixtureValidationError(f"candle {index}: invalid timestamp") from exc
    if timestamp.tzinfo is None:
        raise FixtureValidationError(f"candle {index}: timestamp requires timezone")
    values = {name: _decimal(raw[name], name, index) for name in required - {"timestamp"}}
    if any(values[name] <= 0 for name in ("open", "high", "low", "close")):
        raise FixtureValidationError(f"candle {index}: prices must be positive")
    if values["volume"] < 0:
        raise FixtureValidationError(f"candle {index}: volume cannot be negative")
    if values["high"] < max(values["open"], values["close"]):
        raise FixtureValidationError(f"candle {index}: high is inconsistent")
    if values["low"] > min(values["open"], values["close"]):
        raise FixtureValidationError(f"candle {index}: low is inconsistent")
    if values["low"] > values["high"]:
        raise FixtureValidationError(f"candle {index}: low exceeds high")
    return Candle(timestamp, timestamp_text, **values)


def _reject_external_values(value: Any) -> None:
    if isinstance(value, str) and "://" in value:
        raise FixtureValidationError("network URLs are forbidden")
    if isinstance(value, dict):
        forbidden = {"broker", "broker_config", "live_execution"} & value.keys()
        if forbidden:
            raise FixtureValidationError(f"forbidden fixture configuration: {sorted(forbidden)}")
        for child in value.values():
            _reject_external_values(child)
    elif isinstance(value, list):
        for child in value:
            _reject_external_values(child)


def load_fixture(path: Path | str) -> MarketFixture:
    """Load a local fixture, rejecting external inputs and invalid candles."""
    raw_path = str(path)
    if "://" in raw_path:
        raise FixtureValidationError("fixture path must be local")
    path = Path(path)
    try:
        payload_bytes = path.read_bytes()
        payload = json.loads(payload_bytes)
    except OSError as exc:
        raise FixtureValidationError(f"cannot read fixture: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise FixtureValidationError(f"fixture is not valid JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise FixtureValidationError("fixture must be an object")
    _reject_external_values(payload)
    if payload.get("schema") != "tradingrobotplug.synthetic_ohlcv.v1":
        raise FixtureValidationError("unsupported fixture schema")
    fixture_id = payload.get("fixture_id")
    symbol = payload.get("symbol")
    interval = payload.get("interval")
    if not all(isinstance(value, str) and value for value in (fixture_id, symbol, interval)):
        raise FixtureValidationError("fixture_id, symbol, and interval are required")
    raw_candles = payload.get("candles")
    if not isinstance(raw_candles, list) or not raw_candles:
        raise FixtureValidationError("fixture requires at least one candle")
    candles = tuple(_parse_candle(raw, index) for index, raw in enumerate(raw_candles))
    for previous, current in zip(candles, candles[1:]):
        if current.timestamp <= previous.timestamp:
            raise FixtureValidationError("candle timestamps must be strictly chronological")
    return MarketFixture(
        fixture_id=fixture_id,
        symbol=symbol,
        interval=interval,
        digest=hashlib.sha256(payload_bytes).hexdigest(),
        candles=candles,
    )
