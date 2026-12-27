# 旧C17経路の撤去、第17回（#2476、Track P）

- `removal-wip.patch`：撤去の作りかけ（PR 2575 の ed44547f に PR 2566 の 3a81021b を合わせた版への差）。4つの入口、専用の出力器、CHECKの側の専用の検査を消した。試験は直していないので、このままでは採れない。
- `nonlivetail63.tsv`：`LiveTail` を使わないのに、撤去で生成Cの文字が変わる原本63本。確保を1回ずつ失敗させて動かした回数と、Cの行数。
- `assume-fix.patch`：`--contracts=assume` で新しく断られる42本を直す試作（`removal-wip.patch` の上）。
- `tools/swc.py A B`：追跡している `.nl` 全部で、判定、生成Cの文字、メッセージを、既定、`--check`、`--contracts=assume` の3通りで比べる。Compilerのcheckoutで流す。
- `tools/other.py B`：`LiveTail` を使わない原本で差が出た物を、両方のCで動かして比べる。両方がリンクできない時も「同じ」と数えるので、`nonlivetail63.tsv` は別に、全部がビルドできたことを確かめて作った。
- `tools/pe.py`、`fn.py`、`blank.py`：消す時の道具。`own*.py`、`addrows.py`：`if` の両腕が同じ持ち主を返す形（PR 2575）の調べ。
