"""Call every function with random arguments: an ordinary function must be safe for all of them (section 20.4)."""
import sys, os, random, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pk
random.seed(18)
class Skip(Exception): pass
def num(t):
    lo, hi = pk.INTS[t]
    return max(lo, min(hi, random.choice([0,1,2,3,4,5,7,9,10,16,32,40,42,45,48,57,61,65,97,110,123,lo,hi,hi-1,lo+1,random.randint(lo,hi),random.randint(0,12),random.randint(0,12)])))
def gen(u, t, d=0):
    if t in pk.INTS: return num(t)
    if t == "byte": return random.randrange(256)
    if t == "bool": return random.random() < .5
    if t == "unit": return None
    if isinstance(t, tuple):
        if t[0] == "Array": return [gen(u, t[1]) for _ in range(t[2])]
        if t[0] == "HeapArray": return pk.Hp([gen(u, t[1]) for _ in range(random.randrange(0, 9))])
        if t[0] == "span":
            n = random.randrange(0, 20); return pk.Sp([gen(u, t[2]) for _ in range(n)], 0, n, None)
        if t[0] == "ref": return pk.Ref([gen(u, t[2])], 0)
        if t[0] == "Option": return pk.Sm("None", [None]) if random.random() < .3 else pk.Sm("Some", [gen(u, t[1])])
        if t[0] == "Result": i = random.randrange(2); return pk.Sm(("Ok","Err")[i], [gen(u, t[1+i])])
        raise Skip
    if t in u["structs"]: return pk.St(t, {f: gen(u, x) for f, x in u["structs"][t]})
    if t in u["sums"]: v, p = random.choice(u["sums"][t]); return pk.Sm(v, [gen(u, p) if p else None])
    raise Skip
def go():
    for p in sys.argv[1:]:
        u, errs, _ = pk.load(p)
        for n, f in u["fns"].items():
            if n == "main" or not f["b"]: continue
            seen = set()
            for _ in range(400):
                try: a = [gen(u, t) for _, t in f["ps"]]
                except Skip: break
                i = pk.I(u, limit=3000)
                try: i.call(n, a)
                except pk.Fault as e: seen.add(str(e))
                except (pk.Stop, RecursionError): pass
            for e in sorted(seen)[:4]: print(os.path.basename(p), n, e)
    print("fuzz done")
threading.stack_size(512*1024*1024); t = threading.Thread(target=go); t.start(); t.join()
