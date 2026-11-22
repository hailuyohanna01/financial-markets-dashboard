
# Financial Markets Intelligence Dashboard

An interactive financial analytics application built with Python and Streamlit to explore historical market performance, investment risk, and stock-versus-benchmark comparisons.

## Live Application

[Launch the Financial Markets Dashboard](https://financial-markets-dashboard-fkeywh5rvo7v6uvfink2po.streamlit.app/)

## Features

- **Market Data:** Retrieve historical stock and ETF prices using Yahoo Finance.
- **Performance Analytics:** Calculate total return and annualized volatility.
- **Technical Analysis:** Visualize 20-day and 50-day moving averages.
- **Benchmark Comparison:** Compare normalized stock performance against SPY, QQQ, DIA, or IWM.
- **Risk Analytics:** Evaluate Sharpe ratio, maximum drawdown, and historical 95% Value at Risk.
- **Interactive Visualization:** Explore market trends through Plotly charts and Streamlit controls.

## Technologies

Python, Streamlit, Pandas, NumPy, Plotly, yfinance, GitHub

## Financial Methodology

### Total Return
Total Return = (Ending Price / Starting Price) - 1

### Annualized Volatility
Annualized Volatility = Standard Deviation of Daily Returns × sqrt(252)

### Sharpe Ratio
Sharpe Ratio = Annualized Excess Return / Annualized Volatility

Assumes a 0% annual risk-free rate.

### Maximum Drawdown
Maximum Drawdown = Minimum(Price / Running Maximum Price - 1)

### Historical Value at Risk
Historical daily 95% VaR is estimated using the 5th percentile of observed daily returns.

## Running Locally

Install dependencies:

    pip install -r requirements.txt

Launch the application:

    streamlit run app.py

## Limitations

- Historical performance does not guarantee future results.
- Market data availability depends on Yahoo Finance.
- Historical VaR does not describe the severity of losses beyond the estimated threshold.
- The dashboard is intended for educational and analytical purposes, not investment advice.
