# TradingRobotPlug — offline backtest edition

A deterministic fixture-to-report simulator derived from the private TradingRobotPlug project. It models fictional fills, fixed fees, adverse slippage and drawdown; rejects ambiguous candles, invalid inputs and live execution mode.

**Run (Python 3.10+; no external dependencies):**

```sh
python test_demo.py
python scripts/run_deterministic_backtest.py
```

The command writes `output/synthetic_report.json`. The five candles and fixed signal are invented, not market observations or proprietary trading rules. A repeated run produces byte-identical JSON. The 7 tests include deterministic output, insufficient simulated capital and rejection of malformed/non-finite/live inputs.

**Source:** offline engine and fixture loader extracted from the project; the signal, sample symbol, fixture and output location are deliberately adapted. No broker, connectivity, market subscription, account data, order execution, live trading or strategy-performance claim. The simulator covers a single completed fictional trade, not a general-purpose trading system.
