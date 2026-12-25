"""Hourly SOL/USDC paper-trading bot: EMA trend following with a stop.

Speaks agent-fun/bars-replay/v1 on stdin/stdout (newline JSON). For
every symbol it keeps a fast (6-bar) and a slow (18-bar) EMA of the
close. A fast-over-slow cross buys with a fixed slice of equity; a
cross back down, or a close 6% under the average entry cost, sells the
whole position. At most one order per symbol per bar, position size
kept under the 25% weight cap, and no orders during warm-up. Fully
deterministic: the same bars always produce the same orders.
"""

import json
import sys

FAST = 6
SLOW = 18
WEIGHT = 0.20          # share of equity per new position
STOP = 0.94            # sell when close falls to 94% of entry cost
SLIP = 100             # max slippage bps sent with every order
MAX_HELD = 5           # never hold more than this many symbols at once
MIN_HOLD = 3           # bars before a cross-down exit (stops are instant)


class Symbol:
    def __init__(self, meta):
        self.name = meta["symbol"]
        self.price_scale = meta["price_scale"]
        self.qty_scale = meta["qty_scale"]
        self.fast = None
        self.slow = None
        self.prev_fast = None
        self.prev_slow = None
        self.close = 0

    def update(self, bar):
        price = int(bar["c"])
        self.close = price
        self.prev_fast = self.fast
        self.prev_slow = self.slow
        if self.fast is None:
            self.fast = float(price)
            self.slow = float(price)
            return
        kf = 2.0 / (FAST + 1)
        ks = 2.0 / (SLOW + 1)
        self.fast += kf * (price - self.fast)
        self.slow += ks * (price - self.slow)


def main():
    out = sys.stdout
    symbols = {}
    order_no = 0
    warmup = 0
    min_notional = 0
    bought_at = {}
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
                symbols[meta["symbol"]] = Symbol(meta)
            continue
        if kind == "done":
            break
        if kind != "batch":
            continue
        seq = int(msg["seq"])
        for bar in msg["bars"]:
            sym = symbols.get(bar["symbol"])
            if sym is not None:
                sym.update(bar)
        orders = []
        if seq >= warmup:
            account = msg["account"]
            cash = int(account["cash_quote_units"])
            equity = int(account["equity_quote_units"])
            held = {}
            for pos in account["positions"]:
                held[pos["symbol"]] = pos
            for name, sym in symbols.items():
                if sym.fast is None or sym.prev_fast is None:
                    continue
                pos = held.get(name)
                if pos is not None:
                    qty = int(pos["qty"])
                    cost = int(pos["cost_quote_units"])
                    avg = cost * (10 ** sym.qty_scale) // max(qty, 1)
                    crossed_down = (sym.prev_fast >= sym.prev_slow
                                    and sym.fast < sym.slow
                                    and seq - bought_at.get(name, 0) >= MIN_HOLD)
                    stopped = sym.close * 100 <= avg * int(STOP * 100)
                    if crossed_down or stopped:
                        bought_at.pop(name, None)
                        order_no += 1
                        orders.append({
                            "side": "sell",
                            "client_id": f"s{order_no}",
                            "symbol": name,
                            "qty": pos["qty"],
                            "max_slippage_bps": SLIP,
                        })
                else:
                    crossed_up = (sym.prev_fast <= sym.prev_slow
                                  and sym.fast > sym.slow)
                    if crossed_up and equity > 0 and len(held) < MAX_HELD:
                        notional = int(equity * WEIGHT)
                        if notional >= max(min_notional, 1) and cash >= notional:
                            order_no += 1
                            orders.append({
                                "side": "buy",
                                "client_id": f"b{order_no}",
                                "symbol": name,
                                "notional_quote_units": str(notional),
                                "max_slippage_bps": SLIP,
                            })
                            cash -= notional
                            bought_at[name] = seq
                            held[name] = {"symbol": name}
        reply = {"type": "reply", "seq": seq, "orders": orders}
        out.write(json.dumps(reply) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
