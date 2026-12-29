# 第25回 Domain終端候補の全登録と再試験

対象は `b9575be3a15a33a664e8d3190246cafc4bed8dac`、tree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e`。GCC 14.2.0 Debug＋LLVM 23.1.3で全ターゲットを構築した。固定 `newlangc` のSHA-256は `41f2d1f48ec64047eed3e55a0419fd87e01322e739289ba4bcae9ed3fc71572e`。コンパイラのsource identityは `a9f43cb608ce0633d9f7d75b03c41d571ffe907671b9a068ccb60dc697b2b888`。標準CLIの追跡台帳は3,041/3,041。構成、build、台帳、コンパイラ本体の圧縮ファイルを保存した。

初回の標準CTestを3 worker、登録済みの既定時間で全1,478件実行した。実時間4,227.77秒、終了値8。1,467件が成功し、前回ビルドの固定出力ディレクトリに対する `FileExistsError` が10件、`p2011_composed_post_loan_readonly_result_use.integration` の時間切れが1件だった。出力衝突は各試験がコンパイラを起動する前に発生した。初回のconsole、CTestの詳細、登録照合、失敗別の出力を保存した。

全件終了後、登録の引数と初回開始前のmtimeを照合し、実際に衝突した10ディレクトリだけを同一ファイルシステム内へ移した。旧出力の相対パス、サイズ、SHA-256と圧縮アーカイブを保存した。現在の候補の試験結果は `retry-stale-output/` にある。1 workerで10/10が成功した。時間切れは別に1 workerで再実行し、既定90秒のまま47.21秒で成功した。再試験の前後でコンパイラのSHA-256、source identityとCTest登録が一致し、初回成功と再試験成功の登録IDは重複せず合計1,478件になった。

`members.tsv` はこのディレクトリの保存物を列挙する。`previous-run-fixed-output.tsv` は旧出力アーカイブの展開物を列挙する。`tools/check-ctest-receipt.py` は展開した `registry.json.gz` と各consoleの登録IDを照合する。再試験の選択は各 `selection.regex` にある。
