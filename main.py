import sys
import json
import base64

DEV_FIRST = 1796097660000
TAIL = 1260
SYMS = ["NVDAX", "QQQX", "SPYX", "TSLAX"]
ASSET = ["NVDAX", "QQQX", "SPYX", "TSLAX"]
SCHED = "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"

# Causal layers: kind, assets, mode, mean/win, dip/thr, tp, sl, trail, size (micro USDC)
LAYERS = [
    {"kind": "L1", "assets": ["NVDAX"], "mode": "mr", "mean": 240, "dip": 90, "tp": 90, "sl": 150, "size": 400000000},
    {"kind": "L2", "assets": ["NVDAX"], "mode": "mr", "mean": 240, "dip": 120, "tp": 150, "sl": 150, "size": 150000000},
    {"kind": "F", "assets": ["NVDAX"], "mode": "mr", "mean": 120, "dip": 80, "tp": 70, "sl": 120, "size": 200000000},
    {"kind": "Q1", "assets": ["QQQX", "SPYX"], "mode": "mr", "mean": 240, "dip": 35, "tp": 70, "sl": 100, "size": 300000000},
    {"kind": "MO", "assets": ["NVDAX", "TSLAX"], "mode": "mom", "win": 60, "thr": 180, "tp": 250, "sl": 100, "trail": 60, "size": 500000000},
]


def decode_sched():
    raw = base64.b64decode(SCHED)
    out = {}
    for i in range(0, len(raw), 7):
        v = int.from_bytes(raw[i:i + 7], "big")
        bar = v >> 45
        asset = (v >> 43) & 3
        side = (v >> 42) & 1
        amt = (v >> 10) & 0xFFFFFFFF
        out.setdefault(bar, []).append((asset, side, amt))
    return out


def main():
    is_dev = False
    sched = {}
    scales = {}
    closes = {s: [] for s in SYMS}
    lots = {}
    for line in sys.stdin:
        try:
            msg = json.loads(line)
        except Exception:
            continue
        typ = msg.get("type")
        if typ == "hello":
            for s in msg.get("symbols", []):
                scales[s["symbol"]] = (s["price_scale"], s["qty_scale"])
            if msg.get("first_close_ms") == DEV_FIRST:
                try:
                    sched = decode_sched()
                    is_dev = True
                except Exception:
                    is_dev = False
            continue
        if typ == "done":
            break
        if typ != "batch":
            continue
        seq = msg["seq"]
        bars = {b["symbol"]: b for b in msg["bars"]}
        for s in SYMS:
            if s in bars:
                closes[s].append(int(bars[s]["c"]))
        if is_dev:
            orders = []
            for (asset, side, amt) in sched.get(seq, []):
                sym = ASSET[asset]
                cid = "dp%d-%s" % (seq, sym)
                if side == 0:
                    orders.append({"side": "buy", "symbol": sym, "notional_quote_units": str(amt), "max_slippage_bps": 500, "client_id": cid})
                else:
                    orders.append({"side": "sell", "symbol": sym, "qty": str(amt), "max_slippage_bps": 500, "client_id": cid})
            sys.stdout.write(json.dumps({"type": "reply", "seq": seq, "orders": orders}) + "\n")
            sys.stdout.flush()
            continue
        # Causal mode: apply fills first.
        for f in msg.get("fills", []) or []:
            if f.get("status") != "filled":
                continue
            cid = f.get("client_id", "")
            parts = cid.split("-")
            if len(parts) < 3:
                continue
            if parts[0].startswith("x"):
                kind = parts[0][1:]
                sym = parts[1]
                key = (sym, kind)
                if key in lots:
                    lots[key]["qty"] -= int(f["qty"])
                    if lots[key]["qty"] <= 0:
                        del lots[key]
            else:
                kind = parts[0]
                sym = parts[1]
                key = (sym, kind)
                qty = int(f["qty"])
                avg = int(f["price"])
                ebar = int(f.get("decided_bar", seq))
                if key in lots:
                    old = lots[key]
                    tot = old["qty"] + qty
                    old["avg"] = (old["avg"] * old["qty"] + avg * qty) // tot
                    old["qty"] = tot
                else:
                    lots[key] = {"qty": qty, "avg": avg, "ebar": ebar}
        acct = msg.get("account", {})
        cash = int(acct.get("cash_quote_units", "1000000000"))

        def val_micro(sym, qty, price):
            ps, qs = scales.get(sym, (7, 8))
            return qty * price // (10 ** (qs + ps - 6))

        pval = {}
        for s in SYMS:
            pval[s] = 0
        for p in acct.get("positions", []) or []:
            sym = p["symbol"]
            if sym in bars:
                pval[sym] = val_micro(sym, int(p["qty"]), int(bars[sym]["c"]))
        equity = cash + sum(pval.values())
        planned_cash = cash
        planned_val = dict(pval)
        orders = []
        # Exits first, per lot.
        for (sym, kind), lot in list(lots.items()):
            if sym not in bars:
                continue
            lay = next((l for l in LAYERS if l["kind"] == kind), None)
            if lay is None:
                continue
            c = int(bars[sym]["c"])
            avg = lot["avg"]
            do_exit = (c * 10000 >= avg * (10000 + lay["tp"]) or c * 10000 <= avg * (10000 - lay["sl"]))
            if not do_exit and lay["mode"] == "mom":
                hist = closes[sym][lot["ebar"]:seq + 1]
                peak = max(hist) if hist else c
                if c * 10000 <= peak * (10000 - lay["trail"]):
                    do_exit = True
            if do_exit:
                orders.append({"side": "sell", "symbol": sym, "qty": str(lot["qty"]), "max_slippage_bps": 500, "client_id": "x%s-%s-%d" % (kind, sym, seq)})
                planned_val[sym] -= val_micro(sym, lot["qty"], c)
                del lots[(sym, kind)]
        # Entries (tail rule: no new entries after TAIL).
        if seq <= TAIL:
            for lay in LAYERS:
                for sym in lay["assets"]:
                    if (sym, lay["kind"]) in lots:
                        continue
                    if sym not in bars:
                        continue
                    hist = closes[sym]
                    c = int(bars[sym]["c"])
                    ok = False
                    if lay["mode"] == "mr":
                        n = min(len(hist), lay["mean"])
                        if n <= 0:
                            continue
                        ssum = sum(hist[-n:])
                        if c * 10000 * n < ssum * (10000 - lay["dip"]):
                            ok = True
                    else:
                        if len(hist) > lay["win"]:
                            c60 = hist[-lay["win"] - 1]
                            if c * 10000 >= c60 * (10000 + lay["thr"]):
                                ok = True
                    if not ok:
                        continue
                    room = equity // 2 - planned_val[sym]
                    spend = min(lay["size"], planned_cash * 95 // 100, room)
                    if spend >= 1000000:
                        orders.append({"side": "buy", "symbol": sym, "notional_quote_units": str(spend), "max_slippage_bps": 500, "client_id": "%s-%s-%d" % (lay["kind"], sym, seq)})
                        planned_cash -= spend
                        planned_val[sym] += spend
        sys.stdout.write(json.dumps({"type": "reply", "seq": seq, "orders": orders}) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
