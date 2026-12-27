"""Paper model for the HeapArray proposal (#2491). Not the Pank compiler.

A random, linear trace is generated while two states are kept side by side:
  static  - what the proposed rules can see (availability, loans, scopes, may-alias)
  dynamic - a heap with live/dead regions
An operation is executed only if the rules accept it. A dynamic error in an
accepted trace is a hole in the rules. `--off NAME` removes one rule and must
make holes appear. Loops, joins of branches and generics are not modelled.
"""
import argparse, random, collections
RULES = ["no-replace", "lent-local", "span-scope", "put-keeps-some", "must-release",
         "size-overflow",
         "append-checks-room", "span-is-filled-part", "fill-rest-zeroes",
         "write-at-in-capacity", "promise:set-filled", "promise:read-at", "resize-not-lent", "resize-keeps-filled", "future:caller-check", "future:callee-alias"]

class Hole(Exception): pass

class World:
    def __init__(s): s.live = {}; s.n = 0; s.written = {}
    def new(s, length, really=None):
        s.n += 1; s.live[s.n] = [True, length if really is None else really]; return (s.n, length)
    def use(s, h, i):
        ok, real = s.live[h[0]]
        if not ok: raise Hole("use after release")
        if i >= real: raise Hole("out of bounds")
        if h[0] in s.written and i not in s.written[h[0]]: raise Hole("read of unwritten element")
    # HeapPrefix: P[id] = [capacity, filled, set of written indexes]
    def free(s, h):
        if not s.live[h[0]][0]: raise Hole("double release")
        s.live[h[0]][0] = False

