"""4つの版の速さ（-O3、SSEなし、確認込み、公開の入口から）。  speed.py NEWLANGC DIR
コードの並び方で時間が変わるので、並べ方を4通り変えて組み立て、版を入れ替えながら5回ずつ流し、並べ方ごとの最小の、中央の値を取る。"""
import collections, pathlib, re, statistics, subprocess, sys, tempfile
N, D = sys.argv[1], pathlib.Path(sys.argv[2]).resolve()
HERE = pathlib.Path(__file__).resolve().parent
LAYOUTS = ["", "-falign-functions=64", "-falign-functions=32 -falign-loops=32", "-falign-functions=64 -falign-loops=64"]
run = lambda *a: subprocess.run(list(map(str, a)), check=True, capture_output=True, text=True).stdout


def rolled(s):
    """C0 の、8回の手の展開だけをやめた版（K8）"""
    a = s.index("    /* find non-printable char within the next 8 bytes"); b = s.index("#endif\n    for (;; ++buf) {", a)
    return s[:a] + s[b:]


with tempfile.TemporaryDirectory() as w:
    w = pathlib.Path(w)
    src = {"C0": D / "c0/picohttpparser.c", "C1": D / "c1/picohttpparser.c"}
    (w / "rolled.c").write_text(rolled(src["C0"].read_text())); src["C0 展開なし"] = w / "rolled.c"
    inc = {}
    for v in ("p1", "p2"):
        for kind in ("", " 入口の確認なし"):
            d = w / (v + ("x" if kind else "")); d.mkdir()
            run(N, "--emit-c-library", d / "pank", D / v / f"{v}.nl", "--c-header", D / v / "phr_out.h")
            if kind:  # 使い方ではなく、原因を分けるため
                t, n = re.subn(r"\n +if \((?:[^;{}]|\n)*?\)\n +nl_refuse\([^;]*;", "", (d / "pank.c").read_text()); assert n > 5
                (d / "pank.c").write_text(t)
            (d / "lib.c").write_text(f'#include "{D}/{v}/entry_{v}.c"\n#include "pank.c"\n#include "pank_extern.c"\n')
            src[v.upper() + kind], inc[v.upper() + kind] = d / "lib.c", [f"-I{d}", f"-I{D / v}"]
    src["C0 SSE4.2"] = src["C0"]
    for cc in ("gcc-14", "clang-18"):
        best = collections.defaultdict(dict)  # [版, 入力][並べ方]
        for l, layout in enumerate(LAYOUTS):
            for v, s in src.items():
                run(cc, "-std=gnu17", "-O3", "-w", *layout.split(), *(["-msse4.2"] if "SSE" in v else []), f"-I{HERE}", *inc.get(v, []), HERE / "speed.c", s, "-o", w / f"t {v}")
            for _ in range(5):
                for v in src:
                    for r in run(w / f"t {v}").splitlines():
                        name, t = r.split("\t")
                        best[v, name][l] = min(best[v, name].get(l, 1e18), float(t))
        names = list(dict.fromkeys(n for _, n in best))
        mid = {k: statistics.median(t.values()) for k, t in best.items()}
        print(f"\n{cc}（C1 を1とした比。かっこは並べ方4通りの幅。C1 はナノ秒）\n\n| 版 | " + " | ".join(names) + " | 中央の値 |\n| --- |" + " ---: |" * (len(names) + 1))
        print("| C1（ナノ秒） | " + " | ".join(f"{mid['C1', n]:.0f}（{min(best['C1', n].values()):.0f}–{max(best['C1', n].values()):.0f}）" for n in names) + " | |")
        for v in src:
            if v != "C1":
                q = [[best[v, n][l] / best["C1", n][l] for l in range(len(LAYOUTS))] for n in names]
                print(f"| {v} | " + " | ".join(f"{mid[v, n] / mid['C1', n]:.2f}（{min(x):.2f}–{max(x):.2f}）" for n, x in zip(names, q)) + f" | **{statistics.median(mid[v, n] / mid['C1', n] for n in names):.2f}** |", flush=True)
