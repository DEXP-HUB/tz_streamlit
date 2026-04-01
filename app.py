import datetime as dt
from typing import Dict, List, Tuple

import pandas as pd
import streamlit as st
import yfinance as yf


DEFAULT_TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META"]
PERIOD_TO_DAYS = {
    "1 Month": 30,
    "3 Months": 90,
    "6 Months": 180,
    "1 Year": 365,
    "3 Years": 365 * 3,
    "5 Years": 365 * 5,
}


def load_prices(tickers: List[str], start_date: dt.date, end_date: dt.date) -> pd.DataFrame:
    """Download adjusted close prices for selected tickers and date range."""
    if not tickers:
        return pd.DataFrame()

    data = yf.download(
        tickers=tickers,
        start=start_date,
        end=end_date + dt.timedelta(days=1),
        auto_adjust=True,
        progress=False,
        group_by="ticker",
    )

    if data.empty:
        return pd.DataFrame()

    if len(tickers) == 1:
        ticker = tickers[0]
        close_data = data[["Close"]].rename(columns={"Close": ticker})
        return close_data.dropna(how="all")

    close_data = data.xs("Close", axis=1, level=1)
    return close_data.dropna(how="all")


def normalize_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Normalize each ticker series to compare performance from the same base."""
    valid = prices.dropna(how="all")
    if valid.empty:
        return valid

    first_values = valid.ffill().bfill().iloc[0]
    normalized = valid.divide(first_values, axis=1)
    return normalized.dropna(how="all")


def calculate_returns(normalized_prices: pd.DataFrame) -> Dict[str, float]:
    """Calculate total return in percent for each ticker in the period."""
    if normalized_prices.empty:
        return {}

    start = normalized_prices.ffill().iloc[0]
    end = normalized_prices.ffill().iloc[-1]
    returns = ((end / start) - 1.0) * 100.0
    return returns.dropna().to_dict()


def find_best_and_worst(returns: Dict[str, float]) -> Tuple[Tuple[str, float], Tuple[str, float]]:
    """Find ticker with the highest and lowest return values."""
    if not returns:
        return ("-", 0.0), ("-", 0.0)

    best = max(returns.items(), key=lambda x: x[1])
    worst = min(returns.items(), key=lambda x: x[1])
    return best, worst


def main() -> None:
    """Render Streamlit app for stock peer analysis."""
    st.set_page_config(page_title="Stock Peer Analysis", layout="wide")

    st.title("Stock peer analysis")
    st.caption("Easily compare stocks in a selected period.")

    col_controls, col_chart = st.columns([1, 3], gap="large")

    with col_controls:
        st.subheader("Stock tickers")
        selected_tickers = st.multiselect(
            "Choose one or more tickers",
            options=DEFAULT_TICKERS,
            default=["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"],
        )

        period_label = st.selectbox("Time horizon", list(PERIOD_TO_DAYS.keys()), index=1)
        days = PERIOD_TO_DAYS[period_label]
        end_date = dt.date.today()
        start_date = end_date - dt.timedelta(days=days)

        st.write(f"Period: **{start_date}** to **{end_date}**")

    if not selected_tickers:
        st.warning("Select at least one ticker to build the chart.")
        return

    prices = load_prices(selected_tickers, start_date, end_date)
    if prices.empty:
        st.error("No quotes were found for the selected period.")
        return

    normalized = normalize_prices(prices)
    returns = calculate_returns(normalized)
    best, worst = find_best_and_worst(returns)

    with col_chart:
        st.subheader("Normalized prices")
        st.line_chart(normalized)

    info_col_1, info_col_2 = st.columns(2)
    with info_col_1:
        st.metric("Best stock", best[0], f"{best[1]:+.2f}%")
    with info_col_2:
        st.metric("Worst stock", worst[0], f"{worst[1]:+.2f}%")

    st.dataframe(prices.tail(10), use_container_width=True)


if __name__ == "__main__":
    main()
