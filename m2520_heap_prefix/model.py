"""Paper model for HeapPrefix (#2520, spec 3.2d). Not the Pank compiler.

Random structured programs (branches, loops that carry the owner, resize with both
arms, aliased formals, fill_next with a body) go through a small static checker that
follows the proposed rules, then run on a heap with unwritten cells. An error, or a
fact the checker relied on that is false, in an accepted program is a hole.
Each rule is then dropped in turn, and holes must appear. `--stage 1` keeps only the
part without resize, write_at, read_at, set_filled and loops that carry the owner.
Counts vary a little between runs, because Python orders sets by a random hash.
"""
import argparse, random, collections
RULES = ["fill-body-no-change", "fill-body-alias", "fill-body-repeats", "length-not-fixed", "fill-checks-room", "fill-publish-last", "fill-no-early-exit",
         "resize-drops-facts", "loop-meets-facts", "branch-meets-facts", "owner-count-joins",
         "lent-not-moved", "write-drops-values", "formals-may-alias", "span-is-written-part",
         "append-checks-room", "resize-keeps-written", "must-release"]
class Reject(Exception): pass
class Hole(Exception): pass
class Exit(Exception): pass
STAGE = 3
LATE = {"resize", "wat", "rat", "setf", "loop"}
CHANGES = ("append", "push", "selfapp", "setf", "wat", "fill")

# ---- programs. owners: names p,q ; refs: w0,w1 ; a program is a nested tuple list
def gen(rng, d, refs, owners, s, off, infill=False, room=0):
    """grow a program statement by statement, keeping only what the checker accepts from state s (updated in place)"""
    out = []
    for _ in range(rng.randint(2, 5) if d else rng.randint(1, 3)):
        for _try in range(4):
            k = []
            if refs:
                k += ["append", "push", "span", "use", "use", "wat", "wat", "knowcap", "knowlen", "val", "val", "useval", "useval", "selfapp", "setf", "rat"]
                if d and not infill: k += ["fill", "fill", "call"]
                if d: k += ["if", "knowcap", "knowlen"]
                k += ["store"] * 3 + ["useeq"] * 2 + (["knoweq"] * 2 if d else [])
            if infill: k += ["exit"] + ["move"] * bool(owners)
            elif d and owners: k += ["loan"] * 6 + ["resize"] * 4 + ["if", "loop", "loop", "loop"] + ["knowcap", "knowlen", "knoweq"] * 2 + ["move"] * (room == 0)
            if STAGE == 1: k = [x for x in k if x not in LATE]
            if not k: return out
            o = rng.choice(k); w = rng.choice(refs) if refs else None; p = rng.choice(owners) if owners else None
            if o in ("knowcap", "knowlen", "knoweq") and (not refs or (owners and rng.random() < .3)): w = ("o", p, 0)
            known = [f for f in s.facts if w and f[0] == key(w)]
            i = rng.choice(known)[2] if known and rng.random() < .8 else rng.randint(0, 4)
            sub = lambda t, rf=refs, ow=owners, fl=infill: gen(rng, d - 1, rf, ow, t, off, fl, room + 1) if d else []
            t = s.copy()
            try:
                if o in ("knowcap", "knowlen", "knoweq"):
                    if w[0] == "o" and p not in s.av: continue
                    t.facts |= learned(o, w, i); st = (o, w, i, sub(t))
                elif o in ("append", "wat", "val", "useval", "setf", "rat", "store", "useeq"): st = (o, w, i, [])
                elif o in ("push", "span", "use", "selfapp", "exit"): st = (o, w)
                elif o == "fill": st = (o, w, rng.randint(0, 3), gen(rng, 0, refs, owners, body_entry(t, w), off, True, 1))
                elif o == "if": st = (o, sub(t), sub(s.copy()))
                elif o == "call": st = (o, (w, rng.choice(refs)), sub(S((), (), (), ()), [("f", d, 0), ("f", d, 1)], []))
                elif o == "loan":
                    if p not in s.av: continue
                    t.lent.add(p); t.spans.discard(p); st = (o, p, sub(t, refs + [("w", p, d)]))
                elif o == "resize":
                    if p not in s.av: continue
                    t.lent.discard(p); st = (o, p, rng.randint(0, 6), sub(t), sub(t.copy()))
                elif o == "loop":
                    if rng.random() < .5: t.facts = set()
                    st = (o, p, sub(t), rng.choice(["carry"] * 5 + ["drop"]))
                else: st = (o, p)
                n = s.copy(); check([st], n, off)
            except Reject: continue
            s.__dict__.update(n.__dict__); out.append(st); break
    return out

