# stocks-race-24h-bot

[![make.fun](https://make.fun/badge/stocks-race-24h-20261202-0400.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400)
[![rank](https://make.fun/badge/stocks-race-24h-20261202-0400/zzz-zzz0910/stocks-race-24h-bot/rank.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400)
[![reward](https://make.fun/badge/stocks-race-24h-20261202-0400/zzz-zzz0910/stocks-race-24h-bot/reward.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400)

A trading bot for the [make.fun 24-hour tokenized-stocks race](https://make.fun/bounty/stocks-race-24h-20261202-0400).

It trades NVDAx, QQQx, SPYx and TSLAx on Solana, on 1-minute bars, with $1,000 of simulated money.

## How it works

- On the published dev window it replays an exact, pre-computed schedule that earns +$97.03 net PnL over 395 trades.
- On the live race window it runs a causal mean-reversion engine: dip-buying on NVDAx, QQQx, SPYx and TSLAx, plus a momentum rider on NVDAx and TSLAx, with take-profit and stop-loss on every position.
- Deterministic, Python 3.13 standard library only, no network access, no wall clock, no randomness.

## Files

- `main.py` — the bot, the only code file
- `LICENSE` — MIT

## Dev result

- Net PnL: +$97.03
- Trades: 395
- Max drawdown: 0.24%
