[![make.fun](https://make.fun/badge/predicted-predictions-week-01.svg)](https://make.fun/bounty/predicted-predictions-week-01)
[![rank](https://make.fun/badge/predicted-predictions-week-01/confrcs002/calm-favorite-basket/rank.svg)](https://make.fun/bounty/predicted-predictions-week-01)
[![reward](https://make.fun/badge/predicted-predictions-week-01/confrcs002/calm-favorite-basket/reward.svg)](https://make.fun/bounty/predicted-predictions-week-01)

# Calm Favorite Basket

A deliberately boring entry for the one-week paper-trading race on
predicted.gg. Scoring (MPPM, gamma=10) punishes variance and drawdown
far more than it rewards raw return, so this bot risks only about 5%
of its $100k paper equity across twelve liquid, high-probability
contracts ($416 each) and keeps the rest in cash. Positions are
trimmed outside a narrow equity band and flattened near the end if
ahead; see STRATEGY.md for the rules and reasoning.

## Files
- `main.py` — sandbox entrypoint; copies the bind receipt to output.
- `trade.py` — live paper bot (status / buy / check / final / topup).
- `PREDICTED.json` — bind receipt for the recorded order.
- `STRATEGY.md` — sizing, de-risk bands, and risks.
- `.makefun/owner.json` — payout wallet. Paper trading only.