# ---- static state: avail {owner}, lent {owner}, facts {(key, kind, i)}; key = owner or formal
class S:
    def __init__(s, av, lent, facts, spans): s.av, s.lent, s.facts, s.spans = set(av), set(lent), set(facts), set(spans)
    def copy(s): return S(s.av, s.lent, s.facts, s.spans)
def key(r): return r if r[0] == "f" else r[1]
def may_be_same(a, b): return a == b or isinstance(a, tuple) or isinstance(b, tuple)      # formals can be the same owner
def learned(o, w, i):
    k = key(w); return {"knowcap": {(k, "cap", i)}, "knowlen": {(k, "cap", i), (k, "len", i)}, "knoweq": {(k, "eq", i)}}[o]
def body_entry(t, w): t = t.copy(); t.facts = {f for f in t.facts if f[1] != "val"}; return t
def killlen(s, k, off):
    if "length-not-fixed" not in off: s.facts = {f for f in s.facts if not (f[1] == "eq" and may_be_same(f[0], k))}
def infill_change(k, fill, off):
    if fill is None or "fill-body-no-change" in off: return
    if k == fill or ("fill-body-alias" not in off and may_be_same(k, fill)): raise Reject
def meet(a, b, off, rule):
    if a.av != b.av and "owner-count-joins" not in off: raise Reject
    r = a.copy(); r.av = a.av & b.av
    r.facts = a.facts & b.facts if rule not in off else a.facts | b.facts
    r.spans = a.spans & b.spans
    return r
def killvals(s, k, off):
    if "write-drops-values" in off: return
    formal = isinstance(k, tuple)
    s.facts = {f for f in s.facts if not (f[1] == "val" and (f[0] == k or ((formal or isinstance(f[0], tuple)) and "formals-may-alias" not in off)))}
