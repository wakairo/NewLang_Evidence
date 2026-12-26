"""RULES.md の A〜D を、題材ごとに数える。引数なし。z20 の「後」は、段階3の案で書いたとみなした見込み。"""
import pathlib
P = pathlib.Path(__file__).resolve().parents[2] / "v2536/promises"
def sites(t, k): return sum(l.split("\t")[2] != "->" for l in (P / f"{t}.{k}.tsv").read_text().splitlines())
# 呼び先の約束。r/w=read/write のポインタ、v=値だけ、x=解放する（ポインタ）、c=解放する（番号など、番地でない物）
def human(a): return 2 if a == "v" else 3 if a == "c" else 4          # 1,5 ／ 1,3,5 ／ 1,3,4,5
def A(s): return sum(human(x.split(":")[1]) for x in s.split())
CALL = {
 "z12":  ("fprintf:w", "fputc:w"),
 "z24":  ("read:w gz_error:w strerror:v", "read:w gz_fd:r gz_start:w gz_would_block:w gz_failed:w gz_at_end:w gz_error:w strerror:v"),
 "269":  ("mbrtowc:w memset:w strchr:r strlen:r snprintf:w memcpy:w mempcpy:w iscntrl:v isprint:v iswprint:v wcwidth:v",
          "mbrtowc:w mbs_restart:w iscntrl:v isprint:v iswprint:v wcwidth:v memset:w strlen:r"),
 "z20a": ("gzclose_r:x gzclose_w:x", "gzclose_r:x gzclose_w:x gz_mode:r"),
 "z20b": ("inflateEnd:x deflateEnd:x free:x gz_error:w close:c gz_zero:w gz_comp:w",
          # 欄の読み6、欄の持ち主を片付ける薄いC 6、直接呼ぶ4、薄いCの中で呼ぶ3
          "gz_mode:r gz_size:r gz_err:r gz_fd:r gz_skip:r gz_direct:r "
          "gz_free_out:w gz_free_in:w gz_free_path:w gz_inflate_end:w gz_deflate_end:w gz_clear_error:w "
          "free:x gz_zero:w gz_comp:w close:c inflateEnd:x deflateEnd:x gz_error:w"),
}
B = {"z12": 4, "z24": 6, "269": 5, "z20a": 5, "z20b": 5}   # 前の表。z20 は gzclose を呼ぶ5か所（mmap の版は組み立てない）
C = {t: (sites(t, "before"), sites(t, "after")) for t in ("z12", "z24", "269")} | {"z20a": (2, 0), "z20b": (16, 6)}
# D：関数 資源 移り 出口 失効 、段階3の案（欄の持ち主は扱わない）で 機械 になるか
D = {"z12": [], "z24": [], "269": [],
 "z20a": [("gzclose", "file", 3, 1, 2, 1)]}
D["z20b"] = D["z20a"] + [(f, r, 1, 2, 1, int(r == "state")) for f in ("gzclose_r", "gzclose_w") for r in ("state", "out", "in", "path", "strm", "fd")]
# 呼ぶ側の関数の、gzFile の D（C のまま）
CALLER = [("test_gzio 1つ目", 3, 1, 1), ("test_gzio 2つ目", 3, 1, 1), ("gz_compress", 1, 1, 1), ("gz_uncompress", 1, 1, 1), ("file_uncompress", 4, 1, 2)]
if __name__ == "__main__":
    print("題材\t宣言の時に1度(A) 前\t後\t変えるたび(C) 前\t後\t変えるたび(D) 前\t後\t変えるたびの減り\t呼ぶ側に足す(B)\t薄いCの約束を除いたAの後")
    for t in CALL:
        a, b = map(A, CALL[t]); d = sum(sum(x[2:5]) for x in D[t]); e = sum(sum(x[2:5]) for x in D[t] if not x[5]); c = C[t]
        thin = A(" ".join(x for x in CALL[t][1].split() if x.startswith(("gz_", "mbs_")) and x not in CALL[t][0].split()))
        print(t, a, b, *c, d, e, c[0] + d - c[1] - e, B[t], b - thin, sep="\t")
    print("\nz20 を直接呼ぶ関数の中の D（Cのまま残れば消えない。呼ぶ側もPankなら機械）:", sum(sum(x[1:]) for x in CALLER))
    print("\n前の基準の下限（宣言の人の約束 − 消える使う所。入口の約束は0と置く。＋入口は、呼ぶ側がCのまま残る時）")
    low = {"z12": (4 - 2, "外へ書く関数が1つは要る"),
           "z24": (4 - (10 - 3), "read と失敗の知らせを、1つの薄いCにまとめる（その中に使う所が3残る）"),
           "269": (16 - (sites("269", "before") - sites("269", "after")), "今の書き方。下限ではないが、もうマイナス"),
           "z20a": (3 - 0, "呼び先2つを1つの薄いCにまとめる（使う所の2も薄いCに残る）。約束は一番少ない3と置く"),
           "z20b": (4 - 8 - 2 + 4, "free だけを直接宣言して8か所を消し、残りを1つの薄いCに。欄の持ち主まで扱えることが前提"),
           "z20b（欄の持ち主を扱わない、今の案）": (4 - 2 - 2 + 4, "直接消せる free は、状態そのものの2か所だけ")}
    for t, (v, why) in low.items(): print(f"{t}\t{v:+d}\t入口を足すと {v + B.get(t, 5):+d}\t{why}")
