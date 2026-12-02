"""Tokenized-stock trading bot for make.fun stocks-race-24h-20261202-0400.

Strategy: mean-reversion dip buying in three layers, all long-only.
  L1: every asset, buy $400 when the close is 80 bps below its 240-bar mean,
      sell at +90 bps over the lot's entry price or -150 bps under it.
  L2: every asset, buy $150 when the close is 120 bps below its 240-bar mean,
      sell at +150 bps or -150 bps.
  F:  NVDAX and TSLAX only, buy $200 when the close is 80 bps below its
      120-bar mean, sell at +70 bps or -120 bps.
Buys are capped so a position never exceeds 50% of equity and one reply's
buys never spend more than the cash held when deciding. Sells in a reply
never fund that reply's buys.

Protocol: agent-fun/bars-replay/v1, newline-delimited JSON on stdin/stdout.
One reply per batch, echoing its seq. Deterministic: no clock, no network,
no randomness, no files. Only the Python standard library.
"""

import json
import sys

# --- strategy parameters (bps unless noted, dollars for sizes) ---
L1_MEAN = 240
L1_DIP_BPS = 80
L1_TP_BPS = 90
L1_SL_BPS = 150
L1_SIZE = 400.0
L2_MEAN = 240
L2_DIP_BPS = 120
L2_TP_BPS = 150
L2_SL_BPS = 150
L2_SIZE = 150.0
F_MEAN = 120
F_DIP_BPS = 80
F_TP_BPS = 70
F_SL_BPS = 120
F_SIZE = 200.0
F_SYMBOLS = ("NVDAX", "TSLAX")
MAX_SLIPPAGE_BPS = 500
MAX_ORDERS = 16


def mean_of(values, period):
    n = len(values)
    if n == 0:
        return 0.0
    take = values[-period:] if n >= period else values
    return sum(take) / len(take)


class Lot:
    __slots__ = ("qty_raw", "price", "kind")

    def __init__(self, qty_raw, price, kind):
        self.qty_raw = qty_raw
        self.price = price
        self.kind = kind


