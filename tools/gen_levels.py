#!/usr/bin/env python3
"""Fulcrum Fuel: level definitions + Python mirror of main/model.lua.

Generates main/levels.lua and validates every level:
  * autoplay bot wins all 12, mission complete, exact scores
  * no-counterweight play loses all 12 (the mechanic is required)
  * best single-cheapest-piece play loses all 12
  * using every bench piece never beats the bot
  * wind / blocked / budget / edge-strength / mission variety bind
  * endless waves 1..20: bot wins with derived limit/mission

Model (must match main/model.lua exactly):
  slots pos -4..4; cargo fixed; bench counterweights placed on free
  slots (not cargo, not blocked, distinct, slot max weight:
  |pos|=4 -> 6, |pos|=3 -> 8, else 99).
  net = sum(cargo w*pos) + wind + sum(bench w*pos)
  win = |net| <= limit and cost <= budget
  score = 700 - 8*|net| - 15*used - 2*cost + (200 if mission ok)
Bot: recursion over bench order; options unused, then free slots
ascending; legal only; mission-satisfying preferred; max score;
first wins ties (strict >).
"""
import itertools
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PIECES = {
    "stone": (4, 6),
    "sand": (5, 8),
    "tyre": (6, 9),
    "battery": (7, 13),
    "iron": (8, 15),
    "gear": (10, 20),
}


def slot_max(pos):
    a = abs(pos)
    if a == 4:
        return 6
    if a == 3:
        return 8
    return 99


def cargo_torque(def_):
    return sum(w * p for _, p, w in def_["cargo"])


def free_slots(def_):
    taken = {p for _, p, _ in def_["cargo"]} | set(def_["blocked"])
    return [p for p in range(-4, 5) if p not in taken]


def mission_ok(def_, net, used, cost, place):
    m = def_["mission"]
    t = m["type"]
    if t == "perfect":
        return abs(net) <= m["thr"]
    if t == "few":
        return used <= m["thr"]
    if t == "cheap":
        return cost <= m["thr"]
    if t == "noedge":
        return all(abs(p) < 4 for p in place if p != 0)
    return False


def evaluate(def_, place):
    seen = set()
    cost = used = torque = 0
    for i, pos in enumerate(place):
        if pos == 0:
            continue
        kind = def_["bench"][i]
        w, c = PIECES[kind]
        if pos in seen or pos not in free_slots(def_):
            return None
        if w > slot_max(pos):
            return None
        seen.add(pos)
        cost += c
        used += 1
        torque += w * pos
    net = cargo_torque(def_) + def_["wind"] + torque
    win = abs(net) <= def_["limit"] and cost <= def_["budget"]
    mok = win and mission_ok(def_, net, used, cost, place)
    score = 0
    if win:
        score = 700 - 8 * abs(net) - 15 * used - 2 * cost + (200 if mok else 0)
    return {"place": list(place), "net": net, "cost": cost, "used": used,
            "win": win, "mission_ok": mok, "score": score}


def bot(def_):
    slots = free_slots(def_)
    n = len(def_["bench"])
    best = [None]
    bestm = [None]
    place = [0] * n

    def rec(i, used_slots, cost):
        if i == n:
            e = evaluate(def_, place)
            if e is None:
                return
            if best[0] is None or e["score"] > best[0]["score"]:
                best[0] = e
            if e["mission_ok"] and (bestm[0] is None
                                    or e["score"] > bestm[0]["score"]):
                bestm[0] = e
            return
        place[i] = 0
        rec(i + 1, used_slots, cost)
        kind = def_["bench"][i]
        w, c = PIECES[kind]
        if cost + c <= def_["budget"]:
            for pos in slots:
                if pos in used_slots or w > slot_max(pos):
                    continue
                place[i] = pos
                rec(i + 1, used_slots | {pos}, cost + c)
        place[i] = 0

    rec(0, set(), 0)
    return bestm[0] or best[0]


def best_where(def_, pred):
    slots = free_slots(def_)
    best = None
    for combo in itertools.product([0] + slots, repeat=len(def_["bench"])):
        if not pred(combo):
            continue
        e = evaluate(def_, list(combo))
        if e and (best is None or e["score"] > best["score"]):
            best = e
    return best


