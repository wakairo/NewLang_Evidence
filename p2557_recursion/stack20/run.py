"""Pankの再帰が、ガードページを飛び越すか（#2557、第20回）。
  python3 run.py NEWLANGC guard_probe.cのある場所 Cコンパイラ...
1段に `Array<u64,1000>` を1つ持つ再帰を6段、16 KiBのスタックで動かす。再帰の上限は既定の1 MiBなので、先にスタックが足りなくなる。"""
import os, subprocess, sys, tempfile
T = """fn put(a: span<write,u64>, x: u64, i: usize) -> unit { if (i < len(a)) { store(element(a, i), x); } else { unit } }
fn pick(a: span<read,u64>, i: usize) -> u64 { if (i < len(a)) { read(element(a, i)) } else { u64(0) } }
fn down(x: u64, i: usize, n: usize) -> u64 { let a = Array<u64,1000>{%s}; loan_write(a) { |w| put(array_span(w), x, i) }; let r = if (n == usize(0)) { x } else { down(x, i, n - usize(1)) }; let v = loan_read(a) { |w| pick(array_span(w), i) }; if (v < r) { v } else { r } }
export(c) fn big(x: u64, i: usize) -> u64 { down(x, i, usize(5)) }
""" % ",".join(["u64(0)"] * 1000)
k, probe, *ccs = sys.argv[1:]; k = os.path.abspath(k); probe = os.path.abspath(probe)
with tempfile.TemporaryDirectory() as d:
    open(d + "/r.nl", "w").write(T); subprocess.run([k, "--emit-c-library", "r", "r.nl"], cwd=d, check=True)
    for cc in ccs:
        for o in ("-O0", "-O2", "-O3"):
            for p in ("-fno-stack-clash-protection", "-fstack-clash-protection"):
                subprocess.run([cc, "-w", o, p, "-fstack-usage", "-c", "r.c", "-o", "r.o"], cwd=d, check=True)
                frame = max(int(l.split("\t")[1]) for l in open(d + "/r.su"))
                subprocess.run([cc, "-w", o, p, "-I" + probe, "-pthread", "r.o", probe + "/guard_probe.c", "-o", "g"], cwd=d, check=True)
                print(cc, o, p, "frame", frame, *("| %s KiB: %s" % (s, subprocess.run([d + "/g", str(s * 1024)], capture_output=True, text=True).stdout.strip()) for s in (16, 256)))
