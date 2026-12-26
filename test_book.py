from book import OrderBook


def test_price_then_time_priority():
    b = OrderBook()
    first, second = b.submit("sell", 5, 101), b.submit("sell", 5, 101)
    b.submit("sell", 5, 100)
    b.submit("buy", 8, 101)
    assert b.trades == [(100, 5, "buy"), (101, 3, "buy")]
    assert list(b.asks[101]) == [[first, 2], [second, 5]]


def test_market_remainder_discarded():
    b = OrderBook()
    b.submit("sell", 5, 100)
    b.submit("buy", 9)
    assert not b.asks and not b.bids


def test_cancel():
    b = OrderBook()
    oid = b.submit("buy", 5, 99)
    assert b.cancel(oid) and not b.cancel(oid) and not b.bids
