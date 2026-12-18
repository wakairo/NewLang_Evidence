## P ACTUAL · #2320

C RELEASE の Issue 本文と [C 選定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7830846909) を確認しました。保護 main と独立した P 作業ツリーを以下の commit で照合済みです。

- HEAD `8e47a55bd2d4e5b4cd5a45f67a2b19e3a112f1f7`、tree `8451779a784fa8903e684b48ec70a606c7ae732c`
- 順序付き parents `045f73826a62e121498523fb2580f7cc6b42ff98` → `e213bee4f8fe283fcd405e7c3e91f28a32536b6d`

Compass と CURRENT_SPEC から Pank Minus 0.8 の §§18.1、19.1、26.2–5、26.9–12 を確認。独自の正負対照と P791 の旧期待を無変更 main で測り、編集前 FIRST を固定します。production の編集は独立 R #2319 の匿名基点 FINAL を個別 GET した後に始めます。実際の variant、同じ型・world での active payload と Copy、通常 C17 の実行を照合し、対象外の組合せは既存の安全な境界を保ちます。
