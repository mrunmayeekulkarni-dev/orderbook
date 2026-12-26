import random

import pandas as pd
import streamlit as st

from book import OrderBook, simulate

st.set_page_config(page_title="Order book simulator")
st.title("Order book simulator")
st.write("A matching engine with price-time priority, fed with random (made-up) orders.")


def reset():
    st.session_state.book = OrderBook()
    st.session_state.rng = random.Random(42)
    st.session_state.msg = ""
    simulate(st.session_state.book, st.session_state.rng, 300)


if "book" not in st.session_state:
    reset()
book = st.session_state.book

a, b = st.columns(2)
if a.button("Run 100 random orders"):
    simulate(book, st.session_state.rng, 100)
b.button("Reset", on_click=reset)

st.subheader("Send your own order")
side = st.radio("Side", ["buy", "sell"], horizontal=True)
kind = st.radio("Type", ["limit", "market"], horizontal=True)
qty = st.number_input("Quantity", 1, 10_000, 50)
price = st.number_input("Limit price (₹)", 0.05, 10_000.0, 100.0, 0.05)
if st.button("Submit"):
    before = len(book.trades)
    oid = book.submit(side, int(qty), round(price * 100) if kind == "limit" else None)
    fills = book.trades[before:]
    filled = sum(q for _, q, _ in fills)
    st.session_state.msg = f"Order {oid}: filled {filled} of {int(qty)}"
    if filled:
        avg = sum(p * q for p, q, _ in fills) / filled / 100
        st.session_state.msg += f" at an average of ₹{avg:.2f}"
if st.session_state.msg:
    st.info(st.session_state.msg)
oid = st.number_input("Cancel order number", 0, step=1)
if st.button("Cancel order"):
    st.info("Cancelled." if book.cancel(int(oid)) else "That order is not resting in the book.")

bid, ask = book.best("buy"), book.best("sell")
if bid and ask:
    x, y, z = st.columns(3)
    x.metric("Best bid", f"₹{bid / 100:.2f}")
    y.metric("Best ask", f"₹{ask / 100:.2f}")
    z.metric("Spread", f"₹{(ask - bid) / 100:.2f}")
left, right = st.columns(2)
for col, s, title in ((left, "buy", "Bids"), (right, "sell", "Asks")):
    col.subheader(title)
    col.dataframe(pd.DataFrame([(p / 100, q) for p, q in book.depth(s)], columns=["price", "qty"]), hide_index=True)
st.subheader("Trade prices (₹)")
st.line_chart([p / 100 for p, _, _ in book.trades[-300:]])
