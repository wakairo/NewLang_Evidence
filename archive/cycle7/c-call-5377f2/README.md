# 通常関数境界の修復候補（Track C）

NewLang_Compiler `5377f2cf6e3c21eb0f9ee04bd9470cf09aa9f762`、tree `b21ba9d1eba4f7f56687e1dd6c61b82d3ae7a4a4`。通常の値移転用の世界に、既存の専用 receiver・producer・custody の検証済み入口を含めていたため、関数の判定を絞った。専用の `live_tail_handoff` と `typed_owner` で観測した旧失敗は先行候補の結果として保全した。 [公開前の回帰報告](https://github.com/wakairo/NewLang_Compiler/issues/2463#issuecomment-8010695406)

- C の独立 checkout における GCC 14.2.0 Debug、frontend-only、ASan のビルドで、`live_tail_handoff` と `p2463` は合わせて4登録、`typed_owner` は5登録とも成功した。 [関数と専用引き継ぎの4登録](c-targeted-ctest.log) · [専用所有者の5登録](c-typed-owner.log)
- 同じコンパイラによる原本・直接形・既存 helper 形・中間形のC17は strict GCC 14.2.0 O0/O2 で実行できた。各7条件で予測した実値、確保結果、解放列が全56件一致した。 [行別の実行](c-native.json) · [明示 Domain 借用と中間関数の数](../c-call-6ff274a/README.md)
- ASan の通常 CLI で、確定した追跡入力の終了コードと先頭診断は2,393/2,393件で一致した。経過時間は並行作業時の83.549秒。 [コーパス出力](c-asan-corpus.log)
- P は専用引き継ぎの原形、改名形、読取りを省いた形を、GCC O0/O2 と確保結果3条件で比較し、18/18件で元の解放を確認した。 [専用引き継ぎの正常実行](repair-handoff-native-positive.log)
- P の GCC 14.2 Debug、LLVM 23.1.3 の全件は1,706/1,706件が成功し、経過1,947.95秒だった。先行候補で失敗した4登録もすべて通過した。 [公開前の全件ログ](p-full-gcc-ctest.log)
- 旧構成で別に登録される T991 の承認済み合成試験2件は、同じ修復候補の別ビルドで2/2通過した。 [T991の実行](p-t991-ctest.log)
- B が修復候補を段階Cの直前基点として測定し、現 main、先行候補と4,000行全20列で一致した。正例670件の生成C17と非空の生ログ3,167件は両比較で同一。 [直前基点の両比較](b-pre-stage-c-comparison.json)

この SHA は通常の Draft PR #2470 に公開し、同一候補を独立 R と F に指定しました。 [公開PR](https://github.com/wakairo/NewLang_Compiler/pull/2470) · [Rの指定](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8011762553) · [Fの指定](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8011763804)
