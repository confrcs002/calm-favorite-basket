# Strategy — Calm Favorite Basket

## Idea

MPPM with gamma = 10 heavily penalizes daily variance and drawdown, and
paid places require a score above the zero-excess-return cash floor.
So this bot does not chase lottery contracts. It holds a small, equal-
weight basket of liquid favorites and keeps about 95% of the paper
balance in cash, aiming for a steady, small positive drift as the
favorites converge toward settlement.

## Basket selection (2026-12-27, live)

Open prediction instruments were listed from predicted.gg
(`GET /v1/instruments?asset_class=prediction&resolution_status=open`,
102 contracts) and priced from Polymarket's public order books
(gamma-api markets + clob books; predicted.gg serves no quotes).
Twelve contracts were picked with mid prices roughly 0.88–0.97,
spreads at most 0.013, high 24h volume, diversified topics, and
several resolving inside the race window:

| Contract | Question | Mid at pick | Spread | Ends |
|---|---|---|---|---|
| `WILL_THE_US_INVADE_CUBA_IN_2026_NO.POLYMARKET` | Will the U.S. invade Cuba in 2026? | 0.933 | 0.001 | 2027-01-01 |
| `ISRAEL_X_IRAN_CEASEFIRE_CONTINUES_THROUG_4D0D0E11_YES.POLYMARKET` | Israel x Iran ceasefire continues through December 31? | 0.925 | 0.010 | 2027-01-01 |
| `WILL_GOOGLE_HAVE_THE_BEST_AI_MODEL_AT_THE_16E6F9F5_NO.POLYMARKET` | Will Google have the best AI model at the end of December 2026? | 0.923 | 0.013 | 2027-01-01 |
| `WILL_JOHN_MCENTEE_WIN_THE_2028_US_PRESIDE_F36E234B_NO.POLYMARKET` | Will John McEntee win the 2028 US Presidential Election? | 0.960 | 0.001 | 2028-11-08 |
| `WILL_PETE_BUTTIGIEG_WIN_THE_2028_DEMOCRAT_83CAD150_NO.POLYMARKET` | Will Pete Buttigieg win the 2028 Democratic presidential nomination? | 0.929 | 0.001 | 2028-11-08 |
| `WILL_JEAN_LUC_MLENCHON_WIN_THE_2027_FRENC_08B0E0A4_NO.POLYMARKET` | Will Jean-Luc Mélenchon win the 2027 French presidential election? | 0.895 | 0.010 | 2027-04-19 |
| `WILL_THE_FED_INCREASE_INTEREST_RATES_BY_F5594735_YES.POLYMARKET` | Will the Fed increase interest rates by 25 bps after the January 2027 meeting? | 0.885 | 0.010 | 2027-01-28 |
| `WILL_AI_CHIP_EXPORT_LICENSING_BECOME_LAW_THIS_YEAR_NO.POLYMARKET` | Will AI-chip export licensing become law this year? | 0.884 | 0.012 | 2027-01-01 |
| `WILL_BITCOIN_DIP_TO_46K_DECEMBER_21_27_2026_NO.POLYMARKET` | Will Bitcoin dip to $46,000 December 21-27? | 0.968 | 0.002 | 2026-12-28 |
| `WILL_GAVIN_NEWSOM_WIN_THE_2028_US_PRESIDE_9319F0CC_NO.POLYMARKET` | Will Gavin Newsom win the 2028 US Presidential Election? | 0.935 | 0.001 | 2028-11-08 |
| `CUBA_LEADER_MIGUEL_DIAZ_CANEL_IN_US_CUSTO_C97F6E2D_NO.POLYMARKET` | Cuba leader Miguel Diaz-Canel in US custody by December 31? | 0.954 | 0.006 | 2027-01-01 |
| `WILL_BITCOIN_DIP_TO_40000_BY_DECEMBER_31_5AFB6E1A_NO.POLYMARKET` | Will Bitcoin dip to $40,000 by December 31, 2026? | 0.970 | 0.005 | 2027-01-01 |

## Sizing and risk rules

- About $416 notional per contract, about $4,992 total — roughly 5% of
  the $100k paper equity. The buy mode refuses to run if the basket
  would exceed 5.5% of live equity, and skips contracts already held,
  so a rerun never double-buys.
- Daily check: equity at or above start + 0.3% sells 70% of every
  position to lock in the week; equity at or below start − 0.5% sells
  50% to cap variance; otherwise hold.
- Final check near the deadline: above start, sell everything so the
  last daily split is near-flat; below start, keep exposure.
- Prediction contracts only, paid in full in cash, no leverage, no
  shorting. Every race order is tagged `mf1.<commit8>.<n>`.

## Honest limits

Favorites can still lose: one contract settling at 0 costs about
$416 (0.42% of equity), and several picks share themes (Cuba, Bitcoin
dip levels), so they are not fully independent. Prices can also drift
against the basket before settlement even when the favorite eventually
wins. The small total exposure is the main defense: the worst case is
bounded near 5% of equity, and the de-risk bands cut it further.