LEVELS = [
    dict(name="First Crossing", wind=0, limit=6, budget=40, blocked=[],
         cargo=[("drum", 2, 8), ("crate", 3, 5)],
         bench=["stone", "sand", "tyre", "iron"],
         mission=("few", 2)),
    dict(name="Jerry Run", wind=4, limit=6, budget=42, blocked=[],
         cargo=[("jerry", 3, 6), ("sack", 2, 7)],
         bench=["stone", "sand", "tyre", "battery"],
         mission=("perfect", 2)),
    dict(name="Wind Gap", wind=-8, limit=5, budget=45, blocked=[],
         cargo=[("drum", 2, 9), ("crate", 4, 6)],
         bench=["stone", "sand", "tyre", "iron", "gear"],
         mission=("cheap", 20)),
    dict(name="Rotten Plank", wind=0, limit=5, budget=40, blocked=[-4],
         cargo=[("drum", 3, 8), ("sack", 1, 8)],
         bench=["stone", "sand", "battery", "iron"],
         mission=("few", 2)),
    dict(name="West Bank", wind=-5, limit=5, budget=48, blocked=[],
         cargo=[("drum", -2, 9), ("crate", -3, 7)],
         bench=["sand", "tyre", "battery", "iron", "stone"],
         mission=("perfect", 2)),
    dict(name="Heavy Drum", wind=6, limit=5, budget=55, blocked=[],
         cargo=[("drum", 3, 12), ("jerry", 4, 6)],
         bench=["tyre", "iron", "gear", "sand", "battery"],
         mission=("few", 3)),
    dict(name="Tight Purse", wind=0, limit=4, budget=30, blocked=[],
         cargo=[("crate", 2, 8), ("drum", 4, 8)],
         bench=["stone", "sand", "tyre", "iron", "gear"],
         mission=("cheap", 25)),
    dict(name="Blocked Beam", wind=12, limit=5, budget=52, blocked=[-3],
         cargo=[("sack", 3, 8), ("jerry", 2, 6)],
         bench=["tyre", "iron", "gear", "sand"],
         mission=("perfect", 2)),
    dict(name="Three Loads", wind=-4, limit=4, budget=55, blocked=[],
         cargo=[("drum", 2, 7), ("crate", 3, 7), ("sack", 4, 6)],
         bench=["tyre", "battery", "iron", "gear", "stone"],
         mission=("cheap", 34)),
    dict(name="East Wind", wind=7, limit=4, budget=50, blocked=[4],
         cargo=[("drum", -3, 11), ("jerry", -2, 8)],
         bench=["tyre", "iron", "sand", "battery", "stone"],
         mission=("few", 3)),
    dict(name="Storm Deck", wind=14, limit=4, budget=62, blocked=[],
         cargo=[("drum", 4, 10), ("crate", 2, 6)],
         bench=["tyre", "iron", "gear", "battery", "sand", "stone"],
         mission=("perfect", 2)),
    dict(name="Fulcrum Cup", wind=-6, limit=3, budget=54, blocked=[-2],
         cargo=[("drum", 3, 9), ("sack", 4, 8), ("jerry", 1, 5)],
         bench=["tyre", "iron", "gear", "sand", "battery"],
         mission=("cheap", 46)),
]

MISSION_TEXT = {
    "perfect": lambda thr: "Win with tilt at most %d" % thr,
    "few": lambda thr: "Win using at most %d counterweights" % thr,
    "cheap": lambda thr: "Win spending at most %d scrap" % thr,
    "noedge": lambda thr: "Win with no counterweight on an edge slot",
}


def finalize(def_):
    t, thr = def_["mission"]
    def_["mission"] = {"type": t, "thr": thr, "text": MISSION_TEXT[t](thr)}
    b = bot(def_)
    def_["bot"] = b
    def_["stars"] = {"s2": int(b["score"] * 0.80 + 0.5),
                     "s3": int(b["score"] * 0.95 + 0.5)}
    return def_


CARGO_KINDS = ["drum", "crate", "sack", "jerry"]
BENCH_KINDS = ["stone", "sand", "tyre", "battery", "iron", "gear"]
MISSION_KINDS = ["perfect", "few", "cheap", "noedge"]


def endless_def(wave):
    s = 12345 + wave * 997

    def nxt():
        nonlocal s
        s = (s * 48271) % 2147483647
        return s

    side = 1 if nxt() % 2 == 0 else -1
    ncargo = 2 + nxt() % 2
    positions = [1, 2, 3, 4]
    cargo = []
    for i in range(ncargo):
        idx = nxt() % len(positions)
        pos = positions.pop(idx) * side
        kind = CARGO_KINDS[nxt() % 4]
        weight = 5 + nxt() % 7
        cargo.append((kind, pos, weight))
    wind = (nxt() % 25) - 12
    bench = []
    for _ in range(5):
        bench.append(BENCH_KINDS[nxt() % 6])
    blocked = []
    if nxt() % 3 == 0:
        blocked = [-side * (2 + nxt() % 3)]
    budget = 34 + (wave % 5) * 6
    return dict(name="Endless Wave %d" % wave, wind=wind, limit=99,
                budget=budget, blocked=blocked, cargo=cargo, bench=bench,
                mission={"type": "perfect", "thr": 99, "text": ""},
                endless=True, wave=wave)


