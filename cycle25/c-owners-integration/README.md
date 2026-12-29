# 第25回の所有者関連の初回統合試験

固定した私有試作は Compiler `ee550f84d35920f92bc45038e89c9b698bb1bf44`、tree `8b7d48c3dfd786ba095328cb20fa3c47cf66aa01`。基線の実main `34a0c9efbb37f42fcb3c612f00dcac343d179876` に対し、診断候補 `f315261a`、§18.1c候補 `be91af38`、ループ候補 `80697848`、所有者直和の値引数要約 `d4fb2c84` を組み合わせた。

GCC 14.2 Debug frontend-only の通常CLI SHA-256 は `755ed269f091e96cbd215368a27ab7db26fbeb17fe9e58e07d5fc90c649de133`。同じ観測用patchを加えたCLIは `d4f4a7943cc312741cbbe70d10b354f6a4d134a77401743e8fc06feb2751594a`。 `holding.py`、`owner_continue.py`、`owner_result.py` は通常CLIを対象とするGCC 14通常およびClang 23 ASan＋UBSanの実行で全て成功。 [観測器の固定patch](https://github.com/wakairo/NewLang_Evidence/blob/21a5384f0f6f77146ab573cf5ac21be743325583/cycle24/track-p/measurement/published-observer.patch.gz)

Mが先に合法と固定した10本のうち、7本は本体なしで完結、2本は本体参照で受理、1本は通常拒否。元の合格6本に `letter_case`・`two_scopes`・`refresh_gauge` が加わった。受理9本は通常C17とGCC 14・Clang 23 ASan＋UBSanの18 native実行に全て成功した。 `sealed_carry` はループに届く前の `finish_permit` の署名でprecision拒否。責務を残す対照とDeferredのHeapArrayループ対照も拒否。 [独立固定入力](https://github.com/wakairo/NewLang_Evidence/tree/b4482131a5d53a23d190c33b27c33ee2905297a2/cycle25_m/oracle-v2)

追加の交差試験は `composed/expected.md` に先に予測を記した。実 `ptr`・`Allocation`・`LifetimeDomain` を持つ既知の `Held` の無変更Continue・Break運搬と、保持を失う負対照はともに `P14-LOOP-PRECISION`。CHECKと名前付きC17の終了値は全て3、名前付き出力は元のセンチネルと同一。受理を期待した原本も拒否された第一報として保存した。
