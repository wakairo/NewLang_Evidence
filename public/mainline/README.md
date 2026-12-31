# 第32回 Pの端末へ渡す所有者選択

固定候補は `b51abef678038a5425225b9af8ea62fb36c1c83d`、tree `33abc30c753c5aaab17644d3661d3fcbcdf530e0`。前回の仕様採用済み実装 `e3295614` から作り、文書を追記した現main `5ecfdb87` を取り込んだ。GCC 14.2 Release frontendで検証。 [固定候補 #2660](https://github.com/wakairo/NewLang_Compiler/pull/2660) · [本線 #2657](https://github.com/wakairo/NewLang_Compiler/issues/2657)

## 一つの規則が使える範囲

元のIFの正常腕のブロックをそれぞれ通常検査し、その実結果を元の端末callの唯一の引数にする。端末がその実ownerを消費した後だけ、Copy結果と周辺の状態を既存のjoinで検査する。既存のC17は実際の条件を一度だけ評価し、実行した腕の処理と端末を一度ずつ実行する。腕から直接出るReturn・Continueは元の終了として残し、端末を実行しない。

直接の `close(if …)`、末尾の `let selected = if …; close(selected)`、直後の `let r = close(selected)` に同じ実腕処理を使う。直後のscalarの受取りは元の束縛処理を再利用。消費済み `selected` が次の文から見える場合は、値やliveな場所を持たない通常の消費済みbindingを残す。元関数と同名でも後の呼出しはローカル束縛のまま解決し、同scopeの再宣言は従来どおり拒否する。別scopeのshadowは通す。一時構文ノードを作った最初の試作は別に保全した。 [inlineの観測](../terminal-selection-experiment/README.md)

## 基線からの差

公開110本と別作成の定数条件4本。基線から32件で入口が改善し、82件で終了コードと診断が一致。候補の入口差はs5のCHECK 0・C17 3だけ。Deferredのe3は両入口で拒否を維持。先行のproducer退出 #2659だけの改善5本を含む。同namelessの入口の一致を、すべての合法形に対する完全性とは扱わない。 [基線](../producer-exit/baseline.tsv) · [候補114本](public114-scalar.tsv)

| 行 | 今回確認した変化 | 残る境界 |
| --- | --- | --- |
| Cからのu8、確保結果、メモリ読取り | export・alloc・fieldの各inlineの両入口が成功 | 別の関数でownerを作る・選ぶhelper_tailの一部は両入口拒否 |
| 条件中のcallと評価順 | 単独probe、左右両順、途中のscalarを束縛する場合を両入口とnativeで照合 | ownerを関数から独立に返す同じ6綴りのp1–p4は未達 |
| 呼出しとループ | s1–s4とt1のC17差を解消。t2のCopy再帰相互作用は個別改善 | s5の関数を越えた選択結果はC17拒否 |
| e1/e2とe7 | #2659で元から存在する実producerの結果を照合して両入口受理。明文Deferredのe3は拒否 | 別元を跨いだ一般的な値運搬は未達 |
| d1/d2/d4 | d1・d2は両入口成功、各13経路を通常・UBSan。d4は両入口でP13 | d4は実ownerを別のchooser関数から受け取る |
| 独立な5選択 | 5個の独立したC実引数で全32条件組×通常と全10確保失敗位置×2構成の704 native | 先行選択の所有値を生かしたまま後続選択へ進む相互依存の形は未確認 |

## 個別観測と回帰

- 原本に基づく13対照は、外部引数・probe・短絡両順、早期ReturnとContinue、退出時に何も持たない腕、閉じ忘れ。新候補では厳格C17 GCC通常とUBSanの114実行で、値・解放順・一時確保の一回性を照合。前の候補と個票同一。拒否後の既存の記名C／headerを保全。 [個票](scalar-previous-controls.tsv) · [旧部分候補](canonical-baseline.tsv) · [手順](replay-canonical.py)
- scalar受取り後の名前は、直後の値の利用と別scopeのshadowの24実行、同scope再宣言・消費後の再利用・同名calleeを両入口10拒否で照合。 [個票](scalar-names.tsv) · [手順](replay-scalar-names.py)
- d1・d2と独立5選択、計756 native。選んだ実元と先行して終える他方の順番まで全件照合。元の公開5選択の生成原本とは別の対照。 [個票](loops-and-five.tsv) · [手順](replay-loops-and-five.py)
- 前回公開104本はCHECK、C17、先頭診断、厳格C17とnativeの全列が前回の固定資料とバイト一致。 holding、owner_continue、ordinaryのGCC通常と対象のUBSanも確認し、差分用の名前と周回の回帰を追加。 [個票](public104-scalar.tsv) · [手順](replay-public104.py) · [前回の固定記録](https://github.com/wakairo/NewLang_Evidence/blob/1f74f0a689d0a3cf5450954c0fd781f0870b8908/cycle31/c/ledger/candidate-70a2ebe/public.tsv)

## 採用手順の外にある次の問題

関数 `ch` が異なる実ownerを普通に返すd4/s5には、calleeの各正常出口をloanとscopeの終了後に証拠化し、同一の実call・ordered actualsとcaller側の結果使用に対応付ける必要がある。現行のBODYの封印は単一のcalleeのworldとresultを扱う。既存のinlineのように消費処理をcalleeへ移すと、callerに戻る前に実行するため、calleeの退出と責務の規則を変える可能性がある。C17でchooserとterminalをそれぞれ一度発行する条件を含め、別の作業とする。 [Mのレビュー](https://github.com/wakairo/NewLang_Evidence/blob/26329a7cf798796f1bde2c7a79e1932edfc4860a/cycle32_m/SUMMARY.md#2660の実装レビュー選択するヘルパーと端末を別の関数で呼ぶ場合)
