"""直した条件3（#2547 のC裁定、8091781269 の次）：1回の変更で消える確認と、同じ変更で読み直しになる確認を比べる。
count.py の数を使う。本体を変えた時は、その関数の全部を見直す上限で数える。引数なし。"""
import math
from count import CALL, A, B, C, D, human
rows = []
for t in CALL:
    d = sum(sum(x[2:5]) for x in D[t]); left = sum(sum(x[2:5]) for x in D[t] if not x[5])
    rows.append((t, "移した関数の本体", C[t][0] + d, left))
# 宣言済みの関数の呼出しを1か所足す：Cでは、その1か所の「渡し」。Pankでは一覧が変わらなければ0
rows += [("z12", "呼出しを足す（fputc）", 1, 0), ("z24", "呼出しを足す（read）", 1, 0), ("269", "呼出しを足す（mbrtowc）", 3, 0)]
# 呼び先（製品のC）の本体：Cでもその約束を読み直す。Pankは、宣言、間の薄いC、一覧に載る入口の約束
rows += [("z24", "呼び先 gz_error の本体", human("w"), human("w") * 2 + 3), ("z20a", "呼び先 gzclose_r の本体", human("x"), human("x") + B["z20a"])]
print("題材\t変更\t消える確認（Cなら読む）\t読み直しになる確認（Pankで残る）\t条件3")
for r in rows: print(*r, "満たす" if r[2] > r[3] else "満たさない", sep="\t")
print("\n題材\t初めに1度だけ増える確認\t本体の変更1回の差\t上回るまでの本体の変更\t上流で本体が変わった回数（2016年から、K&Rの書き換えを除く）")
UP = {"z12": "2", "z24": "6（うち、Pankの中が変わるのは3）", "269": "未測定", "z20a": "0", "z20b": "1"}
for t, what, x, y in rows[:5]:
    a, b = map(A, CALL[t]); once = max(0, b - a + B[t]); print(t, b - a + B[t], x - y, math.ceil(once / (x - y)), UP[t], sep="\t")
