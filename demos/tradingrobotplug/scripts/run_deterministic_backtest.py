#!/usr/bin/env python3
"""Run the deterministic offline backtesting smoke baseline."""

from __future__ import annotations

import argparse
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tradingrobotplug.backtest import BacktestConfig, run_deterministic_smoke

DEFAULT_FIXTURE = ROOT / "data/fixtures/backtests/synthetic_smoke.json"
DEFAULT_OUTPUT = ROOT / "output/synthetic_report.json"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", default=str(DEFAULT_FIXTURE))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--starting-capital", type=Decimal, default=Decimal("10000"))
    parser.add_argument("--quantity", type=Decimal, default=Decimal("10"))
    parser.add_argument("--fee-per-order", type=Decimal, default=Decimal("1"))
    parser.add_argument("--fee-bps", type=Decimal, default=Decimal("1"))
    parser.add_argument("--slippage-bps", type=Decimal, default=Decimal("5"))
    args = parser.parse_args()
    report = run_deterministic_smoke(
        args.fixture,
        args.output,
        BacktestConfig(
            starting_capital=args.starting_capital,
            quantity=args.quantity,
            fee_per_order=args.fee_per_order,
            fee_bps=args.fee_bps,
            slippage_bps=args.slippage_bps,
        ),
    )
    print(
        "BACKTEST=PASS "
        f"run_id={report['run_id']} trades={report['trade_count']} "
        f"ending_equity={report['ending_equity']:.8f} "
        f"total_return={report['total_return']:.8f} "
        f"maximum_drawdown={report['maximum_drawdown']:.8f}"
    )
    print(f"REPORT={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