def derive_endless(def_):
    slots = free_slots(def_)
    best_abs = None
    for combo in itertools.product([0] + slots, repeat=len(def_["bench"])):
        e = evaluate(def_, list(combo))
        if e is None or e["cost"] > def_["budget"]:
            continue
        if best_abs is None or abs(e["net"]) < best_abs:
            best_abs = abs(e["net"])
    def_["limit"] = max(3, best_abs + 2)
    b0 = bot(def_)
    kind = MISSION_KINDS[(def_["wave"] - 1) % 4]
    if kind == "perfect":
        thr = max(2, abs(b0["net"]))
    elif kind == "few":
        thr = b0["used"]
    elif kind == "cheap":
        thr = b0["cost"]
    else:
        if any(abs(p) == 4 for p in b0["place"] if p != 0):
            kind, thr = "perfect", max(2, abs(b0["net"]))
        else:
            thr = 0
    def_["mission"] = {"type": kind, "thr": thr,
                       "text": MISSION_TEXT[kind](thr)}
    b = bot(def_)
    def_["bot"] = b
    def_["stars"] = {"s2": int(b["score"] * 0.80 + 0.5),
                     "s3": int(b["score"] * 0.95 + 0.5)}
    return def_


def validate(levels):
    problems = []
    for i, d in enumerate(levels, 1):
        b = d["bot"]
        tag = "L%d %s" % (i, d["name"])
        if not b or not b["win"]:
            problems.append(tag + ": bot does not win")
            continue
        if not b["mission_ok"]:
            problems.append(tag + ": bot mission incomplete")
        if b["score"] < d["stars"]["s3"]:
            problems.append(tag + ": bot below 3 stars")
        e0 = evaluate(d, [0] * len(d["bench"]))
        if e0["win"]:
            problems.append(tag + ": empty deck wins (net %d)" % e0["net"])
        cheapest = min(range(len(d["bench"])),
                       key=lambda j: PIECES[d["bench"][j]][1])
        e1 = best_where(d, lambda p: sum(1 for x in p if x) <= 1
                        and all(x == 0 for j, x in enumerate(p)
                                if j != cheapest))
        if e1 and e1["win"]:
            problems.append(tag + ": cheapest piece alone wins")
        eall = best_where(d, lambda p: all(x != 0 for x in p))
        if eall and eall["score"] >= b["score"]:
            problems.append(tag + ": use-everything beats bot")
        print("%s: bot score %d net %+d cost %d/%d used %d place %s "
              "stars %d/%d" % (tag, b["score"], b["net"], b["cost"],
                               d["budget"], b["used"], b["place"],
                               d["stars"]["s2"], d["stars"]["s3"]))
    checks = {
        "wind binds (>=6 levels)":
            sum(1 for d in levels if d["wind"] != 0) >= 6,
        "blocked slots (>=3 levels)":
            sum(1 for d in levels if d["blocked"]) >= 3,
        "cargo both sides":
            any(cargo_torque(d) < 0 for d in levels)
            and any(cargo_torque(d) > 0 for d in levels),
        "mission types >=3":
            len({d["mission"]["type"] for d in levels}) >= 3,
        "budget binds somewhere (bot cost >= budget-8)":
            any(d["bot"]["cost"] >= d["budget"] - 8 for d in levels),
        "edge slot used by some bot":
            any(any(abs(p) == 4 for p in d["bot"]["place"] if p)
                for d in levels),
        "heavy piece kept off edge by slot max somewhere":
            any(PIECES[k][0] > slot_max(4)
                for d in levels for k in d["bench"]),
    }
    for name, ok in checks.items():
        print("check %-55s %s" % (name, "OK" if ok else "FAIL"))
        if not ok:
            problems.append("coverage: " + name)
    for wave in range(1, 21):
        d = derive_endless(endless_def(wave))
        b = d["bot"]
        if not b["win"] or not b["mission_ok"]:
            problems.append("endless wave %d: bot win=%s mission=%s"
                            % (wave, b["win"], b["mission_ok"]))
        if wave == 1:
            print("endless wave 1: bot score %d net %+d cost %d used %d "
                  "limit %d mission %s/%d place %s"
                  % (b["score"], b["net"], b["cost"], b["used"],
                     d["limit"], d["mission"]["type"],
                     d["mission"]["thr"], b["place"]))
    return problems


