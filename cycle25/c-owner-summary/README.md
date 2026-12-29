# 第25回の所有者直和と本体の参照

対象は保管先の元領域を復元する §18.1c と別に、§26.26a の `HeapArray` の責務を普通の直和の値で渡す形。判定は DI-050 と DI-058 の値境界、§13.5c の呼出し後の状態を KEEP。実装内の要約の範囲だけを計測し、規範と Ledger は変更しない。移転を確認する要約から元の領域や長さの事実を補わず、必要な場合は従来の実体参照に委ねる。 [現行仕様](https://github.com/wakairo/NewLang_Compiler/blob/50d290adcf5f10e3f7ff2edcc987322e85f63063/docs/reference/NewLang_v0_spec.md#2626a-持ち主を運ぶ直和) · [設計履歴 DI-058](https://github.com/wakairo/NewLang_Compiler/blob/50d290adcf5f10e3f7ff2edcc987322e85f63063/docs/NewLang_Design_Intent_Ledger.md#di-058)

基線 Compiler は `50d290adcf5f10e3f7ff2edcc987322e85f63063`。比較した試作は `d4fb2c8471d22db997bcbc6b764a8bfbccc22242`（tree `33faa592369bbee04243d05dbcc2aabcf03d8b72`）。直接の `HeapArray<T>` は既存の `lent_data` で扱っており、型を再確認する試作で観測は動かなかった。既存の結果候補に使う「全体移転できる直和」の型判定を値引数へも使う試作で、旧観測の不足のうち15定義・12本が本体非参照となった。内側に所有積を含む W06 は残る。

観測に使った 550 本は第24回と同一で、当時の公開入力台帳から復元した。観測器を同じ基線へ再適用し、GCC 14.2 Release frontend-only で組み立てた。入力ごとの行は `heap-summary-pair.jsonl.gz` と `owner-sum-summary.jsonl.gz`。このディレクトリを指定して `python3 summarize.py .` を実行すると `counts.tsv` と `changed-definitions.tsv` を更新できる。1649 は本体に呼出しを持つ観測行で、再検査の重複を含む。40→25 は公開ファイルと定義名を組にして数えた値で、G07/V07 の別入力は別に数える。 [550入力・観測器・再現](https://github.com/wakairo/NewLang_Evidence/tree/21a5384f0f6f77146ab573cf5ac21be743325583/cycle24/track-p/measurement) · [40定義の分類](https://github.com/wakairo/NewLang_Evidence/tree/f433519809f2aeaf5e3044ab77cc46a537c64c4e/cycle25_m/classification)

`ordinary-c17.tsv.gz` は通常の C17 CLI での拡張比較。公開Rの固定・重複除外済み1,232 Git blobで、基線と試作の終了値・先頭診断コードの差は0。入力は先頭列の完全なGit blob ID。生成Cの同一性または全入力のnative実行までは測定していない。所有者移転の正例と責務を落とす負例は、試作の `tests/p2596/owner_result.py` で GCC 14 および Clang 23 ASan＋UBSan で独立に実行した。 [1,232入力の固定参照とblob一覧](../c-first-advice/README.md)

Mが先に合法と判定した新規例は、各列で正例10本中6本受理、5本本体不要、4本通常拒否。拒否対照2本も拒否。この試作では正例の分母や結果は動かなかった。 [Mの固定入力](https://github.com/wakairo/NewLang_Evidence/tree/b4482131a5d53a23d190c33b27c33ee2905297a2/cycle25_m/oracle-v2)
