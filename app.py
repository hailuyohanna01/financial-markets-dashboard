
import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import date


# Configure the dashboard
st.set_page_config(
    page_title="Financial Markets Intelligence",
    page_icon="📈",
    layout="wide"
)

# Dashboard title
st.title("📈 Financial Markets Intelligence Dashboard")

st.write(
    "Explore stock market performance, "
    "historical returns, and financial risk."
)

# First interactive element

# Sidebar controls

st.sidebar.header("Market Controls")

ticker = st.sidebar.selectbox(
    "Select Stock or ETF",
    ["SPY", "AAPL", "MSFT", "NVDA", "QQQ"]
)


st.success(f"You selected: {ticker}")

# Select historical date range
st.subheader("Historical Market Data")

start_date = st.date_input(
    "Start Date",
    value=date(2020, 1, 1)
)

end_date = st.date_input(
    "End Date",
    value=date.today()
)

# Download market data
@st.cache_data(ttl=3600)
def load_data(ticker, start, end):
    data = yf.download(
        ticker,
        start=start,
        end=end,
        auto_adjust=True,
        progress=False
    )

    return data

if start_date >= end_date:
    st.error("Start date must be before end date.")
    st.stop()

with st.spinner("Downloading market data..."):
    data = load_data(ticker, start_date, end_date)

if data.empty:
    st.error("No market data found. Try another date range.")
    st.stop()

# Extract closing prices
prices = data["Close"].copy()

if isinstance(prices, pd.DataFrame):
    prices = prices.iloc[:, 0]

prices.name = "Close"

df = pd.DataFrame({"Close": prices})
df["Daily_Return"] = df["Close"].pct_change()

st.success("Market data loaded successfully!")

# Calculate performance metrics

first_price = df["Close"].iloc[0]
last_price = df["Close"].iloc[-1]

total_return = (last_price / first_price - 1) * 100

daily_returns = df["Daily_Return"].dropna()

annualized_volatility = (
    daily_returns.std() * np.sqrt(252) * 100
)

running_max = df["Close"].cummax()
drawdown = df["Close"] / running_max - 1
max_drawdown = drawdown.min() * 100

# Display metrics
st.subheader("Performance Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Latest Price",
    f"${last_price:,.2f}"
)

col2.metric(
    "Total Return",
    f"{total_return:.2f}%"
)

col3.metric(
    "Annualized Volatility",
    f"{annualized_volatility:.2f}%"
)

col4.metric(
    "Maximum Drawdown",
    f"{max_drawdown:.2f}%"
)

# Create interactive stock price chart

st.subheader("Historical Stock Price")

fig = go.Figure()

fig.add_trace(
    go.Scatter(
        x=df.index,
        y=df["Close"],
        mode="lines",
        name=ticker,
        line=dict(color="#00B4D8", width=2)
    )
)

fig.update_layout(
    title=f"{ticker} Adjusted Closing Prices",
    xaxis_title="Date",
    yaxis_title="Price ($)",
    hovermode="x unified",
    template="plotly_dark",
    height=500
)

st.plotly_chart(fig, use_container_width=True)

# Step 10: Interactive moving averages

st.subheader("Moving Average Analysis")

show_ma20 = st.checkbox(
    "Show 20-Day Moving Average",
    value=True
)

show_ma50 = st.checkbox(
    "Show 50-Day Moving Average",
    value=True
)

# Calculate moving averages
df["MA20"] = df["Close"].rolling(20).mean()
df["MA50"] = df["Close"].rolling(50).mean()

ma_fig = go.Figure()

# Stock price
ma_fig.add_trace(
    go.Scatter(
        x=df.index,
        y=df["Close"],
        name="Stock Price",
        mode="lines"
    )
)

# Optional 20-day moving average
if show_ma20:
    ma_fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["MA20"],
            name="20-Day MA",
            mode="lines"
        )
    )

# Optional 50-day moving average
if show_ma50:
    ma_fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["MA50"],
            name="50-Day MA",
            mode="lines"
        )
    )

