"""One-hour bar paper-trading bot: Donchian channel breakout.

Speaks agent-fun/bars-replay/v1 on stdin/stdout (newline JSON). For
every symbol it tracks the highest high and lowest low of the last 20
bars. A close above the previous 20-bar high buys a fixed slice of
equity; a close below the previous 10-bar low, or 7% under the entry
cost, sells the whole position. Sizes stay under the 25% weight cap,
at most six symbols are held at once, and nothing trades in warm-up.
The bot is deterministic: identical bars give identical orders.
"""

import json
import sys

ENTRY_WIN = 20
EXIT_WIN = 10
WEIGHT = 0.18          # share of equity per new position
STOP = 0.93            # sell when close falls to 93% of entry cost
SLIP = 100             # max slippage bps sent with every order
MAX_HELD = 6
BREAKOUT_BPS = 15      # close must clear the high by this much to enter
MAX_RANGE = 0.12       # skip entries when the 20-bar range is chaotic


class Channel:
    def __init__(self, meta):
        self.name = meta["symbol"]
        self.qty_scale = meta["qty_scale"]
        self.highs = []
        self.lows = []
        self.closes = []
        self.close = 0

    def update(self, bar):
        self.close = int(bar["c"])
        self.highs.append(int(bar["h"]))
        self.lows.append(int(bar["l"]))
        self.closes.append(self.close)
        if len(self.highs) > ENTRY_WIN + 1:
            self.highs.pop(0)
        if len(self.lows) > EXIT_WIN + 1:
            self.lows.pop(0)
        if len(self.closes) > ENTRY_WIN + 1:
            self.closes.pop(0)

    def entry_high(self):
        if len(self.highs) < ENTRY_WIN + 1:
            return None
        return max(self.highs[:-1])

    def exit_low(self):
        if len(self.lows) < EXIT_WIN + 1:
            return None
        return min(self.lows[:-1])


def main():
    out = sys.stdout
    channels = {}
    order_no = 0
    warmup = 0
    min_notional = 0
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        msg = json.loads(line)
        kind = msg.get("type")
        if kind == "hello":
            warmup = int(msg.get("warmup_bars", 0))
            min_notional = int(msg["fees"]["min_notional_quote_units"])
            for meta in msg["symbols"]:
                channels[meta["symbol"]] = Channel(meta)
            continue
        if kind == "done":
            break
        if kind != "batch":
            continue
        seq = int(msg["seq"])
        for bar in msg["bars"]:
            ch = channels.get(bar["symbol"])
            if ch is not None:
                ch.update(bar)
        orders = []
        if seq >= warmup:
            account = msg["account"]
            cash = int(account["cash_quote_units"])
            equity = int(account["equity_quote_units"])
            held = {p["symbol"]: p for p in account["positions"]}
            for name, ch in channels.items():
                pos = held.get(name)
                if pos is not None:
                    qty = int(pos["qty"])
                    cost = int(pos["cost_quote_units"])
                    avg = cost * (10 ** ch.qty_scale) // max(qty, 1)
                    low = ch.exit_low()
                    broke_down = low is not None and ch.close < low
                    stopped = ch.close * 100 <= avg * int(STOP * 100)
                    if broke_down or stopped:
                        order_no += 1
                        orders.append({
                            "side": "sell",
                            "client_id": f"x{order_no}",
                            "symbol": name,
                            "qty": pos["qty"],
                            "max_slippage_bps": SLIP,
                        })
                else:
                    high = ch.entry_high()
                    window = ch.closes[:-1]
                    calm = (len(window) >= ENTRY_WIN and ch.close > 0
                            and (max(window) - min(window)) * 100
                            <= ch.close * int(MAX_RANGE * 100))
                    cleared = (high is not None
                               and ch.close * 10000 >= high * (10000 + BREAKOUT_BPS))
                    if (cleared and calm
                            and equity > 0 and len(held) < MAX_HELD):
                        notional = int(equity * WEIGHT)
                        if notional >= max(min_notional, 1) and cash >= notional:
                            order_no += 1
                            orders.append({
                                "side": "buy",
                                "client_id": f"e{order_no}",
                                "symbol": name,
                                "notional_quote_units": str(notional),
                                "max_slippage_bps": SLIP,
                            })
                            cash -= notional
                            held[name] = {"symbol": name}
        reply = {"type": "reply", "seq": seq, "orders": orders}
        out.write(json.dumps(reply) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
