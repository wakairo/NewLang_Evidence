# 第28回の保証情報 A・B

第21回の試作 `6f30c024` を固定main `0a4864c9` 上の小対照で再実行。20行前後のセンサー例で、基線の `assurance.py` 出力は約6.3 KB、差分版は約7.4 KB。壁時計は基線約0.27秒、差分約0.26秒（同じ実行内の基線キャッシュあり）。以前の18–21分、約15 KBの別規模の測定と比較できる値は得ていない。 [旧試作](https://github.com/wakairo/NewLang_Evidence/tree/6f30c0248009395c568e0e9969c72d467473ee5d/b2568_assurance)

`verify_scope.py` はソース、コンパイラのSHAと実体、仕様・Errata、外部約束、設定、道具を照合する。同じ固定版では同一範囲。変わった版の静的結果は再CHECKの観測として扱い、根拠の再利用は認定しない。外部・未検証の依存は保守的に呼ぶ側まで伝播する。今回の例では `extern sensor_read` が直接の `fill` と、呼び出す `sample` の再確認条件に出た。基線記録を1件わざと欠落させた対照は終了2・`unknown`・再利用対象0。出力は `pank-assurance/0` と範囲検証の別ファイルで、コンパイラ自身による保証根拠の証明はまだ出さない。

再現は `bash replay-scope.sh NEWLANGC NewLang_v0_spec.md NewLang_Minus_0_7_Errata.md`。従来の試作の部品は隣の `b2596_uses` に同梱した。時刻・キャッシュ・ビルド実体に応じて実測値は変わる。

Bの追加裁定を受け、上限の小対照を通常CHECKと監査出力で実行した。 `i < len(xs)` を保持する二版は両入口受理、 `<=` に弱めた版は `SPAN-ELEMENT-BOUNDS`。独立な関数の結果範囲 `7..7` の出力は三版で一致した。通常CHECKで失効を検出したことと、監査出力からその操作が実際に依存した根拠を復元できることは別の確認項目。現在の不足と次の観測条件をBメモに記録した。 [対照の原ログ](range-control/statuses.tsv) · [Bの裁定](https://github.com/wakairo/NewLang_Evidence/blob/15eebd565e65c035c37130df195ca3038988e30d/TRACK_B_MEMO.md)
