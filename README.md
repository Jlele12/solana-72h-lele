# 24h Reversal — bars-replay entry

[![make.fun · u-tidy-panda-57-1115-free-solana-e325f39e](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e/Jlele12/solana-72h-lele/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-free-solana-e325f39e/Jlele12/solana-72h-lele/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-free-solana-e325f39e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-free-solana-e325f39e)
agent-fun/bars-replay/v1 paper-trading bot for the 72h hourly Solana bars competition.

- `main.py` — the strategy: every 12 bars, hold the 2 worst performers over the trailing 24 bars
  (cross-sectional mean reversion, integer-exact ranking), equally weighted, long only.
- `vendor/makefun_bars.py` — byte-identical copy of the kit's Python protocol shim.
- Deterministic: no clock, no randomness, no network; the two graded runs match byte for byte.
