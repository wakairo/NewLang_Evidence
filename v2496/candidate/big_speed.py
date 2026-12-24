"""追加の測定（決めた規則の外）：16要素の上限が無くなったので、同じ核を256〜300要素に広げて速さを見る。
python3 -I big_speed.py NEWLANGC CORES OUT.tsv   関数の本体は、配列の大きさの数字だけを変える。元の main も残す。"""
import pathlib, re, statistics, subprocess, sys, tempfile

N, R, O = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
CASES = {  # 名前: (版, C関数, 型, Cの引数, Cの呼出し, Pankの引数, Pankの呼出し)
    "CVE-2005-0490": ("ok", "take", "_Bool", "(uint8_t *, const uint8_t *, size_t)", "(a, b, 240 + (k & 7))"),
    "CVE-2017-9502 ok": ("ok", "strip", "_Bool", "(uint8_t *, const uint8_t *, size_t, size_t)", "(a, b, 240 + (k & 7), 3)"),
    "CVE-2017-9502 alt": ("alt", "strip", "_Bool", "(uint8_t *, const uint8_t *, size_t, size_t)", "(a, b, 240 + (k & 7), 3)"),
    "CVE-2017-7407": ("ok", "marks", "size_t", "(const char *)", "((char *)s + (k & 7))", "(const uint8_t *, size_t)", "(s + (k & 7), 240 - (k & 7))"),
}
grow = lambda t: re.sub(r"\b(16|8)\b", lambda m: "300" if m[0] == "16" else "256", t)
def whole(text):
    """元の main も残す（呼ばない関数は出力されないため）。配列の初期化子は、足りない分を 0 で埋める"""
    def fill(m):
        n = 300 if m[1] == "16" else 256
        first = [x.strip() for x in m[2].split(",")]
        return f"Array<u8,{n}>{{" + ", ".join(first + ["u8(0)"] * (n - len(first))) + "}"
    i = text.index("fn main()")
    return grow(text[:i]) + re.sub(r"Array<u8,(16|8)>\{([^}]*)\}", fill, text[i:])


rows = ["不具合\t最適化\t比の中央値（3回の中央）\t3回の値\tCの1回(ns)"]
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    for name, (kind, fn, ret, args, call, *own) in CASES.items():
        d = R / name.split()[0]
        pargs, pcall = own or (args, call)
        text = (d / f"{kind}.nl").read_text()
        (t / "p.nl").write_text(whole(text))
        r = subprocess.run([N, "--emit-c17-to", str(t / "p.c"), str(t / "p.nl")], capture_output=True, text=True)
        if r.returncode:
            rows.append(f"{name}\t-\t通らない\t{r.stderr.strip()[-120:]}\t-")
            continue
        gen = re.sub(rf"static {ret} (nl_fn_\d+)\(", rf"{ret} core_fn(", (t / "p.c").read_text()).replace("= nl_fn_10(", "= core_fn(").replace("= nl_fn_11(", "= core_fn(").replace("int main(void)", "int unused_main(void)")
        assert gen.count(ret + " core_fn(") == 2, name
        (t / "p.c").write_text(gen)
        c = (d / "ok.c").read_text().split("// ---- main")[0]
        (t / "c.c").write_text(re.sub(r"\b(uint(?:8|16|32)_t)\b|\b(16|8)\b", lambda m: m[1] or ("300" if m[2] == "16" else "256"), c))
        (t / "m.c").write_text(f"""#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <time.h>
#include <stddef.h>
{ret} {fn}{args};
{ret} core_fn{pargs};
static uint8_t s[1100], a[2048], b[2048];
static double now(void) {{ struct timespec x; clock_gettime(CLOCK_MONOTONIC, &x); return (double)x.tv_sec * 1e9 + (double)x.tv_nsec; }}
int main(void)
{{
    size_t n = 20000, u = 0;
    for (size_t i = 0; i < 240; i++) s[i] = i % 11 == 3 ? '%' : i % 11 == 4 ? 'b' : 'x';
    for (int r = 0; r < 21; r++) {{
        double t0 = now();
        for (size_t k = 0; k < n; k++) u += {fn}{call};
        double t1 = now();
        for (size_t k = 0; k < n; k++) u -= core_fn{pcall};
        double t2 = now();
        printf("%f %f\\n", (t1 - t0) / (double)n, (t2 - t1) / (double)n);
    }}
    return u != 0;
}}
""")
        for o in ("-O2", "-O3"):
            subprocess.run(["gcc-14", "-std=c17", o, *(str(t / x) for x in ("p.c", "c.c", "m.c")), "-o", str(t / "x")], check=True)
            runs = [[tuple(map(float, l.split())) for l in subprocess.run([str(t / "x")], capture_output=True, text=True, check=True).stdout.splitlines()] for _ in range(3)]
            med = [statistics.median(p / c for c, p in v) for v in runs]
            rows.append(f"{name}\t{o}\t{statistics.median(med):.2f}\t{'、'.join(f'{x:.2f}' for x in med)}\t{statistics.median(c for v in runs for c, _ in v):.0f}")
O.write_text("\n".join(rows) + "\n")
print("\n".join(rows))
