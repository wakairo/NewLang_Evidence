# 第15回の結果（#2548、2026-12-26）

候補は、統合した版 `26e6c8cb9917fd65ee07adc47cc69a6734a15cf9`（PR 2551）。比べた相手は main `3ec29202994b3732206a35dd55a0ecbad39bdb26`。どちらもReleaseで、コンパイラの前半だけを組み立てた。
集合と線は、候補のPRが開く前に固定した物（`../cycle15-sets/`）。`operator_after.py` と、名前の突き合わせ（`admitted.py`）だけは、Cの依頼で後から足した。

| ファイル | 中身 |
| --- | --- |
| `ret-public.md`、`ret-hidden.md` | くり返しの中の `return`・`break`・旗。非公開の半分は合計と診断の分布だけ |
| `styles.md` | 書き方だけで判定が割れるか |
| `rules.md`、`uncalled.md` | 5組の規則、`main` を空にした数え方 |
| `opaque.md`、`toc-nl.md`、`toc-ret.md`、`small.md` | 検査を通った物が必ずCになるか |
| `left.md`、`pairs.md` | 仕様との差分の表（`../cycle15-gaps/`）の数え直し |
| `identical.md` | 既存の例と全部の集合を、mainと1本ずつ比べた物 |
| `operator-after.txt` | `}` で終わる式の後の演算子 |
| `admitted.txt` | 古い試験の「断る」から「動かす」へ移った例 |
| `mutate.txt` | 正しい例を少し壊した乱数（種1502） |
| `times.md`、`times-cycle15.md` | 検査の時間（前の集合の4分の1、今回の集合の全部） |
| `parts-e82029bb-28b1861d.md` | 統合する前の2つ（PR 2551 の `e82029bb`、PR 2552 の `28b1861d`）。統合した版が届いた時に止めたので、前の集合の途中まで |
