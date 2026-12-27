"""check.py FILE...: slip check, then run main() if there is one."""
import sys, threading, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pk
def go():
    bad = 0
    for p in sys.argv[1:]:
        n = os.path.basename(p)
        try:
            u, errs, uses = pk.load(p)
        except pk.E as e: print(n, "SYNTAX", e); bad += 1; continue
        if errs:
            print(n, "STATIC", *errs[:12], sep="\n   "); bad += 1; continue
        if "main" not in u["fns"]: print(n, "ok (no main)", uses); continue
        i = pk.I(u)
        try: i.call("main", []); print(n, "ok", f"alloc={i.allocs} free={i.frees} live={len(i.live)}", uses)
        except (pk.Fault, pk.Stop) as e: print(n, "RUN", e); bad += 1
    print("problems:", bad)
threading.stack_size(512*1024*1024); t = threading.Thread(target=go); t.start(); t.join()