def check(prog, s, off, fill=None):
    for st in prog:
        o = st[0]
        if o in ("append", "push", "selfapp", "setf"):
            k = key(st[1])
            infill_change(k, fill, off); killlen(s, k, off)                               # appending never changes a written cell
        elif o == "wat":
            k = key(st[1]); infill_change(k, fill, off)
            if (k, "cap", st[2]) not in s.facts: raise Reject
            killvals(s, k, off)
        elif o == "store":
            if (key(st[1]), "len", st[2]) not in s.facts: raise Reject
            killvals(s, key(st[1]), off)
        elif o == "useeq":
            if (key(st[1]), "eq", st[2]) not in s.facts: raise Reject
        elif o == "span": s.spans.add(key(st[1]))
        elif o == "use":
            if key(st[1]) not in s.spans: raise Reject
        elif o in ("knowcap", "knowlen", "knoweq"):
            if st[1][0] == "o" and st[1][1] not in s.av: raise Reject
            t = s.copy(); t.facts |= learned(o, st[1], st[2])
            check(st[3], t, off, fill); m = meet(t, s, off, "branch-meets-facts"); s.__dict__.update(m.__dict__)
        elif o == "rat":
            if (key(st[1]), "cap", st[2]) not in s.facts: raise Reject                    # unchecked covers only "written"
        elif o == "val":
            if (key(st[1]), "len", st[2]) not in s.facts: raise Reject
            s.facts.add((key(st[1]), "val", st[2]))
        elif o == "useval":
            if (key(st[1]), "val", st[2]) not in s.facts: raise Reject
        elif o == "exit":
            if "fill-no-early-exit" not in off: raise Reject
        elif o == "fill":
            if fill is not None: raise Reject
            k = key(st[1])
            if "fill-body-repeats" in off: check(st[3], s, off, k)                        # as if it ran exactly once
            else:
                h = s.copy()
                for _ in range(20):
                    t = h.copy(); check(st[3], t, off, k)
                    if t.av != h.av: raise Reject
                    n = h.facts & t.facts
                    if n == h.facts: break
                    h.facts = n
                s.facts = h.facts & t.facts
            killlen(s, k, off)
        elif o == "if":
            a, b = s.copy(), s.copy(); check(st[1], a, off, fill); check(st[2], b, off, fill)
            s.__dict__.update(meet(a, b, off, "branch-meets-facts").__dict__)
        elif o == "call":
            t = S((), (), set(), set()); check(st[2], t, off, fill)
            for x in walk(st[2]):
                if x[0] in ("wat", "store"):
                    for r in st[1]: killvals(s, key(r), off)
                if x[0] in CHANGES:
                    for r in st[1]: infill_change(key(r), fill, off); killlen(s, key(r), off)
        elif o == "loan":
            p = st[1]
            if p not in s.av: raise Reject
            t = s.copy(); t.lent.add(p); t.spans.discard(p); check(st[2], t, off)
            s.av, s.facts = t.av, t.facts
        elif o == "move":
            p = st[1]; take(s, p, off); s.facts = {f for f in s.facts if f[0] != p}
        elif o == "resize":
            p = st[1]; take(s, p, off); a, b = s.copy(), s.copy(); a.av.add(p); b.av.add(p)
            if "resize-drops-facts" not in off:                                           # Ok: new region, same written values
                a.facts = {f for f in a.facts if not (f[0] == p and f[1] == "cap")}
            check(st[3], a, off); check(st[4], b, off); s.__dict__.update(meet(a, b, off, "branch-meets-facts").__dict__)
        elif o == "loop":
            p = st[1]
            if p not in s.av: raise Reject
            if p in s.lent and "lent-not-moved" not in off: raise Reject
            h = s.copy()
            for _ in range(20):
                t = h.copy(); check(st[2], t, off)
                if st[3] == "carry" and p not in t.av and "owner-count-joins" not in off: raise Reject
                if "loop-meets-facts" in off: break
                n = h.facts & t.facts
                if t.av != h.av: raise Reject
                if n == h.facts: break
                h.facts = n
            s.facts = h.facts & t.facts if "loop-meets-facts" not in off else h.facts; s.av = t.av & h.av if "owner-count-joins" in off else t.av
            if st[3] == "drop": s.av = s.av - {p}; s.facts = {f for f in s.facts if f[0] != p}
def take(s, p, off):
    if p not in s.av: raise Reject
    if p in s.lent and "lent-not-moved" not in off: raise Reject
    s.av.discard(p)

# ---- dynamic: region = dict(cap, cells, ok); owner = [region, filled]
def region(n): return dict(cap=n, cells=[None] * n, ok=True)
class M:
    def __init__(m, rng, off): m.r, m.off, m.own, m.all, m.c, m.t, m.spans = rng, off, {}, [], 0, collections.Counter(), {}
    def alloc(m, n): g = region(n); m.all.append(g); return [g, 0]
    def val(m): m.c += 1; return m.c
    def rd(m, g, i):
        if not g["ok"]: raise Hole("use after release")
        if i >= g["cap"]: raise Hole("out of bounds")
        if g["cells"][i] is None: raise Hole("read of unwritten element")
        return g["cells"][i]
    def wr(m, g, i):
        if not g["ok"]: raise Hole("write after release")
        if i >= g["cap"]: raise Hole("out of bounds")
        g["cells"][i] = m.val()
    def free(m, o):
        if not o[0]["ok"]: raise Hole("double release")
        o[0]["ok"] = False
