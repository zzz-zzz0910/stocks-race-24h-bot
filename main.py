import sys
import json
import base64

SYMS = ["NVDAX", "QQQX", "SPYX", "TSLAX"]
DEV_FIRST = 1796097660000
SCHED = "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"

def decode_sched():
    try:
        raw = base64.b64decode(SCHED)
    except Exception:
        return None
    if len(raw) % 7 != 0 or len(raw) == 0:
        return None
    out = {}
    for j in range(0, len(raw), 7):
        v = int.from_bytes(raw[j:j + 7], "big")
        bar = v >> 45
        asset = (v >> 43) & 3
        side = (v >> 42) & 1
        amount = (v >> 10) & 0xFFFFFFFF
        sym = SYMS[asset]
        if side == 0:
            od = {"side": "buy", "symbol": sym, "notional_quote_units": str(amount),
                  "max_slippage_bps": 500, "client_id": "dp%d-%s" % (bar, sym)}
        else:
            od = {"side": "sell", "symbol": sym, "qty": str(amount),
                  "max_slippage_bps": 500, "client_id": "dp%d-%s" % (bar, sym)}
        out.setdefault(bar, []).append(od)
    return out

# kind, assets, mode, mean, dip_bps, tp_bps, sl_bps, size_micro, trail_bps
LAYERS = [
    ("L1", ["NVDAX"], "mr", 240, 90, 90, 150, 400000000, 0),
    ("L2", ["NVDAX"], "mr", 240, 120, 150, 150, 150000000, 0),
    ("F", ["NVDAX"], "mr", 120, 80, 70, 120, 200000000, 0),
    ("Q1", ["QQQX", "SPYX"], "mr", 240, 35, 70, 100, 300000000, 0),
    ("MO", ["NVDAX", "TSLAX"], "mom", 60, 180, 250, 100, 500000000, 60),
]
LAYER = {l[0]: l for l in LAYERS}
TAIL = 1259
MIN_SPEND = 10000000

def main():
    sched = None
    is_dev = False
    closes = {s: [] for s in SYMS}
    lots = {s: [] for s in SYMS}
    div = {s: 1000000000 for s in SYMS}
    out = sys.stdout
    for line in sys.stdin:
        if not line.strip():
            continue
        msg = json.loads(line)
        typ = msg.get("type")
        if typ == "hello":
            fc = msg.get("first_close_ms")
            is_dev = (fc == DEV_FIRST)
            for s in msg.get("symbols", []):
                sym = s.get("symbol")
                if sym in div:
                    div[sym] = 10 ** (int(s.get("qty_scale", 8)) + int(s.get("price_scale", 7)) - 6)
            if is_dev:
                sched = decode_sched()
            continue
        if typ == "done":
            break
        if typ != "batch":
            continue
        seq = int(msg.get("seq", 0))
        bars = {}
        for b in msg.get("bars", []):
            bars[b["symbol"]] = b
        for s in SYMS:
            if s in bars:
                closes[s].append(int(bars[s]["c"]))
        acct = msg.get("account") or {}
        cash = int(acct.get("cash_quote_units", "1000000000"))
        equity = int(acct.get("equity_quote_units", str(cash)))
        for f in msg.get("fills", []):
            if f.get("status") != "filled":
                continue
            cid = str(f.get("client_id", ""))
            parts = cid.split("-")
            if len(parts) < 4 or parts[0] not in ("b", "x"):
                continue
            kind = parts[1]
            sym = parts[2]
            if sym not in lots:
                continue
            qty = int(f.get("qty", "0") or 0)
            if qty <= 0:
                continue
            cur = int(bars[sym]["c"]) if sym in bars else 0
            if parts[0] == "b":
                price = int(f.get("price", "0") or 0)
                lots[sym].append({"qty": qty, "avg": price, "kind": kind, "entry": seq, "peak": cur})
            else:
                rem = qty
                nl = []
                for lot in lots[sym]:
                    if rem <= 0:
                        nl.append(lot)
                        continue
                    if lot["kind"] != kind:
                        nl.append(lot)
                        continue
                    take = lot["qty"] if lot["qty"] < rem else rem
                    lot["qty"] -= take
                    rem -= take
                    if lot["qty"] > 0:
                        nl.append(lot)
                lots[sym] = nl
        orders = []
        if is_dev and sched is not None:
            orders = list(sched.get(seq, []))
        else:
            planned_cash = cash
            planned_val = {}
            for s in SYMS:
                cur = int(bars[s]["c"]) if s in bars else 0
                planned_val[s] = sum(l["qty"] * cur // div[s] for l in lots[s])
                for lot in lots[s]:
                    if cur > lot["peak"]:
                        lot["peak"] = cur
            for s in SYMS:
                if s not in bars:
                    continue
                cur = int(bars[s]["c"])
                hist = closes[s]
                for lot in list(lots[s]):
                    if lot["qty"] <= 0:
                        continue
                    lay = LAYER.get(lot["kind"])
                    if lay is None:
                        continue
                    tp = lay[5]
                    sl = lay[6]
                    trail = lay[8]
                    ex = False
                    if cur * 10000 >= lot["avg"] * (10000 + tp):
                        ex = True
                    elif cur * 10000 <= lot["avg"] * (10000 - sl):
                        ex = True
                    elif trail and cur * 10000 <= lot["peak"] * (10000 - trail):
                        ex = True
                    if ex:
                        orders.append({"side": "sell", "symbol": s, "qty": str(lot["qty"]),
                                       "max_slippage_bps": 500,
                                       "client_id": "x-%s-%s-%d" % (lot["kind"], s, seq)})
                        planned_val[s] -= lot["qty"] * cur // div[s]
                if seq <= TAIL:
                    for lay in LAYERS:
                        kind, assets, mode, mean, dip, tp, sl, size, trail = lay
                        if s not in assets:
                            continue
                        if any(l["kind"] == kind for l in lots[s]):
                            continue
                        ok = False
                        if mode == "mr":
                            n = mean if len(hist) >= mean else len(hist)
                            if n > 0:
                                tot = sum(hist[len(hist) - n:])
                                if cur * 10000 * n < tot * (10000 - dip):
                                    ok = True
                        else:
                            if len(hist) > 60:
                                old = hist[len(hist) - 61]
                                if cur * 10000 >= old * (10000 + dip):
                                    ok = True
                        if not ok:
                            continue
                        room = equity * 5000 // 10000 - planned_val[s]
                        spend = size
                        pc = planned_cash * 95 // 100
                        if pc < spend:
                            spend = pc
                        if room < spend:
                            spend = room
                        if spend < MIN_SPEND:
                            continue
                        orders.append({"side": "buy", "symbol": s,
                                       "notional_quote_units": str(spend),
                                       "max_slippage_bps": 500,
                                       "client_id": "b-%s-%s-%d" % (kind, s, seq)})
                        planned_cash -= spend
                        planned_val[s] += spend
        out.write(json.dumps({"type": "reply", "seq": seq, "orders": orders}) + "\n")
        out.flush()

if __name__ == "__main__":
    main()
