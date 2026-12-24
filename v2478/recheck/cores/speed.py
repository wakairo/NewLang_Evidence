"""範囲と計算の核（ok）の速さ。python3 -I speed.py NEWLANGC CORES OUT.tsv
生成Cと手書きCを別の翻訳単位にし、同じ入力を交互に21回測る。比は Pank ÷ C の中央値。1と2をまたぐ差は、下の幅も見る。"""
import pathlib, statistics, subprocess, sys, tempfile

N, R, O = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
CASES = {  # 名前: (C関数, 型, 呼出し, 計算の種)
    "CVE-2005-0490": ("take", "_Bool", "(uint8_t *, const uint8_t *, size_t)", "(a, b, 4 + (k & 3))"),
    "CVE-2006-1061": ("packet", "_Bool", "(uint8_t *, const uint8_t *, size_t)", "(a, b, 6 + (k & 7))"),
    "CVE-2016-8620": ("digits", "size_t", "(uint8_t *, uint32_t)", "(a, 10000u + (uint32_t)(k & 1023))"),
    "CVE-2016-8617": ("room", "size_t", "(size_t)", "(k & 1023)"),
    "CVE-2017-9502": ("strip", "_Bool", "(uint8_t *, const uint8_t *, size_t, size_t)", "(a, b, 8 + (k & 3), 3)"),
    "CVE-2018-1000120": ("cut", "_Bool", "(uint8_t *, size_t, size_t)", "(a, 8 + (k & 7), 1 + (k & 3))"),
    # C は終わりの0まで読み、Pank は長さを受け取る。入力の終わりを同じにして呼ぶ（契約が違うので参考）
    "CVE-2017-7407": ("marks", "size_t", "(const char *)", "((char *)s + (k & 1))", "(const uint8_t *, size_t)", "(s + (k & 1), 7 - (k & 1))"),
    "CVE-2025-9086": ("has_slash", "_Bool", "(const char *)", "((char *)s + (k & 1))", "(const uint8_t *, size_t)", "(s + (k & 1), 7 - (k & 1))"),
}
rows = ["不具合\t最適化\t比の中央値\t比の幅（10〜90%）\tCの1回(ns)"]
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    for cve, (fn, ret, args, call, *own) in CASES.items():
        pargs, pcall = own or (args, call)
        subprocess.run([N, "--emit-c17-to", str(t / "p.c"), str(R / cve / "ok.nl")], check=True, capture_output=True)
        gen = (t / "p.c").read_text().replace("static " + ret + " nl_fn_10(", ret + " core_fn(").replace("static " + ret + " nl_fn_11(", ret + " core_fn(").replace("= nl_fn_10(", "= core_fn(").replace("= nl_fn_11(", "= core_fn(").replace("int main(void)", "int unused_main(void)")
        assert gen.count(ret + " core_fn(") == 2, cve
        (t / "p.c").write_text(gen)
        (t / "c.c").write_text((R / cve / "ok.c").read_text().split("// ---- main")[0])
        (t / "m.c").write_text(f"""#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <time.h>
#include <stddef.h>
{ret} {fn}{args};
{ret} core_fn{pargs};
static uint8_t s[9] = "a%bc%b\\0", a[16], b[16] = {{9, 8, 7, 6, 5, 4, 3, 2, 1}};
static double now(void) {{ struct timespec s; clock_gettime(CLOCK_MONOTONIC, &s); return (double)s.tv_sec * 1e9 + (double)s.tv_nsec; }}
int main(void)
{{
    size_t n = 3000000, u = 0;
    for (int r = 0; r < 21; r++) {{
        double t0 = now();
        for (size_t k = 0; k < n; k++) u += {fn}{call};
        double t1 = now();
        for (size_t k = 0; k < n; k++) u += core_fn{pcall};
        double t2 = now();
        printf("%f %f\\n", (t1 - t0) / (double)n, (t2 - t1) / (double)n);
    }}
    return u == 1;
}}
""")
        for o in ("-O2", "-O3"):
            subprocess.run(["gcc-14", "-std=c17", o, "-falign-functions=64", "-falign-loops=32", *(str(t / x) for x in ("p.c", "c.c", "m.c")), "-o", str(t / "x")], check=True)
            v = [tuple(map(float, l.split())) for l in subprocess.run([str(t / "x")], capture_output=True, text=True, check=True).stdout.splitlines()]
            q = sorted(p / c for c, p in v)
            rows.append(f"{cve}\t{o}\t{statistics.median(q):.2f}\t{q[2]:.2f}〜{q[18]:.2f}\t{statistics.median(c for c, _ in v):.2f}")
O.write_text("\n".join(rows) + "\n")
print("\n".join(rows))