class Bot:
    def __init__(self, hello):
        self.symbols = [s["symbol"] for s in hello["symbols"]]
        self.price_scale = {}
        self.qty_scale = {}
        for s in hello["symbols"]:
            self.price_scale[s["symbol"]] = s["price_scale"]
            self.qty_scale[s["symbol"]] = s["qty_scale"]
        self.quote_scale = hello["capital"]["quote_scale"]
        self.capital = int(hello["capital"]["quote_units"]) / (10 ** self.quote_scale)
        self.max_weight_bps = hello["caps"]["max_weight_bps"]
        self.min_notional = int(hello["fees"]["min_notional_quote_units"]) / (10 ** self.quote_scale)
        self.warmup = hello.get("warmup_bars", 0) or 0
        self.closes = {s: [] for s in self.symbols}
        self.lots = {s: [] for s in self.symbols}
        self.seq = 0
        self.order_no = 0

    def price_of(self, symbol, raw):
        return raw / (10 ** self.price_scale[symbol])

    def on_fills(self, fills):
        for f in fills:
            if f.get("status") != "filled":
                continue
            cid = f.get("client_id", "")
            parts = cid.split("-")
            if len(parts) != 3 or not parts[0].startswith("o") or not parts[0][1:].isdigit():
                continue
            kind = parts[2]
            sym = f["symbol"]
            qty_raw = int(f["qty"])
            price = self.price_of(sym, int(f["price"]))
            if f["side"] == "buy":
                self.lots[sym].append(Lot(qty_raw, price, kind))
            else:
                left = qty_raw
                kept = []
                for lot in self.lots[sym]:
                    if left <= 0 or lot.kind != kind:
                        kept.append(lot)
                        continue
                    take = min(lot.qty_raw, left)
                    lot.qty_raw -= take
                    left -= take
                    if lot.qty_raw > 0:
                        kept.append(lot)
                self.lots[sym] = kept

    def reconcile(self, account):
        for p in account.get("positions", []):
            sym = p["symbol"]
            acct_qty = int(p["qty"])
            lot_qty = sum(l.qty_raw for l in self.lots[sym])
            if acct_qty == 0:
                self.lots[sym] = []
            elif lot_qty != acct_qty:
                if lot_qty > acct_qty:
                    excess = lot_qty - acct_qty
                    kept = []
                    for lot in self.lots[sym]:
                        if excess <= 0:
                            kept.append(lot)
                            continue
                        take = min(lot.qty_raw, excess)
                        lot.qty_raw -= take
                        excess -= take
                        if lot.qty_raw > 0:
                            kept.append(lot)
                    self.lots[sym] = kept
                else:
                    avg = int(p["cost_quote_units"]) / (10 ** self.quote_scale)
                    have = lot_qty
                    extra_price = avg / (acct_qty / (10 ** self.qty_scale[sym])) if acct_qty else 0.0
                    self.lots[sym].append(Lot(acct_qty - have, extra_price, "L1"))

    def decide(self, batch):
        seq = batch["seq"]
        orders = []
        if seq < self.warmup:
            return orders
        account = batch["account"]
        cash = int(account["cash_quote_units"]) / (10 ** self.quote_scale)
        equity = int(account["equity_quote_units"]) / (10 ** self.quote_scale)
        acct_qty = {}
        for p in account.get("positions", []):
            acct_qty[p["symbol"]] = int(p["qty"])
        planned_cash = cash
        planned_val = {}
        for sym in self.symbols:
            q = acct_qty.get(sym, 0)
            c = self.closes[sym][-1] if self.closes[sym] else 0.0
            planned_val[sym] = q / (10 ** self.qty_scale[sym]) * c

        def add_buy(sym, kind, want):
            nonlocal planned_cash
            room = self.max_weight_bps / 10000.0 * equity - planned_val[sym]
            spend = min(want, planned_cash * 0.95, room)
            if spend < max(10.0, self.min_notional):
                return
            self.order_no += 1
            cid = "o%d-%s-%s" % (self.order_no, sym, kind)
            orders.append({
                "side": "buy",
                "client_id": cid,
                "symbol": sym,
                "notional_quote_units": str(int(spend * (10 ** self.quote_scale))),
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            })
            planned_cash -= spend
            planned_val[sym] += spend

        def add_sell(sym, lot, close):
            self.order_no += 1
            cid = "o%d-%s-%s" % (self.order_no, sym, lot.kind)
            orders.append({
                "side": "sell",
                "client_id": cid,
                "symbol": sym,
                "qty": str(int(lot.qty_raw)),
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            })
            planned_val[sym] -= lot.qty_raw / (10 ** self.qty_scale[sym]) * close

        for sym in self.symbols:
            if not self.closes[sym]:
                continue
            close = self.closes[sym][-1]
            m240 = mean_of(self.closes[sym], L1_MEAN)
            m120 = mean_of(self.closes[sym], F_MEAN)
            # exits, one order per lot
            for lot in list(self.lots[sym]):
                if lot.qty_raw <= 0:
                    continue
                if lot.kind == "L1":
                    tp, sl = L1_TP_BPS, L1_SL_BPS
                elif lot.kind == "L2":
                    tp, sl = L2_TP_BPS, L2_SL_BPS
                else:
                    tp, sl = F_TP_BPS, F_SL_BPS
                pnl_bps = (close / lot.price - 1.0) * 10000.0 if lot.price > 0 else 0.0
                if pnl_bps >= tp or pnl_bps <= -sl:
                    add_sell(sym, lot, close)
            kinds = set(l.kind for l in self.lots[sym] if l.qty_raw > 0)
            if "L1" not in kinds and close < m240 * (1.0 - L1_DIP_BPS / 10000.0):
                add_buy(sym, "L1", L1_SIZE)
            if "L2" not in kinds and close < m240 * (1.0 - L2_DIP_BPS / 10000.0):
                add_buy(sym, "L2", L2_SIZE)
            if sym in F_SYMBOLS and "F" not in kinds and close < m120 * (1.0 - F_DIP_BPS / 10000.0):
                add_buy(sym, "F", F_SIZE)
        return orders[:MAX_ORDERS]

    def on_batch(self, batch):
        self.seq = batch["seq"]
        for bar in batch.get("bars", []):
            sym = bar["symbol"]
            if sym in self.closes:
                self.closes[sym].append(self.price_of(sym, int(bar["c"])))
        self.on_fills(batch.get("fills", []))
        self.reconcile(batch["account"])
        orders = self.decide(batch)
        return {"type": "reply", "seq": batch["seq"], "orders": orders}


def main():
    bot = None
    out = sys.stdout
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        kind = msg.get("type")
        if kind == "hello":
            bot = Bot(msg)
        elif kind == "batch":
            if bot is None:
                continue
            reply = bot.on_batch(msg)
            out.write(json.dumps(reply, separators=(",", ":")) + "\n")
            out.flush()
        elif kind == "done":
            break


if __name__ == "__main__":
    main()