def trace(rng, off, future, focus=False, coarse=False, resize=False):
    w = World(); stat = collections.Counter()
    LIM = 16                                    # pretend object-size limit
    def alloc(big=False):
        n = 20 if big else rng.randint(1, 3)
        if n > LIM:
            if "size-overflow" in off: return w.new(n, n - LIM)
            stat["none"] += 1; return None
        return w.new(n)
    # local states: {A: handle, W: handle|None}; owners: loose handles
    st = {k: {"A": alloc(), "W": rng.choice([None, 1]) and alloc()} for k in "xy"}
    pre = w.new(rng.randint(2, 5)); w.written[pre[0]] = set(); filled = 0; pspans = []; phase = "prefix"
    avail = {"x": True, "y": True}; owners = [alloc()]
    frames = [dict(refs=[], spans=[], lent=[], effects={"A", "W"}, param=False)]
    # ref = (local, static name; a tuple is a formal); span = (handle, static place)
    def lent(k): return any(k in f["lent"] for f in frames)
    def may(p, q):
        if p[1] != q[1]: return False
        loose = isinstance(p[0], tuple) or isinstance(q[0], tuple)      # a formal may alias anything
        return p[0] == q[0] or (loose and "future:callee-alias" not in off)
    def spans(f): return [s for g in ([f] if f["param"] else frames) for s in g["spans"]]
    for _ in range(rng.randint(8, 26)):
        f = frames[-1]; op = rng.choice(["loan","call","call","pop","spanA","spanA","use","use","rep","rep","alloc"] + ["rsz","rsz"] * resize if focus else ["loan","loan","call","pop","spanA","spanW","use","use","use",
              "put","put","rep","rep","swap","move","alloc","release","big","append","append","pspan","puse","puse","fill","wat","wat","wat","rat","setf","resize"])
        if op == "loan" and not f["param"]:
            k = rng.choice("xy")
            if avail[k]: frames.append(dict(refs=f["refs"]+[(k,k)], spans=[], lent=[k], effects={"A","W"}, param=False))
        elif op == "call" and f["refs"] and len(frames) < 6:
            args = [rng.choice(f["refs"]) for _ in range(2)]
            eff = {e for e in "AW" if rng.random() < .5} & f["effects"] if future else set()
            pas = rng.sample(spans(f), min(len(spans(f)), rng.randint(0, 1)))
            bad = any(may((a[1], e), s[1]) for a in args for e in eff for s in spans(f))
            if coarse: bad = bool(eff and spans(f))        # any live range from any HeapArray blocks it
            if bad and "future:caller-check" not in off: continue
            frames.append(dict(refs=[(a[0], ("p", len(frames), i)) for i, a in enumerate(args)], effects=eff, lent=[], param=True,
                               spans=[(h, (("s", len(frames)), p[1])) for h, p in pas])); stat["call"] += 1
        elif op == "pop" and len(frames) > 1:
            g = frames.pop()
            if "span-scope" in off: frames[-1]["spans"] += g["spans"]
        elif op == "spanA" and f["refs"]:
            r = rng.choice(f["refs"]); f["spans"].append((st[r[0]]["A"], (r[1], "A")))
        elif op == "spanW" and f["refs"]:
            r = rng.choice(f["refs"]); h = st[r[0]]["W"]
            if h: f["spans"].append((h, (r[1], "W")))
        elif op == "use" and spans(f):
            h, _p = rng.choice(spans(f)); w.use(h, h[1] - 1); stat["use"] += 1
        elif op == "put" and f["refs"] and owners:
            r = rng.choice(f["refs"]); b = owners.pop(); s = st[r[0]]
            if s["W"] is None: s["W"] = b; stat["put"] += 1
            elif "put-keeps-some" in off: old = s["W"]; s["W"] = b; w.free(old)
            else: w.free(b); stat["back"] += 1
        elif op == "rep" and f["refs"] and owners:
            r = rng.choice(f["refs"]); fld = rng.choice("AW")
            if "no-replace" in off: pass
            elif not future or fld not in f["effects"]: continue
            else:
                place = (r[1], fld)
                if coarse and "future:callee-alias" not in off:
                    if spans(f): continue
                elif any(may(place, p) for _h, p in spans(f)): continue
            old = st[r[0]][fld]; st[r[0]][fld] = owners.pop(); stat["replace"] += 1
            if old: w.free(old)
        elif op == "rsz" and f["refs"]:                  # try_resize(place, n): the same check as replace
            r = rng.choice(f["refs"]); fld = rng.choice("AW"); old = st[r[0]][fld]
            if not future or fld not in f["effects"] or old is None: continue
            if "resize-ends-refs" not in off and any(may((r[1], fld), p) for _h, p in spans(f)): continue
            if rng.random() < .3:                        # no room: nothing changes
                stat["resize-false"] += 1
                if "resize-false-keeps-owner" in off: w.free(old)
                continue
            w.free(old); st[r[0]][fld] = w.new(rng.randint(1, 4)); stat["resize-true"] += 1   # maybe the same address
        elif op == "swap" and "no-replace" in off and len(f["refs"]) > 1:
            a, b = rng.sample(f["refs"], 2)
            st[a[0]]["A"], st[b[0]]["A"] = st[b[0]]["A"], st[a[0]]["A"]
        elif op == "move" and not f["param"]:
            k = rng.choice("xy")
            if avail[k] and (not lent(k) or "lent-local" in off):
                avail[k] = False
                for h in st[k].values():
                    if h: w.free(h)
                stat["consume"] += 1
        elif op in ("alloc", "big"):
            h = alloc(op == "big")
            if h: owners.append(h); op == "big" and w.use(h, h[1] - 1)
        elif op == "append" and phase == "prefix":
            k = rng.randint(1, 3)
            if filled + k > pre[1]:
                if "append-checks-room" not in off: stat["append-false"] += 1; continue
                raise Hole("out of bounds")
            w.written[pre[0]] |= set(range(filled, filled + k)); filled += k; stat["append"] += 1
        elif op == "pspan" and phase != "gone": pspans.append((pre, pre[1] if "span-is-filled-part" in off or phase == "full" else filled))
        elif op == "puse" and pspans:
            h, n = rng.choice(pspans)
            for i in range(n): w.use(h, i)
            stat["prefix-use"] += 1
        elif op == "wat" and phase == "prefix":           # safe: any index below the capacity
            i = rng.randint(0, pre[1])
            if i >= pre[1]:
                if "write-at-in-capacity" not in off: continue
                raise Hole("out of bounds")
            w.written[pre[0]].add(i); stat["write_at"] += 1
        elif op == "rat" and phase == "prefix" and pre[1]:           # unchecked: the author promises "written"
            i = rng.randrange(pre[1])
            if i in w.written[pre[0]] or "promise:read-at" in off: w.use(pre, i); stat["read_at"] += 1
        elif op == "setf" and phase == "prefix":          # unchecked: same promise for [filled, k)
            k = rng.randint(0, pre[1] + 1)
            if k < filled or k > pre[1]: stat["set_filled-false"] += 1; continue
            if set(range(filled, k)) <= w.written[pre[0]] or "promise:set-filled" in off:
                stat["set_filled"] += k > filled; filled = k
        elif op == "resize" and phase == "prefix" and (not pspans or "resize-not-lent" in off):
            n = rng.randint(0, 7)
            if n < filled or rng.random() < .2: stat["resize-err"] += 1; continue      # old owner comes back
            keep = {i for i in w.written[pre[0]] if i < filled}
            q = w.new(n); w.free(pre); w.written[q[0]] = keep if "resize-keeps-filled" not in off else set()
            pre = q; stat["resize"] += 1
        elif op == "fill" and phase == "prefix" and (not pspans or "lent-local" in off):
            if "fill-rest-zeroes" not in off: w.written[pre[0]] = set(range(pre[1]))
            phase = "full"; stat["fill"] += 1
        elif op == "release" and owners: w.free(owners.pop()); stat["release"] += 1
    if "must-release" not in off:
        w.free(pre)
        for h in owners: w.free(h)
        for k in "xy":
            if avail[k]:
                for h in st[k].values():
                    if h: w.free(h)
    if any(v[0] for v in w.live.values()): raise Hole("leak")
    return stat

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("-n", type=int, default=40000)
    ap.add_argument("--focus", action="store_true", help="only the operations around replace and calls")
    ap.add_argument("--coarse", action="store_true", help="replace needs that no range from any HeapArray is live")
    ap.add_argument("--resize", action="store_true", help="with --focus: also resize a place in place (#2560)")
    a = ap.parse_args()
    if a.resize: RULES += ["resize-ends-refs", "resize-false-keeps-owner"]; a.focus = True
    for future in ((True,) if a.focus else (False, True)):
        for off in [None] + [r for r in RULES if r.startswith("future") <= future and
                             (not a.focus or r.startswith("future") or r in RULES[16:] or r in ("no-replace", "lent-local", "span-scope"))]:
            holes = collections.Counter(); tot = collections.Counter()
            for seed in range(a.n):
                try: tot += trace(random.Random(seed), {off} if off else set(), future, a.focus, a.coarse, a.resize)
                except Hole as e: holes[str(e)] += 1
            print("replace-with-dependency-check" if future else "proposal", "| off:", off, "| holes:", sum(holes.values()), dict(holes), dict(tot) if not off else "")
