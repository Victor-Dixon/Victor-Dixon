import json
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from tradingrobotplug.backtest.engine import BacktestConfig, BacktestValidationError, run_deterministic_smoke
from tradingrobotplug.backtest.fixture import FixtureValidationError
FIXTURE = ROOT / "data/fixtures/backtests/synthetic_smoke.json"

class BacktestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = Path(self.tmp.name) / "report.json"

    def run_fixture(self, config=None, mutate=None):
        path = FIXTURE
        if mutate:
            data = json.loads(FIXTURE.read_text())
            mutate(data)
            path = Path(self.tmp.name) / "fixture.json"
            path.write_text(json.dumps(data))
        return run_deterministic_smoke(path, self.out, config)

    def test_deterministic(self):
        first = self.run_fixture()
        raw = self.out.read_bytes()
        self.assertEqual(first, self.run_fixture())
        self.assertEqual(raw, self.out.read_bytes())
        self.assertEqual(first["trade_count"], 1)
        self.assertEqual(first["mode"], "paper")
        self.assertEqual(first["trade"]["exit_reason"], "profit_target")
        self.assertGreater(first["fees_and_slippage"]["fee_bps"], 0)

    def test_live_rejected(self):
        with self.assertRaises(BacktestValidationError):
            self.run_fixture(BacktestConfig(execution_mode="live"))
        self.assertFalse(self.out.exists())

    def test_nonfinite_config_rejected(self):
        with self.assertRaises(BacktestValidationError):
            self.run_fixture(BacktestConfig(quantity=Decimal("NaN")))

    def test_invalid_candle_rejected(self):
        with self.assertRaises(FixtureValidationError):
            self.run_fixture(mutate=lambda d: d["candles"][0].update(high=1))

    def test_external_input_rejected(self):
        with self.assertRaises(FixtureValidationError):
            self.run_fixture(mutate=lambda d: d.update(broker_config={}))

    def test_ambiguous_exit_rejected(self):
        with self.assertRaises(BacktestValidationError):
            self.run_fixture(mutate=lambda d: d["candles"][2].update(low=240, high=260))

    def test_insufficient_capital_rejected(self):
        with self.assertRaises(BacktestValidationError):
            self.run_fixture(BacktestConfig(starting_capital=Decimal("1")))

if __name__ == "__main__":
    unittest.main(verbosity=2)