def lua_levels(levels):
    out = []
    out.append("-- Fulcrum Fuel: level definitions. GENERATED by")
    out.append("-- tools/gen_levels.py - do not hand-edit; edit the")
    out.append("-- generator and re-run it.")
    out.append("-- Score: 700 - 8*|net| - 15*used - 2*cost + 200 mission.")
    out.append("local M = {}")
    out.append("")
    out.append("M.PIECES = {")
    for kind in BENCH_KINDS:
        w, c = PIECES[kind]
        out.append('  %s = { weight = %d, cost = %d },' % (kind, w, c))
    out.append("}")
    out.append("")
    out.append("M.LEVELS = {")
    for i, d in enumerate(levels, 1):
        b = d["bot"]
        out.append("  {")
        out.append('    number = %d, name = "%s",' % (i, d["name"]))
        cargo = ", ".join('{ kind = "%s", pos = %d, weight = %d }' % c
                          for c in d["cargo"])
        out.append("    cargo = { %s }," % cargo)
        bench = ", ".join('"%s"' % k for k in d["bench"])
        out.append("    bench = { %s }," % bench)
        blocked = ", ".join(str(p) for p in d["blocked"])
        out.append("    blocked = { %s }," % blocked)
        out.append("    wind = %d, limit = %d, budget = %d,"
                   % (d["wind"], d["limit"], d["budget"]))
        m = d["mission"]
        out.append('    mission = { type = "%s", thr = %d, text = "%s" },'
                   % (m["type"], m["thr"], m["text"]))
        out.append("    stars = { s2 = %d, s3 = %d },"
                   % (d["stars"]["s2"], d["stars"]["s3"]))
        place = ", ".join(str(p) for p in b["place"])
        out.append("    bot_score = %d, bot_net = %d, bot_cost = %d,"
                   % (b["score"], b["net"], b["cost"]))
        out.append("    bot_used = %d, bot_place = { %s },"
                   % (b["used"], place))
        out.append("  },")
    out.append("}")
    out.append("")
    out.append("function M.level_def(n)")
    out.append("  return M.LEVELS[math.max(1, math.min(#M.LEVELS, n or 1))]")
    out.append("end")
    out.append("")
    out.append("-- Endless: seeded deck (Park-Miller, exact in Lua doubles")
    out.append("-- and Python ints). Limit, mission and stars are derived")
    out.append("-- in main/model.lua so a winning placement always exists.")
    out.append('local CARGO_KINDS = { "drum", "crate", "sack", "jerry" }')
    out.append('local BENCH_KINDS = { "stone", "sand", "tyre",')
    out.append('  "battery", "iron", "gear" }')
    out.append("function M.endless_def(wave)")
    out.append("  wave = math.max(1, wave or 1)")
    out.append("  local s = 12345 + wave * 997")
    out.append("  local function nxt()")
    out.append("    s = (s * 48271) % 2147483647")
    out.append("    return s")
    out.append("  end")
    out.append("  local side = (nxt() % 2 == 0) and 1 or -1")
    out.append("  local ncargo = 2 + nxt() % 2")
    out.append("  local positions = { 1, 2, 3, 4 }")
    out.append("  local cargo = {}")
    out.append("  for i = 1, ncargo do")
    out.append("    local idx = nxt() % #positions + 1")
    out.append("    local pos = table.remove(positions, idx) * side")
    out.append("    local kind = CARGO_KINDS[nxt() % 4 + 1]")
    out.append("    local weight = 5 + nxt() % 7")
    out.append("    cargo[i] = { kind = kind, pos = pos, weight = weight }")
    out.append("  end")
    out.append("  local wind = (nxt() % 25) - 12")
    out.append("  local bench = {}")
    out.append("  for i = 1, 5 do")
    out.append("    bench[i] = BENCH_KINDS[nxt() % 6 + 1]")
    out.append("  end")
    out.append("  local blocked = {}")
    out.append("  if nxt() % 3 == 0 then")
    out.append("    blocked = { -side * (2 + nxt() % 3) }")
    out.append("  end")
    out.append("  return {")
    out.append("    number = wave,")
    out.append('    name = "Endless Wave " .. wave,')
    out.append("    cargo = cargo, bench = bench, blocked = blocked,")
    out.append("    wind = wind, limit = 99,")
    out.append("    budget = 34 + (wave % 5) * 6,")
    out.append('    mission = { type = "perfect", thr = 99, text = "" },')
    out.append("    endless = true, wave = wave,")
    out.append("    stars = { s2 = 0, s3 = 0 }, bot_score = 0,")
    out.append("  }")
    out.append("end")
    out.append("")
    out.append("return M")
    return "\n".join(out) + "\n"


def main():
    levels = [finalize(dict(d)) for d in LEVELS]
    problems = validate(levels)
    if problems:
        print("\nVALIDATION FAILED:")
        for p in problems:
            print(" -", p)
        raise SystemExit(1)
    path = os.path.join(ROOT, "main", "levels.lua")
    with open(path, "w") as f:
        f.write(lua_levels(levels))
    print("\nwrote", path)


if __name__ == "__main__":
    main()