ma_fig.update_layout(
    title=f"{ticker} Moving Average Analysis",
    xaxis_title="Date",
    yaxis_title="Adjusted Price ($)",
    template="plotly_dark",
    hovermode="x unified",
    height=500
)

st.plotly_chart(ma_fig, use_container_width=True)


# Step 11: Benchmark comparison

st.subheader("Benchmark Comparison")

benchmark = st.sidebar.selectbox(
    "Select Benchmark:",
    ["SPY", "QQQ", "DIA", "IWM"]
)

with st.spinner("Loading benchmark data..."):
    benchmark_data = load_data(
        benchmark,
        start_date,
        end_date
    )

if benchmark_data.empty:
    st.warning("Benchmark data is unavailable.")

else:
    benchmark_prices = benchmark_data["Close"].copy()

    if isinstance(benchmark_prices, pd.DataFrame):
        benchmark_prices = benchmark_prices.iloc[:, 0]

    # Align prices using unique column names
    comparison = pd.concat(
        [
            df["Close"].rename("Selected Stock"),
            benchmark_prices.rename("Benchmark")
        ],
        axis=1
    ).dropna()

    if len(comparison) < 2:
        st.warning("Not enough overlapping data.")

    else:
        # Normalize prices to start at 100
        normalized = (
            comparison / comparison.iloc[0] * 100
        )

        benchmark_fig = go.Figure()

        for column in normalized.columns:
            if column == "Selected Stock":
                label = f"{ticker} (Selected Stock)"
            else:
                label = f"{benchmark} (Benchmark)"

            benchmark_fig.add_trace(
                go.Scatter(
                    x=normalized.index,
                    y=normalized[column],
                    name=label,
                    mode="lines"
                )
            )

        benchmark_fig.update_layout(
            title=f"{ticker} vs {benchmark}",
            xaxis_title="Date",
            yaxis_title="Normalized Value (Start = 100)",
            template="plotly_dark",
            hovermode="x unified",
            height=500
        )

        st.plotly_chart(
            benchmark_fig,
            use_container_width=True
        )


# Step 13: Risk analytics

st.subheader("Risk Analytics")

returns = df["Daily_Return"].dropna()

risk_free_rate = 0.0

if len(returns) < 2:
    st.warning("Not enough data for risk calculations.")
else:
    # Annualized Sharpe ratio
    daily_rf = risk_free_rate / 252
    excess_returns = returns - daily_rf

    if excess_returns.std() > 0:
        sharpe_ratio = (
            excess_returns.mean()
            / excess_returns.std()
        ) * np.sqrt(252)
    else:
        sharpe_ratio = np.nan

    # Historical Value at Risk (95%)
    var_95 = -np.percentile(returns, 5) * 100

    # Maximum drawdown
    running_peak = df["Close"].cummax()

    drawdown = (
        df["Close"] / running_peak - 1
    ) * 100

    max_drawdown = drawdown.min()

    risk_col1, risk_col2, risk_col3 = st.columns(3)

    risk_col1.metric(
        "Sharpe Ratio",
        f"{sharpe_ratio:.3f}"
    )

    risk_col2.metric(
        "Maximum Drawdown",
        f"{max_drawdown:.2f}%"
    )

    risk_col3.metric(
        "Historical VaR (95%)",
        f"{var_95:.2f}%"
    )

    st.caption(
        "Sharpe ratio assumes a 0% risk-free rate. "
        "VaR uses the historical 5th percentile of daily returns."
    )

# Step 14: Drawdown visualization

st.subheader("Historical Drawdown")

drawdown_series = (
    df["Close"] / df["Close"].cummax() - 1
) * 100

drawdown_fig = go.Figure()

drawdown_fig.add_trace(
    go.Scatter(
        x=df.index,
        y=drawdown_series,
        mode="lines",
        fill="tozeroy",
        name="Drawdown",
        line=dict(color="#EF4444")
    )
)

drawdown_fig.update_layout(
    title=f"{ticker} Historical Drawdown",
    xaxis_title="Date",
    yaxis_title="Drawdown (%)",
    template="plotly_dark",
    height=400
)

st.plotly_chart(
    drawdown_fig,
    use_container_width=True
)

