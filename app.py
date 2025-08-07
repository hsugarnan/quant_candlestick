import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="QuantScript", layout="wide")

st.title("📈 QuantScript: SMA Strategy Visualiser")
st.markdown("Backtest a simple SMA crossover strategy using real market data.")

ticker = st.text_input("Enter stock ticker:", "AAPL")
start_date = st.date_input("Start date:", pd.to_datetime("2023-01-01"))
end_date = st.date_input("End date:", pd.to_datetime("today"))

if st.button("Run Backtest"):
    df = yf.download(ticker, start=start_date, end=end_date)
    df['SMA_20'] = df['Close'].rolling(window=20).mean()
    df['SMA_50'] = df['Close'].rolling(window=50).mean()
    df['Signal'] = np.where(df['SMA_20'] > df['SMA_50'], 1, 0)
    df['Position'] = df['Signal'].diff()
    df['Returns'] = df['Close'].pct_change()
    df['Strategy'] = df['Signal'].shift(1) * df['Returns']
    df.dropna(inplace=True)

    # Cumulative returns
    buy_hold = (df['Returns'] + 1).cumprod()
    strategy = (df['Strategy'] + 1).cumprod()

    st.subheader("📊 Cumulative Returns")
    st.metric("Buy & Hold Return", f"{(buy_hold.iloc[-1] - 1) * 100:.2f}%")
    st.metric("Strategy Return", f"{(strategy.iloc[-1] - 1) * 100:.2f}%")
    st.metric("Outperformance", f"{(strategy.iloc[-1] - buy_hold.iloc[-1]) * 100:.2f}%")

    # Chart
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index, y=df['Close'], name='Price', line=dict(color='royalblue')))
    fig.add_trace(go.Scatter(x=df.index, y=df['SMA_20'], name='SMA 20', line=dict(color='orange')))
    fig.add_trace(go.Scatter(x=df.index, y=df['SMA_50'], name='SMA 50', line=dict(color='cyan')))
    fig.add_trace(go.Scatter(
        x=df[df['Position'] == 1].index,
        y=df[df['Position'] == 1]['Close'],
        mode='markers', name='Buy Signal',
        marker=dict(symbol='triangle-up', size=10, color='lime')
    ))
    fig.add_trace(go.Scatter(
        x=df[df['Position'] == -1].index,
        y=df[df['Position'] == -1]['Close'],
        mode='markers', name='Sell Signal',
        marker=dict(symbol='x', size=10, color='red')
    ))
    fig.update_layout(template='plotly_dark', title=f"{ticker.upper()} SMA Crossover Strategy")
    st.plotly_chart(fig, use_container_width=True)