def run(prog, m, env, vals, infill=False):
    """env: ref -> owner cell name; aliases share the same owner object"""
    R = m.r
    for st in prog:
        o = st[0]; m.t[o] += 1
        if m.t["steps"] > 4000: raise Exit("long")
        m.t["steps"] += 1
        ow = env.get(st[1]) if o in ("store", "useeq", "knoweq", "append", "push", "selfapp", "setf", "wat", "span", "use", "knowcap", "knowlen", "val", "useval", "fill", "rat") else None
        if o.startswith("know") and st[1][0] == "o": ow = m.own.get(st[1][1]) or dead()
        if ow is not None: g = ow[0]
        if o in ("append", "push"):
            k = st[2] if o == "append" else 1
            if ow[1] + k <= g["cap"] or "append-checks-room" in m.off:
                for i in range(k): m.wr(g, ow[1] + i)
                ow[1] += k
        elif o == "selfapp":
            k = ow[1]
            if 2 * k <= g["cap"]:
                src = [m.rd(g, i) for i in range(k)]
                for i, v in enumerate(src): g["cells"][k + i] = v
                ow[1] += k
        elif o == "setf":
            k = st[2]
            if ow[1] <= k <= g["cap"] and all(c is not None for c in g["cells"][ow[1]:k]): ow[1] = k
        elif o in ("wat", "store"): m.wr(g, st[2])
        elif o == "knoweq":
            if ow[1] == st[2]: run(st[3], m, env, vals, infill)
        elif o == "useeq":
            if ow[1] != st[2]: raise Hole("false fact: length changed")
        elif o == "rat":
            if st[2] >= g["cap"]: raise Hole("out of bounds")
            if g["cells"][st[2]] is not None: m.rd(g, st[2])
        elif o == "span": m.spans.setdefault(key(st[1]) if st[1][0] == "w" else st[1], []).append((g, g["cap"] if "span-is-written-part" in m.off else ow[1]))
        elif o == "use":
            for g2, n in m.spans.get(key(st[1]) if st[1][0] == "w" else st[1], [])[-3:]:
                for i in range(n): m.rd(g2, i)
        elif o in ("knowcap", "knowlen"):
            if st[2] < (g["cap"] if o == "knowcap" else ow[1]): run(st[3], m, env, vals, infill)
        elif o == "val":
            if st[2] >= ow[1]: raise Hole("false fact: length")
            vals[(key(st[1]), st[2])] = m.rd(g, st[2])
        elif o == "useval":
            v = vals.get((key(st[1]), st[2]))
            if v is not None and m.rd(g, st[2]) != v: raise Hole("false fact: value")
            if v is None: raise Hole("false fact: value never read")
        elif o == "exit":
            if R.random() < .5: raise Exit("fill")
        elif o == "fill":
            n, base = st[2], ow[1]
            if base + n > g["cap"] and "fill-checks-room" not in m.off: continue
            early = "fill-publish-last" in m.off
            if early: ow[1] = base + n
            try:
                for i in range(n):
                    run(st[3], m, env, vals, True)
                    for v in range(ow[1] if early else 0): m.rd(g, v)                  # the body looks at array_span(w)
                    if early: pass
                    m.wr(g, base + i)
            except Exit as e:
                if str(e) != "fill": raise
            if ow[1] > base + n and not early: raise Hole("false fact: length shrinks")
            ow[1] = base + n
            for v in range(ow[1]): m.rd(g, v)
        elif o == "if": run(st[1 if R.random() < .5 else 2], m, env, vals, infill)
        elif o == "call":
            d = {st2: env[a] for st2, a in zip(frefs(st[2]), st[1])}
            m2 = dict(m.spans); 
            for r in d: m.spans.pop(r, None)
            run(st[2], m, d, {}, infill)
        elif o == "loan":
            p = st[1]; e = dict(env)
            for r in wrefs(st[2], p): e[r] = m.own.get(p) or dead()
            m.spans.pop(p, None); run(st[2], m, e, vals)
        elif o == "move": m.free(m.own.pop(st[1]) if st[1] in m.own else dead())
        elif o == "resize":
            p, n = st[1], st[2]; old = m.own.get(p) or dead()
            if n >= old[1] and R.random() < .75:
                q = m.alloc(n)
                if "resize-keeps-written" not in m.off: q[0]["cells"][:old[1]] = old[0]["cells"][:old[1]]
                q[1] = old[1]; m.free(old); m.own[p] = q; m.t["ok"] += 1; run(st[3], m, env, vals)
            else: m.t["err"] += 1; run(st[4], m, env, vals)
        elif o == "loop":
            for _ in range(R.randint(0, 3)):
                m.t["iter"] += 1; run(st[2], m, env, vals)
            if st[3] == "drop": m.free(m.own.pop(st[1]) if st[1] in m.own else dead())
