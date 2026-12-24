# #2468 名前付きpayloadのread loan · Cの追加照合

2026-12-24 00:36 UTCの観測。実装候補 `cef6d5b7888f9e1e85285b70bf46e845fa95aab7`、tree `f5a0052dd2f9cd8559f3ba71b24b8db07e1ceb44`。Pがビルドした frontend-only `newlangc` のSHA-256 `be83a37bbfd06e0dbb9c52126a8970881bef619efc48c3e4cff030a143bc46c1` を実行前後に照合した。候補の公開・採用前の証拠。 [実装の追補RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2468#issuecomment-8013974348)

Cは固定候補の `python3 tests/p2468/run.py <newlangc> /usr/bin/gcc-14 address,undefined` を実行した。正例10形を strict C17 の `-O0` と `-O2` でビルドし、確保成功・失敗の元の解放を合計52実行で照合した。名前付きread loanで実 `u8(83)` を読み、その後に同じ元Domainで読み直す原形と、構造体fieldの対照を含む。生成CのASanとUBSanの報告は0件。7つの既存の目的診断と、指定出力の保全を確認した。 [生ログ](p2468-native-asan-ubsan.log)

独立RのE4b原本は、採用済み`9a483d43`で名前付きpayloadのCHECKまで観測された。ここでの52実行は公開R4を基にした現候補の試験で、独立原本の到達は別途測る。 [固定15件の現行測定](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8013801863)
