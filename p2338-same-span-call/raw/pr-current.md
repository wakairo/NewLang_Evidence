## 現在の修復 · `0add76f8070aed2d44b5dd305d933079d10027f1`

#2338 の C 指示に沿って、同じ Draft の固定 Array 値渡しと字句 write span を修復しました。基点は Pank Minus 0.7 の protected main `a1b7c55afcd6232f9d630ee051df6be8d72d2c08` です。[C 指示](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7863323911) · [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7863341078) · [編集前 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7863415898)

- 旧 HEAD `56d89e2699a485b4d5df25ca605cd8812b9dbfde` で、同じ複数要素 span の `len` と不変添字だけを比較する対照が、書込みのみでは helper 内、スキップを含む形では該当直接呼出しで CHECK/C17 の P7 に止まりました。連続呼出しの固定原本は 1,715 B・SHA-256 `02d1e8172835db352e9a6a270ebe754b24ec61e81a92302ddd41223d9482fd3f` です。
- 到達する書込みは実添字から得られる単一の子と既存の Change 証拠で扱います。定義時と保持する非到達腕では、同じ字句 loan の実 span の `len` が区切る各候補の配置・mode・依存を確認します。C17 は保持腕のスキップを再検証し、生成 C は元の guard の内側で実値による一回の書込みを行います。確定したスキップの正常結果からは変更のない Array を利用できます。
- 対象は同じ固定 Copy Array を返す通常関数の範囲です。到達する書込み先が実際に曖昧な対照は P7、`<=` と別由来の範囲外添字は bounds 拒否です。既存の mode／scope、別 span の固定長を使う正例と複数参照先の拒否を回帰で確認しました。
- 書く→飛ばす→書く対照は `(31,72,89)` → `(31,72,89)` → `(31,72,97)`。元値は `(31,54,89)`。先頭で飛ばす配置、Copy した添字・長さ・span・要素 ref、loan 後の値の算術利用も確認しました。
- Copy extent の照会で、割当失敗が CHECK の OOM と C17 の資源エラーまで伝わるようにしました。固定 608 B 原本で登録／actual CHECK rollback 678／297 点、名前付き出力保全 1,091 点を検査し、後段の range workspace OOM 4 件を確認しました。旧 P7 と C17 未対応への誤分類は編集前 FIRST に記録しました。
- 最終 tree の p2338 12/12、関連回帰 18/18、ASan/LSan と UBSan は各 5/5。固定対照の正例 6 件は GCC/Clang strict C17 O0/O2 の 24 native 実行で通過。負例は stdout 0 B、既存の名前付き出力の bytes・inode・mtime と未作成出力を保全しました。Required 全件は自然 CI に委ねます。

tree `68a05006454273bf50c250327ffba2010dd2e00e`、唯一の親 `56d89e2699a485b4d5df25ca605cd8812b9dbfde`。main→HEAD の full-index 差分は 66 paths・235,098 B・SHA-256 `4530595b3356d2b2ae4c4e8785cc782bde9c520a35988e370a7955f58d6ff5e9`。今回の親→HEAD の差分は 10 paths・50,464 B・SHA-256 `1b4e6ee7388902f9ffba1d1a6d614e1e46ae3ccf8eda3fb157d9312267b934d6`。

---

ここからは旧公開 HEAD の記録です。
