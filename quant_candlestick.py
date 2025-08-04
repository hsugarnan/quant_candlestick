import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
import numpy as np
import datetime as dt

ticker = 'AAPL'
start = '2023-01-01'
end = dt.date.today().isoformat()
data = yf.download(ticker, start=start, end=end)

data['SMA_20'] = data['Close'].rolling(window=20).mean()
data['SMA_50'] = data['Close'].rolling(window=50).mean()
data['Signal'] = np.where(data['SMA_20'] > data['SMA_50'], 1, 0)
data['Position'] = data['Signal'].diff()

buy = data[data['Position'] == 1]
sell = data[data['Position'] == -1]

fig = go.Figure()

fig.add_trace(go.Candlestick(
    x=data.index,
    open=data['Open'], high=data['High'],
    low=data['Low'], close=data['Close'],
    name='Candlestick',
    increasing_line_color='green',
    decreasing_line_color='red',
    showlegend=False
))

fig.add_trace(go.Scatter(x=data.index, y=data['SMA_20'], mode='lines', name='SMA 20', line=dict(color='orange', width=2)))
fig.add_trace(go.Scatter(x=data.index, y=data['SMA_50'], mode='lines', name='SMA 50', line=dict(color='cyan', width=2)))

fig.add_trace(go.Scatter(x=buy.index, y=buy['Close'], mode='markers', name='Buy', marker=dict(symbol='circle', color='lime', size=10)))
fig.add_trace(go.Scatter(x=sell.index, y=sell['Close'], mode='markers', name='Sell', marker=dict(symbol='x', color='magenta', size=10)))

fig.update_layout(
    title=f'{ticker} SMA Crossover Strategy (Candlestick)',
    xaxis_title='Date', yaxis_title='Price (USD)',
    template='plotly_dark',
    xaxis_rangeslider_visible=False,
    height=700, width=1200
)

fig.show()
