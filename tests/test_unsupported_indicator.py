"""Fail-soft behavior for unsupported / hallucinated indicator names.

Regression test for trading-dashboard td-w7o: the market-analyst LLM
sometimes hallucinates an invalid indicator name (e.g. "attribut"). The
data layer must NOT raise (which aborted the whole analysis -> HOLD ->
0 signals); it must return an informative "[skipped]" string so the
analyst tool call succeeds and analysis continues with valid indicators.
"""

from tradingagents.dataflows.y_finance import (
    get_stock_stats_indicators_window,
)
from tradingagents.dataflows.alpha_vantage_indicator import get_indicator


def test_yfinance_unsupported_indicator_fails_soft():
    result = get_stock_stats_indicators_window(
        "AAPL", "attribut", "2026-05-01", 5
    )
    assert isinstance(result, str)
    assert result.startswith("[skipped]")
    assert "attribut" in result


def test_alpha_vantage_unsupported_indicator_fails_soft():
    result = get_indicator("AAPL", "attribut", "2026-05-01", 5)
    assert isinstance(result, str)
    assert result.startswith("[skipped]")
    assert "attribut" in result
