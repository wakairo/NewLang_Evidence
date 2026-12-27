"""repeat.py WORKDIR NEWLANGC_A NEWLANGC_B ID...: check-only time, five runs each, taken in turn."""
import sys, subprocess, time, statistics
w, a, b, *ids = sys.argv[1:]
for i in ids:
    t = {a: [], b: []}
    for _ in range(5):
        for c in (a, b):
            s = time.time(); subprocess.run([c, "--check", f"{w}/{i}.nl"], capture_output=True); t[c].append(time.time() - s)
    print(i, *(f"{statistics.median(t[c]):.3f} ({min(t[c]):.3f}-{max(t[c]):.3f})" for c in (a, b)))
