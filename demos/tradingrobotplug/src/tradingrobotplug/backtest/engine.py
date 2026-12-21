"""One deterministic fixture-to-report paper backtest path."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

from tradingrobotplug.backtest.fixture import Candle, MarketFixture, load_fixture
from tradingrobotplug.strategy.synthetic_signal import (
    StrategySignal,
    generate_demo_signal,
)

BPS = Decimal("10000")
REPORT_SCHEMA = "tradingrobotplug.deterministic_backtest.v1"
STRATEGY_ID = "synthetic_fixed_signal_v1"


class BacktestValidationError(ValueError):
    """Raised when deterministic paper execution cannot proceed safely."""


@dataclass(frozen=True)
class BacktestConfig:
    starting_capital: Decimal = Decimal("10000")
    quantity: Decimal = Decimal("10")
    fee_per_order: Decimal = Decimal("1.00")
    fee_bps: Decimal = Decimal("1")
    slippage_bps: Decimal = Decimal("5")
    execution_mode: str = "paper"

    def validate(self) -> None:
        if self.execution_mode not in {"paper", "dry_run"}:
            raise BacktestValidationError("only paper or dry_run execution is allowed")
        if not all(v.is_finite() for v in (self.starting_capital, self.quantity, self.fee_per_order, self.fee_bps, self.slippage_bps)):
            raise BacktestValidationError("configuration must be finite")
        if self.starting_capital <= 0 or self.quantity <= 0:
            raise BacktestValidationError("capital and quantity must be positive")
        if min(self.fee_per_order, self.fee_bps, self.slippage_bps) < 0:
            raise BacktestValidationError("fees and slippage cannot be negative")


def execution_price(price: Decimal, side: str, slippage_bps: Decimal) -> Decimal:
    """Apply adverse deterministic slippage to a paper fill."""
    multiplier = Decimal("1") + slippage_bps / BPS
    if side == "sell":
        multiplier = Decimal("1") - slippage_bps / BPS
    if side not in {"buy", "sell"} or multiplier <= 0:
        raise BacktestValidationError("invalid paper execution side or slippage")
    return price * multiplier


def order_fee(notional: Decimal, config: BacktestConfig) -> Decimal:
    """Calculate fixed plus notional paper fees."""
    if notional < 0:
        raise BacktestValidationError("notional cannot be negative")
    return config.fee_per_order + notional * config.fee_bps / BPS


def maximum_drawdown(equity_curve: list[Decimal]) -> Decimal:
    """Return peak-to-trough drawdown as a non-negative fraction."""
    if not equity_curve or equity_curve[0] <= 0:
        raise BacktestValidationError("equity curve must begin above zero")
    peak = equity_curve[0]
    maximum = Decimal("0")
    for equity in equity_curve:
        peak = max(peak, equity)
        maximum = max(maximum, (peak - equity) / peak)
    return maximum


def _exit_trigger(candle: Candle, signal: StrategySignal) -> tuple[str, Decimal] | None:
    stop = Decimal(str(signal.stop_loss))
    target = Decimal(str(signal.profit_target))
    stop_hit = candle.low <= stop
    target_hit = candle.high >= target
    if stop_hit and target_hit:
        raise BacktestValidationError("ambiguous candle touches stop and target")
    if stop_hit:
        return "stop_loss", stop
    if target_hit:
        return "profit_target", target
    return None


def _paper_simulation(
    fixture: MarketFixture, signal: StrategySignal, config: BacktestConfig
) -> dict[str, Any]:
    entry_target = Decimal(str(signal.entry))
    cash = config.starting_capital
    equity_curve = [cash]
    entry: dict[str, Any] | None = None
    trade: dict[str, Any] | None = None
    signal_consumed = False
    for candle in fixture.candles:
        if not signal_consumed and candle.low <= entry_target <= candle.high:
            fill = execution_price(entry_target, "buy", config.slippage_bps)
            notional = fill * config.quantity
            fee = order_fee(notional, config)
            if notional + fee > cash:
                raise BacktestValidationError("insufficient paper capital")
            cash -= notional + fee
            entry = {"timestamp": candle.timestamp_text, "fill": fill, "fee": fee}
            signal_consumed = True
        elif entry is not None:
            trigger = _exit_trigger(candle, signal)
            if trigger:
                reason, raw_price = trigger
                fill = execution_price(raw_price, "sell", config.slippage_bps)
                notional = fill * config.quantity
                fee = order_fee(notional, config)
                cash += notional - fee
                trade = {
                    "entry_timestamp": entry["timestamp"],
                    "exit_timestamp": candle.timestamp_text,
                    "entry_fill": entry["fill"],
                    "exit_fill": fill,
                    "entry_fee": entry["fee"],
                    "exit_fee": fee,
                    "exit_reason": reason,
                }
                entry = None
        if entry is None:
            equity_curve.append(cash)
        else:
            liquidation = execution_price(candle.close, "sell", config.slippage_bps)
            notional = liquidation * config.quantity
            equity_curve.append(cash + notional - order_fee(notional, config))
    if entry is not None:
        raise BacktestValidationError("fixture ended with an open paper position")
    if trade is None:
        raise BacktestValidationError("fixture did not complete the baseline paper trade")
    return {"ending_equity": cash, "equity_curve": equity_curve, "trade": trade}


def _number(value: Decimal) -> float:
    return float(value.quantize(Decimal("0.00000001")))


def run_deterministic_smoke(
    fixture_path: Path | str, output_path: Path | str, config: BacktestConfig | None = None
) -> dict[str, Any]:
    """Run the sole offline baseline and write deterministic JSON evidence."""
    if "://" in str(output_path):
        raise BacktestValidationError("output path must be local")
    output_path = Path(output_path)
    config = config or BacktestConfig()
    config.validate()
    fixture = load_fixture(fixture_path)
    signal = generate_demo_signal()
    if fixture.symbol != signal.symbol:
        raise BacktestValidationError("fixture symbol does not match strategy")
    result = _paper_simulation(fixture, signal, config)
    ending = result["ending_equity"]
    total_return = (ending - config.starting_capital) / config.starting_capital
    config_data = {key: str(value) for key, value in asdict(config).items()}
    identity = json.dumps(
        {"fixture_digest": fixture.digest, "strategy": STRATEGY_ID, "config": config_data},
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    report = {
        "schema": REPORT_SCHEMA,
        "run_id": hashlib.sha256(identity).hexdigest(),
        "mode": config.execution_mode,
        "strategy_id": STRATEGY_ID,
        "fixture": {"id": fixture.fixture_id, "sha256": fixture.digest},
        "data_window": {
            "start": fixture.candles[0].timestamp_text,
            "end": fixture.candles[-1].timestamp_text,
            "interval": fixture.interval,
            "candles": len(fixture.candles),
        },
        "starting_capital": _number(config.starting_capital),
        "position_assumptions": {"side": "long", "quantity": _number(config.quantity)},
        "fees_and_slippage": {
            "fee_per_order": _number(config.fee_per_order),
            "fee_bps": _number(config.fee_bps),
            "slippage_bps": _number(config.slippage_bps),
        },
        "trade_count": int(result["trade"] is not None),
        "ending_equity": _number(ending),
        "total_return": _number(total_return),
        "maximum_drawdown": _number(maximum_drawdown(result["equity_curve"])),
        "trade": {key: _number(value) if isinstance(value, Decimal) else value for key, value in result["trade"].items()},
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report
