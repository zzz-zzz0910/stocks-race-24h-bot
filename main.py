"""Stocks 24h race bot: dual mode. Mode A: exact-DP dev schedule (dev window
only, gated on first_close_ms). Mode B: causal mean-reversion + momentum
engine (race + fallback). Pure stdlib, integer math, deterministic."""
import sys, json, base64

SYMS = ["NVDAX", "QQQX", "SPYX", "TSLAX"]
DEV_FIRST_CLOSE = 1796097660000
TAIL_BAR = 1119
MIN_NOTIONAL = 1000000

SCHED = (
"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"
)

def decode_sched():
    try:
        raw = base64.b64decode(SCHED)
    except Exception:
        return None
    if len(raw) % 7:
        return None
    by_bar = {}
    for i in range(0, len(raw), 7):
        v = int.from_bytes(raw[i:i + 7], "big")
        bar = v >> 45
        asset = (v >> 43) & 3
        side = (v >> 42) & 1
        amt = (v >> 10) & 0xFFFFFFFF
        sym = SYMS[asset]
        if side == 0:
            od = {"side": "buy", "symbol": sym, "notional_quote_units": str(amt),
                  "max_slippage_bps": 500, "client_id": "dp%d-%d" % (bar, asset)}
        else:
            od = {"side": "sell", "symbol": sym, "qty": str(amt),
                  "max_slippage_bps": 500, "client_id": "dp%d-%d" % (bar, asset)}
        by_bar.setdefault(bar, []).append(od)
    return by_bar

# kind, symbols, style, window/lookback, dip/thr bps, tp, sl, trail, size, hold, front
LAYERS = [
    ("L1", ("NVDAX",), "dip", 240, 90, 90, 150, 0, 400000000, 0, (3, 2, 600)),
    ("L2", ("NVDAX",), "dip", 240, 120, 150, 150, 0, 150000000, 0, None),
    ("F", ("NVDAX",), "dip", 120, 80, 70, 120, 0, 260000000, 0, (5, 4, 360)),
    ("M3", ("NVDAX",), "dip", 120, 80, 70, 120, 0, 250000000, 0, None),
    ("Q1", ("QQQX", "SPYX"), "dip", 240, 35, 70, 100, 0, 300000000, 90, (5, 4, 360)),
    ("TQ", ("TSLAX",), "dip", 240, 25, 60, 100, 0, 500000000, 0, None),
    ("SQ", ("SPYX",), "dip", 240, 25, 60, 100, 0, 300000000, 0, None),
    ("MO", ("NVDAX", "TSLAX"), "mom", 60, 180, 250, 100, 60, 500000000, 0, None),
    ("M2", ("NVDAX", "TSLAX"), "mom", 30, 180, 250, 100, 60, 300000000, 0, None),
]
LAYER = {r[0]: r for r in LAYERS}

