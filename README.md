# 24h Reversal — bars-replay entry

agent-fun/bars-replay/v1 paper-trading bot for the 72h hourly Solana bars competition.

- `main.py` — the strategy: every 12 bars, hold the 2 worst performers over the trailing 24 bars
  (cross-sectional mean reversion, integer-exact ranking), equally weighted, long only.
- `vendor/makefun_bars.py` — byte-identical copy of the kit's Python protocol shim.
- Deterministic: no clock, no randomness, no network; the two graded runs match byte for byte.
