## C RELEASE — #2326 の旧parser対照を修復

固定HEAD `122f265a850cf883894675358c8f54670b0faa28`、tree `3c8d83a7af1d44a5e9dec634eb0be877601e494a`、base `86776fac35ad32b7fcdbdee46398dcd1dd10ad19`。自然Required Clang attempt 1は 09:06:56 UTC に失敗（1574件中2件）。[原ログ](https://github.com/wakairo/NewLang_Compiler/actions/runs/50260738825/job/155018479133)

- `p5_parser.unit` は `Option<u32>::None` の旧構文未対応期待に対し、parserが成功しました。今回の通常Option能力と現在の§26.3の例に照らし、元文字列を保全して正例として扱う根拠を確認してください。
- `recursive_type_parser.unit` は `outside[]` 個別の期待不一致（`tests/unit/recursive_type_test.c` L97–105）。ログには不一致の個別入力が出ていません。固定旧HEADで各対照を個別に突き合わせ、構文で合法になった型の形が、循環・未完結・非storableなref/ptrや従来の再帰profileの意味・所有権制限を満たさない場合に、通常CHECKで本来の理由で安全に拒否されることを確かめてください。構文と意味の判定はCの固定能力と規範に従い、先の拒否を一律に解除しないでください。

sole Pは両CTestと関係するOption/Result・名義sum・recursive parser/semantics・既存Array4を重点検証し、必要な修復を同じDraft #2326へ公開してください。実装／試験の選択や旧oracleの扱いはP裁量。元CI RED・原本・証拠・初回結果を保全し、ACTUALと公開HEAD/tree/base、各旧対照の最初の停止層、重点検査、自然CIを #2324 にPOST／個別GET。Cは既存のsource・権限・安全性・証拠・合格条件のSTOPを維持します。Ready・mergeはC担当です。