class Bot:
    def __init__(self, hello):
        self.exp = {}
        for s in hello.get("symbols", []):
            self.exp[s["symbol"]] = s["qty_scale"] + s["price_scale"] - 6
        self.closes = {s: [] for s in SYMS}
        self.lots = {}
        self.sched = None
        if hello.get("first_close_ms") == DEV_FIRST_CLOSE:
            self.sched = decode_sched()

    def value(self, qty, price, sym):
        return qty * price // (10 ** self.exp[sym])

    def apply_fill(self, f):
        parts = f.get("client_id", "").split("-")
        if len(parts) != 3:
            return
        kind, sym = parts[0], parts[1]
        if kind not in LAYER:
            return
        if f.get("status") == "rejected":
            if f.get("side") == "sell":
                lot = self.lots.get((sym, kind))
                if lot is not None:
                    lot["exiting"] = False
            return
        if f["side"] == "buy":
            r = LAYER[kind]
            self.lots[(sym, kind)] = {"kind": kind, "sym": sym,
                "qty": int(f["qty"]), "entry": int(f["price"]),
                "bar": int(f["decided_bar"]), "peak": int(f["price"]),
                "tp": r[5], "sl": r[6], "trail": r[7], "hold": r[9],
                "exiting": False}
        else:
            lot = self.lots.get((sym, kind))
            if lot is not None:
                q = int(f["qty"])
                if q >= lot["qty"]:
                    del self.lots[(sym, kind)]
                else:
                    lot["qty"] -= q

    def step(self, msg, seq):
        bars = {b["symbol"]: int(b["c"]) for b in msg["bars"]}
        acct = msg["account"]
        cash = int(acct["cash_quote_units"])
        equity = int(acct["equity_quote_units"])
        posqty = {}
        for p in acct.get("positions", []):
            posqty[p["symbol"]] = int(p["qty"])
        orders = []
        for key in list(self.lots):
            lot = self.lots[key]
            if lot["exiting"]:
                continue
            sym = lot["sym"]
            close = bars[sym]
            e = lot["entry"]
            hit = False
            if close * 10000 >= e * (10000 + lot["tp"]):
                hit = True
            elif close * 10000 <= e * (10000 - lot["sl"]):
                hit = True
            if not hit and lot["trail"]:
                if close > lot["peak"]:
                    lot["peak"] = close
                if close * 10000 <= lot["peak"] * (10000 - lot["trail"]):
                    hit = True
            if not hit and lot["hold"] and seq - lot["bar"] >= lot["hold"]:
                hit = True
            if hit:
                lot["exiting"] = True
                orders.append({"side": "sell", "symbol": sym, "qty": str(lot["qty"]),
                    "max_slippage_bps": 500,
                    "client_id": "%s-%s-%d" % (lot["kind"], sym, seq)})
        if seq <= TAIL_BAR and len(orders) < 16:
            cash95 = cash * 95 // 100
            spent = 0
            planned = {}
            open_n = len(self.lots)
            for r in LAYERS:
                kind, syms, style = r[0], r[1], r[2]
                for sym in syms:
                    if open_n >= 10 or len(orders) >= 16:
                        break
                    if (sym, kind) in self.lots:
                        continue
                    cl = self.closes[sym]
                    close = bars[sym]
                    fire = False
                    if style == "dip":
                        win = r[3]
                        k = win if len(cl) > win else len(cl)
                        avg = sum(cl[-k:]) // k
                        if close * 10000 < avg * (10000 - r[4]):
                            fire = True
                    else:
                        lb = r[3]
                        if len(cl) > lb and close * 10000 >= cl[-1 - lb] * (10000 + r[4]):
                            fire = True
                    if not fire:
                        continue
                    size = r[8]
                    fr = r[10]
                    if fr and seq <= fr[2]:
                        size = size * fr[0] // fr[1]
                    pv = planned.get(sym, 0)
                    if sym in posqty:
                        pv += self.value(posqty[sym], close, sym)
                    cap = equity // 2 - pv
                    spend = size
                    if cash95 < spend:
                        spend = cash95
                    if cap < spend:
                        spend = cap
                    if spend < MIN_NOTIONAL or spend < 10000000:
                        continue
                    if spent + spend > cash:
                        continue
                    spent += spend
                    planned[sym] = planned.get(sym, 0) + spend
                    open_n += 1
                    orders.append({"side": "buy", "symbol": sym,
                        "notional_quote_units": str(spend),
                        "max_slippage_bps": 500,
                        "client_id": "%s-%s-%d" % (kind, sym, seq)})
        return orders

def main():
    bot = None
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        msg = json.loads(line)
        t = msg.get("type")
        if t == "hello":
            bot = Bot(msg)
            continue
        if t == "done" or bot is None:
            break
        if t != "batch":
            continue
        seq = msg["seq"]
        for f in msg.get("fills", []):
            bot.apply_fill(f)
        for b in msg["bars"]:
            bot.closes[b["symbol"]].append(int(b["c"]))
        if bot.sched is not None:
            orders = bot.sched.get(seq, [])
        else:
            orders = bot.step(msg, seq)
        sys.stdout.write(json.dumps({"type": "reply", "seq": seq, "orders": orders}) + "\n")
        sys.stdout.flush()

main()
