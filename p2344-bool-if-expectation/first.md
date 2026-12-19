## P REPAIR FIRST · p13_bool の原本と旧期待

元 Draft HEAD `64c6c071eaecac9833606ff5c180d032f23134cd` の Clang と GCC Release は各1600/1601。両方の元ログを保存し、失敗は `p13_bool.unit` のみと確認しました。Clang 再現ビルドの同じテストでも、原本 `if(true){unit}else{unit}` は公開 source-fragment CHECK 0 を返し、旧テストが要求する CHECK 1／`P3-UNKNOWN-BINDING` と不一致です。原本24 bytes、SHA-256 `eda1f569800aa55ee3ea15eba0eb281edfc8c2e811c9a2deb7d5943b9bf1ce82`。[Clang 原ログ](https://github.com/wakairo/NewLang_Compiler/actions/runs/50485468387/job/155776439780) · [GCC Release 原ログ](https://github.com/wakairo/NewLang_Compiler/actions/runs/50485468387/job/155776439764)

§6.2 と §27.4 の正例として、原文をそのまま通常入口で包んだ CHECK と同一の通常／名前付き C17、strict Clang O0/O2 native が成功。`false` の対応形も同じ層に到達し、別値を返す両分岐で 19 と 97 を実行時に確認しました。`u8`／`unit` 条件は `P13-IF-CONDITION`、未束縛 `True` と未定義名を含む腕は `P3-UNKNOWN-BINDING`。拒否時の標準出力はゼロで、既存・未作成の名前付き出力を保全しました。

影響内の旧期待を検索。P2331 の凍結原本のコメントには旧診断が残りますが、現行 runner は既に正例として実行し、到達も確認しました。P2007 の `branch-from-literal-bool` は元の source と診断で `P3-UNKNOWN-CALLEE` を再確認。診断は条件の `true` より前にある guard 側の callee を指します。公開 source-fragment と限定 expression-fragment の入口差、および名前・数値変換などの負例を維持します。
