# Track F 第25回 追加照合の事前予測（未実行）

[RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8191005246)。独立端末未接続。実行結果や実入力のハッシュはまだない。

## 所有権 5bca166c4cddc64d53c780bc1cdaad7722109ae0

[固定入力](https://github.com/wakairo/NewLang_Compiler/tree/5bca166c4cddc64d53c780bc1cdaad7722109ae0/tests/p2557/owner-continue) を静的に読んだ。owner-two-root-fields.nl の Continue は各 ptr、grant、life を同じ側に戻し、Break も同じ。左右の値は17と23。owner-swap-field-authorities.nl は Domain 丸ごとの交換で、ptrとgrantだけの誤対応を検査する入力とは異なる。

- owner-two-root-fields.nl の usize(2) を全て usize(3) にし、最後の deallocate 2個を右、左の順に変更する（末尾だけセミコロンなし）。成功時は count=3、17と23、F2 F1。P2507_FAIL=1 は解放なし、2 は F1 のみ。別入力で第2確保失敗腕の deallocate を unit にすると拒否を期待。
- 上記成功版から個別に Continue の左右grantだけを交換、Break 後の k1 の loan_read だけを right_life に変更、k1 の ref_from_ptr を loan 外で使うよう参照を持ち出す。元領域、Domain、貸出し期間の各違反を拒否すること。構文エラーだけでは成立としない。
- Break の代わりに両側の破棄と解放を済ませて return unit する版と、右の解放を落とす版を比較。ループ式は最後に置き、外側の後処理は除く。各退出で責務が消えるかを見る。
- 型付き HeapArray<byte> は同じ長さの異なる2領域と異なる長さの2領域を分ける。中継後の長さ、成功時に移転する実領域、失敗時の未移転分を本体参照と要約で照合。移転済みの再利用と解放漏れは拒否。精度不足で本体に戻った場合は要約成功と数えない。

## Domain b9575be3a15a33a664e8d3190246cafc4bed8dac

[既報](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8190920481) の別Domain先行終了を再構成。成功時 F1、初回失敗は解放なし。live root の側を先に終了する変異は拒否。未選択腕の終了漏れも拒否。

通常CHECKと名前付きC17の前に実入力のSHA-256を記録し、拒否時には既存出力の前後一致を確認する。受理時は生成Cとnativeの確保列を残す。