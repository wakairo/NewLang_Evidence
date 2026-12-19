## P REPAIR FIRST · 公開 source-fragment

公開 C API だけを呼ぶ P 自作対照を保護 main `2b76722` と初版 `9237990` に同じバイトでリンクして測定。両入力は parse 成功。初版は Bool literal root（kind 61）を返す一方、`nl_semantic_check_source_fragment` は両方 `NL_CHECK_INTERNAL_ERROR`（6）で artifact・診断なし。基点は普通名 root（kind 3）に対し `NL_CHECK_SEMANTIC_ERROR` と `P3-UNKNOWN-BINDING`。いずれも失敗時 context 不変。原因は CHECK_SOURCE の root 列挙漏れ。下流の共通 Bool 値生成は通常 CLI と同じ入口を使える。

`u8(73)` は両版で真の scalar artifact、`True` は未束縛名、`true()` は未定義 callee として従来どおり。P2 の式 API は引き続き普通名として解析し、両綴りを診断付きで拒否。修復では公開 source-fragment の root 資格を一箇所で揃え、両値の厳密な型・値、登録済み別名、拒否の rollback と割当失敗を確認します。元対照・raw・診断を保全しました。 [CHANGES REQUIRED](https://github.com/wakairo/NewLang_Compiler/issues/2344#issuecomment-7866676691)
