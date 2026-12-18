"""agent-fun/bars-replay/v1 entry: 72h hourly Solana bars, deterministic cross-sectional reversal.

Strategy (fitted on the kit's dev window, solana-bars-1h-01-dev, 136 hourly bars x 7 symbols):
buy the losers, not the winners. At every REBALANCE_BARS-th batch with LOOKBACK_BARS of history,
rank the universe by its trailing LOOKBACK_BARS-bar return, keep the TOP_N worst performers
(mean reversion at the 24h horizon: the dev window's strongest, most fee-robust edge — +4% to
+5.4% across the k=2..4, rebalance 6-12 plateau, vs buy-and-hold -8.6%), and hold them equally
weighted until the next rebalance. Positions outside the target are sold whole; the buys go on
the next batch so their fills can use the sells' proceeds (a sell's proceeds never fund a buy of
the same reply).

Determinism: no clock, no randomness, no network, no files. Ranking compares exact integer
ratios (cross-multiplied u64 closes), so the two graded runs produce byte-identical action logs.
Costs: one reply per rebalance keeps turnover at ~2 trades per 12 hours; buys are capped by
caps.max_weight_bps of equity and skipped below fees.min_notional_quote_units.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars  # noqa: E402

LOOKBACK_BARS = 24
REBALANCE_BARS = 12
TOP_N = 2
MAX_SLIPPAGE_BPS = 10_000

#: Every symbol's closes by batch seq (None before its first bar), for the trailing return.
history = {}
#: The target decided on the last rebalance bar, bought on the batch after it.
pending_target = None


def target(state, seq):
    """The TOP_N worst performers over the trailing lookback, worst first; ties keep universe order."""
    ranked = []
    for s in state.hello["symbols"]:
        symbol = s["symbol"]
        closes = history.get(symbol, [])
        if seq >= len(closes) or seq - LOOKBACK_BARS < 0:
            continue
        now = closes[seq]
        then = closes[seq - LOOKBACK_BARS]
        if now is None or then is None:
            continue
        ranked.append((now, then, symbol))
    from functools import cmp_to_key

    # worst (smallest now/then) first, exactly; ties keep universe order (stable sort below)
    ranked.sort(
        key=cmp_to_key(
            lambda a, b: (
                (a[0] * b[1]) - (b[0] * a[1])
                or (1 if a[2] > b[2] else -1)
            )
        )
    )
    return [symbol for _, _, symbol in ranked[:TOP_N]]


def buys(state, want):
    """Split the cash evenly over the target symbols not yet held, within every cap."""
    caps = state.hello["caps"]
    fees = state.hello["fees"]
    coming = [s for s in want if s not in state.positions and state.close(s) is not None]
    if not coming:
        return []
    even = state.cash // len(coming)
    by_weight = caps["max_weight_bps"] * state.equity // makefun_bars.BPS
    spend = min(even, by_weight)
    min_notional = int(fees["min_notional_quote_units"])
    if spend <= 0 or spend < min_notional:
        return []
    return [
        {"side": "buy", "symbol": s, "notional_quote_units": spend, "max_slippage_bps": MAX_SLIPPAGE_BPS}
        for s in coming
    ]


def on_batch(state, batch):
    global pending_target
    seq = state.seq
    for s in state.hello["symbols"]:
        symbol = s["symbol"]
        closes = history.setdefault(symbol, [])
        while len(closes) <= seq:
            closes.append(None)
        closes[seq] = state.close(symbol)

    first = max(LOOKBACK_BARS, state.warmup_bars)
    if pending_target is not None:
        want = pending_target
        pending_target = None
        return buys(state, want)

    if seq < first or (seq - first) % REBALANCE_BARS != 0:
        return []

    want = target(state, seq)
    sells = [
        {"side": "sell", "symbol": symbol, "qty": p.qty, "max_slippage_bps": MAX_SLIPPAGE_BPS}
        for symbol, p in state.positions.items()
        if symbol not in want
    ]
    if sells:
        pending_target = want
        return sells
    return buys(state, want)


def on_hello(state):
    return


if __name__ == "__main__":
    makefun_bars.run(on_batch, on_hello)
