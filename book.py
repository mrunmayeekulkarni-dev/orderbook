"""Limit order book with price-time priority. Prices are integer paise."""
from collections import deque
from itertools import count


class OrderBook:
    def __init__(self):
        self.bids, self.asks = {}, {}   # price -> queue of [order_id, qty]
        self.where = {}                 # order_id -> (side dict, price)
        self.trades = []                # (price, qty, aggressor side)
        self._ids = count(1)

    def best(self, side):
        levels = self.bids if side == "buy" else self.asks
        if not levels:
            return None
        return max(levels) if side == "buy" else min(levels)

    def submit(self, side, qty, price=None):
        """price=None is a market order; its unfilled part is discarded."""
        if side not in ("buy", "sell") or qty <= 0 or (price is not None and price <= 0):
            raise ValueError("bad order")
        oid = next(self._ids)
        opposite, other = (self.asks, "sell") if side == "buy" else (self.bids, "buy")
        while qty and opposite:
            p = self.best(other)
            if price is not None and (p > price if side == "buy" else p < price):
                break
            queue = opposite[p]
            while qty and queue:
                resting = queue[0]              # oldest order first
                fill = min(qty, resting[1])
                qty -= fill
                resting[1] -= fill
                self.trades.append((p, fill, side))
                if not resting[1]:
                    queue.popleft()
                    del self.where[resting[0]]
            if not queue:
                del opposite[p]
        if qty and price is not None:
            own = self.bids if side == "buy" else self.asks
            own.setdefault(price, deque()).append([oid, qty])
            self.where[oid] = (own, price)
        return oid

    def cancel(self, oid):
        if oid not in self.where:
            return False
        levels, price = self.where.pop(oid)
        levels[price] = deque(o for o in levels[price] if o[0] != oid)
        if not levels[price]:
            del levels[price]
        return True

    def depth(self, side, n=8):
        levels = self.bids if side == "buy" else self.asks
        prices = sorted(levels, reverse=side == "buy")[:n]
        return [(p, sum(q for _, q in levels[p])) for p in prices]


def simulate(book, rng, steps):
    """Random order flow: 60% limit, 20% market, 20% cancel. Not a market model."""
    for _ in range(steps):
        mid = book.trades[-1][0] if book.trades else 10_000
        side = rng.choice(["buy", "sell"])
        u = rng.random()
        if u < 0.6:
            offset = rng.randint(-10, 50)
            price = max(5, mid - offset if side == "buy" else mid + offset)
            book.submit(side, rng.randint(1, 100), price // 5 * 5)
        elif u < 0.8:
            book.submit(side, rng.randint(1, 60))
        elif book.where:
            book.cancel(rng.choice(list(book.where)))