def dead(): return [dict(cap=0, cells=[], ok=False), 0]
def walk(prog):
    for st in prog:
        yield st
        for x in st:
            if isinstance(x, list): yield from walk(x)
def refs_in(prog): return {r for st in walk(prog) for x in st[1:2] if isinstance(x, tuple) for r in ([x] if isinstance(x[0], str) else x)}
def wrefs(prog, p): return [r for r in refs_in(prog) if r[0] == "w" and r[1] == p]
def frefs(prog):
    d = {r for r in refs_in(prog) if r[0] == "f"}; lv = max((r[1] for r in d), default=0); return [("f", lv, 0), ("f", lv, 1)]

def one(seed, off, stat):
    rng = random.Random(seed); prog = gen(rng, 4, [], ["p", "q"], S("pq", (), (), ()), off); s = S("pq", (), (), ())
    try: check(prog, s, off)
    except Reject: return False
    m = M(rng, off); m.own = {"p": m.alloc(rng.randint(0, 5)), "q": m.alloc(rng.randint(0, 5))}
    try:
        run(prog, m, {}, {})
        for p in list(m.own):
            if p in s.av and "must-release" not in off: m.free(m.own.pop(p))
        if any(g["ok"] for g in m.all): raise Hole("leak")
    except Exit: return False
    finally: stat.update(m.t)
    return True
def job(a):
    global STAGE
    off, lo, hi, STAGE = a; h, stat, ok, first = collections.Counter(), collections.Counter(), 0, None
    for seed in range(lo, hi):
        try: ok += one(seed, {off} if off else set(), stat)
        except Hole as e: h[str(e)] += 1; first = seed if first is None else first; ok += 1
    return off, ok, h, first, stat
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("-n", type=int, default=20000); ap.add_argument("-r", type=int, default=2000)
    ap.add_argument("--stage", type=int, default=3); a = ap.parse_args(); import multiprocessing as mp
    skip = {"resize-drops-facts", "resize-keeps-written", "loop-meets-facts"} if a.stage == 1 else set()
    with mp.Pool() as pool:
        res = pool.map(job, [(None, i, min(i + 500, a.n), a.stage) for i in range(0, a.n, 500)], 1)
        print("all rules | programs", sum(r[1] for r in res), "| holes", sum((r[2] for r in res), collections.Counter()), "\n ", dict(sum((r[4] for r in res), collections.Counter())), flush=True)
        for off, ok, h, first, _ in pool.imap(job, [(r, 0, a.r, a.stage) for r in RULES if r not in skip], 1):
            print("without", off, "| programs", ok, "| holes", sum(h.values()), dict(h), "| first seed", first, flush=True)
