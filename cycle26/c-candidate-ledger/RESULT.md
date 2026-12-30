# 第26回　採用前の台帳差分照合

第26回の開始台帳は109行。候補 [#2645](https://github.com/wakairo/NewLang_Compiler/pull/2645) の production と同一の固定 `cbb8e8b079eebb548131360d2cd2d3d093bbd01b` を用い、GCC14 Debug frontend-only CLI（SHA-256 `871d7c48952eb13417004fa3e793e737422b01a9abab75f48f13bab1bccacf03`）で公開原本9本の通常CHECKと名前付きC17を照合した。固定の `.nl` 入力は [助言役が保存した元の集合](https://github.com/wakairo/NewLang_Evidence/tree/670e20b610de4e2890e234fa75a28b5d4037e07c/advisor-probes/compiler-569d7452)。3本の拒否では既存出力の内容、inodeとmtimeを照合した。 [個票](candidate-ledger.tsv)

採用される場合は、既知Domainの `e2`、普通の実ownerを包む `d_wrap`、複数payload variantの `01/03` の3行を完了へ移す。証明済み条件での原本11と一つの条件付き確保による原本09は両入口に到達した。二つを同時に保持する原本10・動的条件の13と、09のinline MATCH派生は残るため、これらの合成を含む2行は引き続き修復対象とする。両原本のnativeと負例はPの固定証拠にある。 [Pの固定実行](https://github.com/wakairo/NewLang_Evidence/tree/5d73796df8ce6bd8738a1513bed0a5369e43b23d/cycle26/p-owner-sums/factory) · [inline MATCH残差](https://github.com/wakairo/NewLang_Evidence/tree/fc2889bee028de0664c488aca4fd2851920138db)

修復の残り4行は、確保の条件付き結果の一般化、拒否時の実owner返却の一般化、`06` の直接helperによる実旧値の取り出し、旧§18.1cの非実行腕での全体分解。§18.1c旧例は非実行Held腕で `P5-AGGREGATE-VALUE-UNSUPPORTED` のまま。独立のroot・grant対応は #2270。開始台帳の合計を保つと、候補の内訳は完了102、修復4、未裁定errata 0、許容精度1、Deferred 1、保証根拠不足1。19定義は将来の本体なし方式への互換性対照に保持する。
