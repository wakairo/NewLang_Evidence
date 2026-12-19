## 現在の修復 · `56d89e2699a485b4d5df25ca605cd8812b9dbfde`

[#2338 の C 修復指示](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7862765928)と[到達辺の補足](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7862801456)に対応する、既存 Draft #2342 の通常 fast-forward 更新です。旧公開 HEAD `f034eaf762ee56c250a5e8f5418f52d9e2e75c4c`、初回 RED と原ログは保持しました。独立 R の私有原本・oracle は参照していません。

### 固定 identity

- 公開 HEAD `56d89e2699a485b4d5df25ca605cd8812b9dbfde`、tree `4dc6bb108d21538c057304d8a61d29462935453c`、唯一の親 `f034eaf762ee56c250a5e8f5418f52d9e2e75c4c`。実 base は protected main `a1b7c55afcd6232f9d630ee051df6be8d72d2c08`。
- main→HEAD は 62 paths、full-index 202,049 B、SHA-256 `8bb232b7790070f4306778e9dfe9fce107dc4a2a1104019de1ddb9f66056b27e`。今回の親→HEAD は 7 paths、19,440 B、SHA-256 `6fba04b9e23840101b1d830bb7a31cd051beac9ded8fb6c76bc3ca368153e4fc`。

### 初回結果と修復の範囲

- P が固定した 1,509 B の正例 `array-other-length-skipped.nl`（SHA-256 `52facc3edf1377f4d0d7836182e27da0906c852e05fce3ebd05ea79f7fee4ed1`）は、同じ by-value Array helper を「書く→飛ばす→書く」と呼ぶと、旧 HEAD の 2 回目の直接呼出しで CHECK／C17 `P7-SINGULAR-REF-PRECISION`、stdout 0 B でした。最初の呼出しのみの対照は通過。別の曖昧な添字では P7 拒否を維持します。
- 固定 Array 内の別 span の長さを数値境界に使うとき、実 Copy を辿って同じ字句 loan・scope・place・incarnation・mode と元配列の配置を確認し、その span 自身の checked producer による固定 extent だけを採用します。実際に `element`／`replace` へ進む辺の添字と対象 span の証明は別に必要です。書込みを飛ばす正常辺では、元値・結果・world の整合を保ちます。
- 正例の実値は元 `57`、初回更新 `71`、飛ばした後 `71`、次の更新 `97`、兄弟 `29`／`83`。別長さだけの guard、Copy した長さ、直接 subspan、比較順の変形を確認。書込み先が二つに残る対照、`<=` だけの対照、既存の mode／scope／bounds／複数更新先の拒否は維持します。

### 同一修復版の局所検証

- 通常 `p2338_*` 8/8、影響を絞った既存回帰 10/10（P634 履歴 hash、P605、Array、nominal、pointer、sum を含む）。正例は CHECK→C17→strict GCC/Clang O0/O2→native 実値まで。負例は CHECK/C17 の同じ診断、stdout 0 B と名前付き出力の inode／mtime／bytes 保全。
- 対象 ASan/LSan 3/3、UBSan 3/3。短い独立 fault 原本で登録 OOM rollback 631 点、actual CHECK OOM rollback 276 点、名前付き出力 fault 1,015 点の保全・cleanup を確認。長い初回 ASan fault 試行は中断ログを残し、同じ初回 P7 を再現する短い原本で再実行しました。
- Required 全件と全 shard はローカルでは未実行です。自然 PR CI の実 run と結果は #2338 の handoff で区別します。

---

以下は旧公開 HEAD ごとの歴史的記録です。現行の対応範囲と検証結果は上記を参照してください。
