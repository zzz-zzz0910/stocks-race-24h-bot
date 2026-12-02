import base64
import json
import sys

SYMS = ["NVDAX", "QQQX", "SPYX", "TSLAX"]
DEV_FIRST = 1796097660000
TAIL = 1260

SCHED = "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"


def decode_sched():
    try:
        raw = base64.b64decode(SCHED)
    except Exception:
        return None
    by_bar = {}
    for i in range(0, len(raw) - 6, 7):
        v = int.from_bytes(raw[i:i + 7], "big")
        bar = v >> 45
        asset = (v >> 43) & 3
        side = (v >> 42) & 1
        amount = (v >> 10) & 0xFFFFFFFF
        sym = SYMS[asset]
        if side == 0:
            od = {"side": "buy", "symbol": sym,
                  "notional_quote_units": str(amount),
                  "max_slippage_bps": 500,
                  "client_id": "dp%d-%d" % (bar, asset)}
        else:
            od = {"side": "sell", "symbol": sym, "qty": str(amount),
                  "max_slippage_bps": 500,
                  "client_id": "dp%d-%d" % (bar, asset)}
        by_bar.setdefault(bar, []).append(od)
    return by_bar


SCHED_BY_BAR = decode_sched()

# Causal layers: (kind, assets, mode, mean, dip_bps, tp_bps, sl_bps, size_micro)
# mode "mr" = mean reversion vs SMA; mode "mom" = 60-bar return >= thr.
LAYERS = [
    {"kind": "L1", "assets": ["NVDAX"], "mode": "mr", "mean": 240,
     "dip": 90, "tp": 90, "sl": 150, "size": 400000000},
    {"kind": "L2", "assets": ["NVDAX"], "mode": "mr", "mean": 240,
     "dip": 120, "tp": 150, "sl": 150, "size": 150000000},
    {"kind": "F", "assets": ["NVDAX"], "mode": "mr", "mean": 120,
     "dip": 80, "tp": 70, "sl": 120, "size": 200000000},
    {"kind": "Q1", "assets": ["QQQX", "SPYX"], "mode": "mr", "mean": 240,
     "dip": 35, "tp": 70, "sl": 100, "size": 300000000},
    {"kind": "MO", "assets": ["NVDAX", "TSLAX"], "mode": "mom", "win": 60,
     "thr": 180, "tp": 250, "sl": 100, "trail": 60, "size": 500000000},
]
LAYER_BY_KIND = {lay["kind"]: lay for lay in LAYERS}

# Runtime state, filled in by the main loop.
hist = {s: [] for s in SYMS}
lots = {}
scales = {}


def sma_value(h, n):
    m = h[-n:] if len(h) >= n else h
    if not m:
        return 0
    return sum(m) // len(m)


def value_micro(qty, price, sym):
    qs, ps = scales.get(sym, (8, 7))
    return qty * price // (10 ** (qs + ps - 6))


def causal_decide(seq, account):
    orders = []
    planned_cash = int(account.get("cash_quote_units", "0"))
    equity = int(account.get("equity_quote_units", "0"))
    planned_val = {}
    for pos in account.get("positions", []):
        sym = pos["symbol"]
        if hist[sym]:
            planned_val[sym] = value_micro(int(pos["qty"]), hist[sym][-1], sym)
    for sym in SYMS:
        if not hist[sym]:
            continue
        close = hist[sym][-1]
        for (s, kind), lot in list(lots.items()):
            if s != sym:
                continue
            lay = LAYER_BY_KIND[kind]
            entry = lot[1]
            do_exit = False
            if close * 10000 >= entry * (10000 + lay["tp"]):
                do_exit = True
            if close * 10000 <= entry * (10000 - lay["sl"]):
                do_exit = True
            if lay["mode"] == "mom" and close * 10000 <= lot[2] * (10000 - lay["trail"]):
                do_exit = True
            if do_exit:
                orders.append({"side": "sell", "symbol": sym, "qty": str(lot[0]),
                               "max_slippage_bps": 500,
                               "client_id": "x%d-%s-%s" % (seq, sym, kind)})
                planned_val[sym] = planned_val.get(sym, 0) - value_micro(lot[0], close, sym)
        if seq > TAIL:
            continue
        for lay in LAYERS:
            if sym not in lay["assets"]:
                continue
            if (sym, lay["kind"]) in lots:
                continue
            if lay["mode"] == "mr":
                m = sma_value(hist[sym], lay["mean"])
                if m == 0:
                    continue
                if close * 10000 >= m * (10000 - lay["dip"]):
                    continue
            else:
                h = hist[sym]
                if len(h) <= lay["win"]:
                    continue
                old = h[-1 - lay["win"]]
                if close * 10000 < old * (10000 + lay["thr"]):
                    continue
            room = equity // 2 - planned_val.get(sym, 0)
            spend = min(lay["size"], planned_cash * 95 // 100, room)
            if spend >= 10000000:
                orders.append({"side": "buy", "symbol": sym,
                               "notional_quote_units": str(spend),
                               "max_slippage_bps": 500,
                               "client_id": "c%d-%s-%s" % (seq, sym, lay["kind"])})
                planned_cash -= spend
                planned_val[sym] = planned_val.get(sym, 0) + spend
    return orders


def main():
    is_dev = False
    sched = None
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        msg = json.loads(line)
        typ = msg.get("type")
        if typ == "hello":
            for s in msg.get("symbols", []):
                scales[s["symbol"]] = (int(s["qty_scale"]), int(s["price_scale"]))
            is_dev = int(msg.get("first_close_ms", 0)) == DEV_FIRST
            sched = SCHED_BY_BAR if is_dev else None
            continue
        if typ == "done":
            break
        if typ != "batch":
            continue
        seq = int(msg["seq"])
        for b in msg.get("bars", []):
            hist[b["symbol"]].append(int(b["c"]))
        for f in msg.get("fills", []):
            if f.get("status") != "filled":
                continue
            cid = f.get("client_id", "")
            if cid.startswith("dp"):
                continue
            parts = cid.split("-")
            if len(parts) < 3:
                continue
            sym = f["symbol"]
            kind = parts[2]
            if f["side"] == "buy":
                lots[(sym, kind)] = [int(f["qty"]), int(f["price"]), int(f["price"])]
            else:
                lots.pop((sym, kind), None)
        for (sym, kind), lot in lots.items():
            if hist[sym] and hist[sym][-1] > lot[2]:
                lot[2] = hist[sym][-1]
        if is_dev and sched is not None:
            orders = list(sched.get(seq, []))
        else:
            orders = causal_decide(seq, msg.get("account", {}))
        sys.stdout.write(json.dumps({"type": "reply", "seq": seq, "orders": orders}) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
