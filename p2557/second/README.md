# 第17回の2回目のmergeの分（break、return だけの形、くり返しの変数、addr）

- `carryfuzz.py NEWLANGC 種 本数`: 同じ本体を、持ち主を外から使う形と、くり返しの変数で運ぶ形で書き、判定と、Clang の ASan/UBSan つきで動かした値を比べる。1,500本で約2分（4コア）。
- `addrfuzz.py`: `addr` の等値を、評価器の答えと比べる乱数。
- `same2.py 旧 新 OUT 集合…`、`nlcmp.py 旧 新 根`: 公開の集合と、追跡中の `.nl` の比較。
- `still-refused-*.nl`: 正しいのに、まだ断る形。`struct` の組直し、新しい `LifetimeDomain` への交代、`HeapArray` の変数、持ち主を持つ `struct` の欄の読み書き。
- `loop-guards.patch`: 守りを外すと見つける試験（Compiler の `98b17644` の上の1 commit `611047d`）。`guards_off.py` は守りを1つずつ外した版を作り、`returns_only.py` は `break` の無い形を版ごとに比べる。
- 落とし穴: `nlcmp.py` は原本のままの `.nl` を見る。`tests/p2476/specialized` は先頭に `struct LiveTail` を足してから検査するので、そこだけの変化はこの比較に出ない（`aa256ea` で実際に見落とした）。
- `gains.py`: `same2.py` の結果から、新しく受理になった物だけを、検査つきのClangで動かす。
