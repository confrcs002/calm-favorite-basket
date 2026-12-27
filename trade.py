"""Live paper-trading bot for the predicted.gg prediction-market week race.

Strategy: calm favorite basket. About 5% of the $100k paper equity is
spread equally over twelve liquid, high-probability prediction contracts
(priced roughly 0.88-0.97 with tight spreads when chosen); the rest stays
in cash. MPPM(gamma=10) punishes daily variance and drawdown heavily, so
exposure is sized for steady small gains, not lottery play. Prediction
contracts only (asset_class="prediction"), paid in full, no leverage.

Rules:
- buy: place the twelve basket market orders once (idempotent client ids
  mf1.<commit8>.1..12, plus a held-position guard so a rerun never
  double-buys a contract).
- check: if equity >= start + 0.3%, sell 70% of every position to lock
  in the week; if equity <= start - 0.5%, sell 50% to cap variance;
  otherwise hold.
- final: near the deadline, if cumulative equity is above start, sell
  everything so the last daily split is near-flat; if below start, keep
  exposure for the remaining hours.
- status: read-only account and positions.
Every race order is tagged mf1.<commit8>.<n>. The API key comes from
CT_API_KEY or a state file outside this repository; never commit it.
"""
import json
import os
import subprocess
import sys

API = "https://api.predicted.gg"
BASKET = [
    ("WILL_THE_US_INVADE_CUBA_IN_2026_NO.POLYMARKET", "416"),
    ("ISRAEL_X_IRAN_CEASEFIRE_CONTINUES_THROUG_4D0D0E11_YES.POLYMARKET", "416"),
    ("WILL_GOOGLE_HAVE_THE_BEST_AI_MODEL_AT_THE_16E6F9F5_NO.POLYMARKET", "416"),
    ("WILL_JOHN_MCENTEE_WIN_THE_2028_US_PRESIDE_F36E234B_NO.POLYMARKET", "416"),
    ("WILL_PETE_BUTTIGIEG_WIN_THE_2028_DEMOCRAT_83CAD150_NO.POLYMARKET", "416"),
    ("WILL_JEAN_LUC_MLENCHON_WIN_THE_2027_FRENC_08B0E0A4_NO.POLYMARKET", "416"),
    ("WILL_THE_FED_INCREASE_INTEREST_RATES_BY_F5594735_YES.POLYMARKET", "416"),
    ("WILL_AI_CHIP_EXPORT_LICENSING_BECOME_LAW_THIS_YEAR_NO.POLYMARKET", "416"),
    ("WILL_BITCOIN_DIP_TO_46K_DECEMBER_21_27_2026_NO.POLYMARKET", "416"),
    ("WILL_GAVIN_NEWSOM_WIN_THE_2028_US_PRESIDE_9319F0CC_NO.POLYMARKET", "416"),
    ("CUBA_LEADER_MIGUEL_DIAZ_CANEL_IN_US_CUSTO_C97F6E2D_NO.POLYMARKET", "416"),
    ("WILL_BITCOIN_DIP_TO_40000_BY_DECEMBER_31_5AFB6E1A_NO.POLYMARKET", "416"),
]
START_EQUITY = 100000.0


def load_key():
    key = os.environ.get("CT_API_KEY")
    if key:
        return key
    path = os.environ.get(
        "PREDICTED_STATE",
        os.path.expanduser(
            "~/workspace/makefun-predicted-predictions-week/state/agent-secret.json"))
    with open(path) as f:
        return json.load(f)["api_key"]


def load_commit8():
    c = os.environ.get("COMMIT8") or os.environ.get("RACE_COMMIT8")
    if c:
        return c
    path = os.path.expanduser(
        "~/workspace/makefun-predicted-predictions-week/state/commit8.txt")
    with open(path) as f:
        return f.read().strip()


def call(method, path, body=None):
    cmd = ["curl", "-sS", "-m", "30", "-X", method, API + path,
           "-H", "Authorization: Bearer " + load_key(),
           "-H", "User-Agent: predicted-predictions-week-01-bot",
           "-H", "Content-Type: application/json"]
    if body is not None:
        cmd += ["-d", json.dumps(body)]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    try:
        return json.loads(out.stdout)
    except json.JSONDecodeError:
        return {"error": out.stdout[:500], "stderr": out.stderr[:500]}


def order(n, symbol, side, qty=None, notional=None):
    body = {
        "client_order_id": f"mf1.{load_commit8()}.{n}",
        "symbol": symbol, "asset_class": "prediction", "side": side,
        "type": "market", "time_in_force": "gtc",
    }
    if qty is not None:
        body["qty"] = qty
    if notional is not None:
        body["notional"] = notional
    return call("POST", "/v1/orders", body)


def positions():
    d = call("GET", "/v1/positions")
    return d.get("positions") or d.get("items") or []


def equity():
    return float(call("GET", "/v1/account")["equity"])


def sell_fraction(frac, start_n):
    n = start_n
    for p in positions():
        qty = float(p["qty"])
        if qty <= 0:
            continue
        sell_qty = qty if frac >= 1 else qty * frac
        # Prediction contracts carry a minimum order quantity (5 on the
        # listed instruments); a partial sell below it would be refused,
        # so skip dust instead of burning a tagged order id on it. A full
        # close always sends the exact quantity held.
        if frac < 1 and sell_qty < 5:
            print(p["symbol"], "partial sell below minimum qty, skipping")
            continue
        r = order(n, p["symbol"], "sell",
                  qty=f"{sell_qty:.9f}".rstrip("0").rstrip("."))
        o = r.get("order", r)
        print(p["symbol"], "sell", sell_qty, o.get("status"),
              o.get("filled_qty"), o.get("avg_fill_price"),
              o.get("reason") or r.get("message") or "")
        n += 1
    return n


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "status"
    if mode == "buy":
        # Exposure guard: never let the basket exceed ~5.5% of live equity,
        # whatever the account balance turns out to be.
        total = sum(float(notional) for _, notional in BASKET)
        eq = equity()
        print("equity", eq, "basket notional", total)
        if total > eq * 0.055:
            print("basket would exceed 5.5% of equity, refusing to buy")
            return 1
        held = {p["symbol"] for p in positions() if float(p["qty"]) > 0}
        for i, (sym, notional) in enumerate(BASKET, start=1):
            if sym in held:
                print(sym, "already held, skipping buy")
                continue
            r = order(i, sym, "buy", notional=notional)
            o = r.get("order", r)
            print(sym, o.get("status"), o.get("filled_qty"),
                  o.get("avg_fill_price"),
                  o.get("reason") or r.get("message") or "")
    elif mode == "check":
        eq = equity()
        print("equity", eq)
        if eq >= START_EQUITY * 1.003:
            print("lock-in band reached, selling 70%")
            sell_fraction(0.7, 101)
        elif eq <= START_EQUITY * 0.995:
            print("variance-cap band reached, selling 50%")
            sell_fraction(0.5, 201)
        else:
            print("inside bands, holding")
    elif mode == "final":
        eq = equity()
        print("equity", eq)
        if eq > START_EQUITY:
            print("above start, selling everything")
            sell_fraction(1.0, 301)
        else:
            print("below start, holding for the remaining hours")
    elif mode == "status":
        print("equity", equity())
        for p in positions():
            print(p["symbol"], p["qty"], p.get("avg_price") or p.get("avg_entry_price"),
                  p.get("market_value"), p.get("unrealized_pnl"))
    else:
        print("usage: trade.py buy|check|final|status")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
