"""Crypto slash-form is normalized to yfinance dash-form on every yfinance path.

Regression test for trading-dashboard td-m6o: yfinance is a stock data
source and only understands the dash form ("BTC-USD"). Crypto symbols
arrive in the BASE/QUOTE slash form ("BTC/USD") and produce
"unexpected character" / 404 / "possibly delisted" when passed verbatim.

Every yfinance entry point in tradingagents.dataflows must normalize
slash -> dash BEFORE the yfinance call, while leaving equity symbols
(no slash) unchanged. These tests mock yfinance and assert the symbol
actually handed to yfinance is the dash form.
"""

from unittest.mock import MagicMock, patch

import pandas as pd

import tradingagents.dataflows.y_finance as y_finance
import tradingagents.dataflows.stockstats_utils as stockstats_utils
import tradingagents.dataflows.yfinance_news as yfinance_news


def _price_frame() -> pd.DataFrame:
    idx = pd.to_datetime(["2026-05-01", "2026-05-02"])
    return pd.DataFrame(
        {"Open": [1.0, 1.0], "High": [1.0, 1.0], "Low": [1.0, 1.0],
         "Close": [1.0, 1.0], "Volume": [1, 1]},
        index=idx,
    )


def test_get_yfin_data_online_normalizes_slash():
    """get_YFin_data_online passes the dash form to yf.Ticker."""
    ticker = MagicMock()
    ticker.history.return_value = _price_frame()
    with patch.object(y_finance.yf, "Ticker", return_value=ticker) as mk:
        y_finance.get_YFin_data_online("BTC/USD", "2026-04-01", "2026-05-01")
    assert mk.call_args.args[0] == "BTC-USD"


def test_stockstats_get_stock_stats_normalizes_slash(tmp_path):
    """StockstatsUtils.get_stock_stats downloads the dash form (price-history path)."""
    df = _price_frame().reset_index().rename(columns={"index": "Date"})
    # Force the download path (not the on-disk cache) via an empty temp cache dir.
    with patch.object(
        stockstats_utils, "get_config", return_value={"data_cache_dir": str(tmp_path)}
    ), patch.object(stockstats_utils.yf, "download", return_value=df) as mk:
        stockstats_utils.StockstatsUtils.get_stock_stats(
            "SOL/USD", "close_50_sma", "2026-05-01"
        )
    assert mk.call_args.args[0] == "SOL-USD"


def test_get_fundamentals_normalizes_slash():
    """get_fundamentals (yf.Ticker(...).info / quoteSummary path) uses the dash form."""
    ticker = MagicMock()
    ticker.info = {"longName": "x"}
    with patch.object(y_finance.yf, "Ticker", return_value=ticker) as mk:
        y_finance.get_fundamentals("ETH/USD")
    assert mk.call_args.args[0] == "ETH-USD"


def test_get_news_yfinance_normalizes_slash():
    """get_news_yfinance passes the dash form to yf.Ticker."""
    ticker = MagicMock()
    ticker.get_news.return_value = []
    with patch.object(yfinance_news.yf, "Ticker", return_value=ticker) as mk:
        yfinance_news.get_news_yfinance("DOGE/USD", "2026-04-01", "2026-05-01")
    assert mk.call_args.args[0] == "DOGE-USD"


def test_equity_symbol_unchanged():
    """A plain equity symbol (no slash) is passed through untouched."""
    ticker = MagicMock()
    ticker.history.return_value = _price_frame()
    with patch.object(y_finance.yf, "Ticker", return_value=ticker) as mk:
        y_finance.get_YFin_data_online("AAPL", "2026-04-01", "2026-05-01")
    assert mk.call_args.args[0] == "AAPL"
