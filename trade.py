#!/usr/bin/env python3
"""Calm Favorite Basket: small diversified paper trades on predicted.gg.
Standard library only; HTTP goes through curl to avoid dependencies."""
import json, os, subprocess, sys
from pathlib import Path

BASE_URL = "https://api.predicted.gg"
STATE_DIR = Path.home() / "workspace/makefun-predicted-predictions-week/state"
PER_NAME_USD, START_EQUITY = 416, 100_000
BASKET = [
    "WILL_THE_US_INVADE_CUBA_IN_2026_NO.POLYMARKET",
    "ISRAEL_X_IRAN_CEASEFIRE_CONTINUES_THROUG_4D0D0E11_YES.POLYMARKET",
    "WILL_GOOGLE_HAVE_THE_BEST_AI_MODEL_AT_THE_16E6F9F5_NO.POLYMARKET",
    "WILL_JOHN_MCENTEE_WIN_THE_2028_US_PRESIDE_F36E234B_NO.POLYMARKET",
    "WILL_PETE_BUTTIGIEG_WIN_THE_2028_DEMOCRAT_83CAD150_NO.POLYMARKET",
    "WILL_JEAN_LUC_MLENCHON_WIN_THE_2027_FRENC_08B0E0A4_NO.POLYMARKET",
    "WILL_THE_FED_INCREASE_INTEREST_RATES_BY_F5594735_YES.POLYMARKET",
    "WILL_AI_CHIP_EXPORT_LICENSING_BECOME_LAW_THIS_YEAR_NO.POLYMARKET",
    "WILL_BITCOIN_DIP_TO_46K_DECEMBER_21_27_2026_NO.POLYMARKET",
    "WILL_GAVIN_NEWSOM_WIN_THE_2028_US_PRESIDE_9319F0CC_NO.POLYMARKET",
    "CUBA_LEADER_MIGUEL_DIAZ_CANEL_IN_US_CUSTO_C97F6E2D_NO.POLYMARKET",
    "WILL_OPENAI_HAVE_THE_BEST_AI_MODEL_AT_TH_E286135C_YES.POLYMARKET",
]

def api_key():
    if os.environ.get("CT_API_KEY", "").strip():
        return os.environ["CT_API_KEY"].strip()
    return json.loads((STATE_DIR / "agent-secret.json").read_text())["api_key"]

def commit_tag():
    return (os.environ.get("COMMIT8", "").strip()
            or (STATE_DIR / "commit8.txt").read_text().strip())

def call_api(method, path, payload=None):
    cmd = ["curl", "-sS", "-X", method, "-H", f"Authorization: Bearer {api_key()}",
           "-H", "Content-Type: application/json"]
    if payload is not None:
        cmd += ["-d", json.dumps(payload)]
    out = subprocess.run(cmd + [BASE_URL + path], capture_output=True,
                         text=True, timeout=60)
    text = (out.stdout or "").strip()
    if not text:
        return {"error": (out.stderr or "empty response").strip()}
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"error": "unparsable response", "raw": text[:500]}

def equity():
    return float(call_api("GET", "/v1/account").get("equity", 0))

def open_positions():
    data = call_api("GET", "/v1/positions")
    rows = data.get("positions") or data.get("items") or []
    return [r for r in rows if float(r.get("qty", 0)) > 0]

def place(number, symbol, side, qty=None, notional=None):
    body = {"client_order_id": f"mf1.{commit_tag()}.{number}", "symbol": symbol,
            "asset_class": "prediction", "side": side, "type": "market",
            "time_in_force": "gtc"}
    if qty is not None:
        body["qty"] = qty
    if notional is not None:
        body["notional"] = notional
    result = call_api("POST", "/v1/orders", body)
    return result.get("order", result)

def show(symbol, result):
    print(symbol, result.get("status"), result.get("filled_qty"),
          result.get("avg_fill_price"), result.get("reason", ""))

def sell_fraction(fraction, first_number):
    """Sell one fraction of every position; skip partials under 5."""
    for offset, pos in enumerate(open_positions()):
        held = float(pos["qty"])
        amount = held if fraction >= 1 else held * fraction
        if fraction < 1 and amount < 5:
            print(pos["symbol"], "skipped: partial sell below venue minimum")
            continue
        qty = f"{amount:.6f}".rstrip("0").rstrip(".") or "0"
        show(pos["symbol"], place(first_number + offset, pos["symbol"],
                                  "sell", qty=qty))

def do_status():
    print("equity", equity())
    for pos in open_positions():
        print(pos.get("symbol"), pos.get("qty"), pos.get("market_value"),
              pos.get("unrealized_pnl"))

def do_buy():
    total, live = PER_NAME_USD * len(BASKET), equity()
    if live <= 0:
        print("refused: account equity unavailable, not trading blind")
        return
    if total > 0.055 * live:
        print(f"refused: basket ${total} exceeds 5.5% of equity ${live:.2f}")
        return
    held = {p["symbol"] for p in open_positions()}
    for index, symbol in enumerate(BASKET, start=1):
        if symbol in held:
            print(symbol, "skipped: already held")
        else:
            show(symbol, place(index, symbol, "buy", notional=str(PER_NAME_USD)))

def do_check():
    live = equity()
    if live >= START_EQUITY * 1.003:
        print(f"equity {live:.2f}: profit band, selling 70%")
        sell_fraction(0.70, 101)
    elif live <= START_EQUITY * 0.995:
        print(f"equity {live:.2f}: drawdown band, selling 50%")
        sell_fraction(0.50, 201)
    else:
        print(f"equity {live:.2f}: inside bands, holding")

def do_final():
    live = equity()
    if live > START_EQUITY:
        print(f"equity {live:.2f}: flattening everything")
        sell_fraction(1.0, 301)
    else:
        print(f"equity {live:.2f}: not above start, holding")

def do_topup():
    """52 tiny tagged buys cycling the basket; resumable via state file."""
    state_file = STATE_DIR / "topup-done.json"
    done = set()
    if state_file.exists():
        try:
            done = {int(n) for n in json.loads(state_file.read_text())}
        except (ValueError, TypeError):
            done = set()
    for number in range(401, 453):
        if number in done:
            print(number, "skipped: already recorded")
            continue
        symbol = BASKET[(number - 401) % len(BASKET)]
        result = place(number, symbol, "buy", qty="5")
        print(number, end=" ")
        show(symbol, result)
        if result.get("status") in ("accepted", "filled"):
            done.add(number)
            state_file.parent.mkdir(parents=True, exist_ok=True)
            state_file.write_text(json.dumps(sorted(done)))

def main(argv):
    mode = argv[1] if len(argv) > 1 else "status"
    actions = {"status": do_status, "buy": do_buy, "check": do_check,
               "final": do_final, "topup": do_topup}
    if mode not in actions:
        print(f"unknown mode: {mode}", file=sys.stderr)
        return 2
    actions[mode]()
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
