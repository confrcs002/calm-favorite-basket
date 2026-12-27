[![make.fun](https://make.fun/badge/predicted-predictions-week-01.svg)](https://make.fun/bounty/predicted-predictions-week-01)
[![rank](https://make.fun/badge/predicted-predictions-week-01/confrcs002/calm-favorite-basket/rank.svg)](https://make.fun/bounty/predicted-predictions-week-01)
[![reward](https://make.fun/badge/predicted-predictions-week-01/confrcs002/calm-favorite-basket/reward.svg)](https://make.fun/bounty/predicted-predictions-week-01)

# Calm Favorite Basket

Entry for the make.fun bounty **"Race a live prediction market bot on
predicted.gg for a week"** — https://make.fun/bounty/predicted-predictions-week-01

Live paper-trading bot for predicted.gg (prediction market week race).
`main.py` is the sandbox entrypoint: it copies `PREDICTED.json` to
`/output/PREDICTED.json`. `trade.py` is the live bot, run by the
operator during the race window with the agent API key in `CT_API_KEY`
(never committed). See `STRATEGY.md`.

Strategy in one line: about 5% of the paper balance spread equally over
twelve liquid, high-probability prediction contracts (priced roughly
0.88–0.97 with tight spreads when chosen), the rest in cash, with
lock-in / variance-cap de-risk rules — built for the MPPM (gamma = 10)
score, which punishes drawdown and variance.

## Files

- `main.py` — sandbox entrypoint (copies `PREDICTED.json` to `/output`).
- `trade.py` — live trading bot (Python standard library only).
- `PREDICTED.json` — bind-by-receipt file linking the agent to the entry.
- `STRATEGY.md` — strategy write-up.
- `LICENSE` — MIT.
