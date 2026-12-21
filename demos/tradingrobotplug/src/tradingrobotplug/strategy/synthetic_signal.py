"""A fictional fixed signal for testing the offline simulator, not a trading strategy."""
from dataclasses import dataclass

@dataclass(frozen=True)
class StrategySignal:
    symbol: str = "DEMO"
    entry: float = 248.50
    stop_loss: float = 245.00
    profit_target: float = 255.00

def generate_demo_signal() -> StrategySignal:
    return StrategySignal()
