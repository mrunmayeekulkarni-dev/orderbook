# Order book simulator

A limit order book in Python: limit, market and cancel orders, matched by price, then time.
Trades fill at the resting order's price. Order flow is random, not a model of a real market.

Run: `streamlit run app.py`. Test: `pytest`.

Limitations: single instrument, no fees or latency, self-trades allowed, cancel scans one price level.

Built with AI help.
