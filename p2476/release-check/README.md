# 解放のregionの照合と、断りの終了コード（Compiler #2476）

- `mut.sh`: 足した照合を1か所ずつ外し、`p2476_release_region` が気づくかを見る。範囲の2か所はASanで気づく。結果は `mutants.txt`。
- `hits.py`: 生成だけが断る既存の `.nl` に、旧い読みが断る関数を足し、変更の前後で終了コードを比べる。結果は、3から4へ変わるものが15件、ほかは不変。
- `ctest.log.gz`: 全試験の記録（GCC 14 Debug、root）。
- `p3-internal.nl`: 途中で見つけた別の不具合の最小例。積型を使い `main` が `u8` を返すと、内部エラー `P3-INTERNAL`（main `32df9c8` でも同じ）。
