# 第32回副線1 · 到達辺ごとの所有者と保証状態

公開入力6本を固定版で照合した。外部から受け取る `u8` を使う `ptr` 版は、選択値を `let` に持ち出す形で通常CHECKとCライブラリ生成ともに `P13-JOIN-PRECISION`。各腕で両方の所有者の責務を閉じる形は両方成功。ループから呼ぶ対照は通常CHECK成功、名前付きC17生成拒否で、同じ診断だった。失敗した生成は既存ファイルを保持し、新規ファイルも作らなかった。HeapArrayの対応する3本は両入口で成功した。 [公開原本](https://github.com/wakairo/NewLang_Evidence/tree/acbe556e92a86a170172242c49b6c2cc7a7bcfcc/advisor-probes/compiler-e3295614) · [候補・診断・出力保全](observed/entries.tsv)

## 一つの事実で保持する範囲

到達辺ごとに、**同じ評価で得られた条件、選択した実元とその現世代、実結果の投影、他方の終了、および残る外側状態**を結び付ける。真偽を既知として扱わず、`i < 3` と `i >= 3` の全辺でそれぞれ検査する。成功した確保だけが元と一度の終了責務を生む。選択した側が `Vacant` なら結果に元はなく、成功した他方があれば閉じる。「両方が成功したときだけ」という前提を全入力の保証には使わない。条件の評価順に効果があれば、評価が実際に発生した辺の状態を正本とし、式の書換えで評価の省略や重複を許さない。 [§18.1e](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_v0_spec.md#181e-non-copy-の-if-結果と-return) · [§34.2](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_v0_spec.md#342-全体値の移転と退出)

| 条件 | 第1・第2確保の成功 | 結果の由来 | 選択から終了まで |
| --- | --- | --- | --- |
| i < 3 | 両方 | 第1 | 第2、第1 |
| i < 3 | 第1のみ | 第1 | 第1 |
| i < 3 | 第2のみ | なし | 第2 |
| i < 3 | なし | なし | なし |
| i ≥ 3 | 両方 | 第2 | 第1、第2 |
| i ≥ 3 | 第1のみ | なし | 第1 |
| i ≥ 3 | 第2のみ | 第2 | 第2 |
| i ≥ 3 | なし | なし | なし |

この表はソースの条件と `open_letter`・`close_letter` の意味から構成した。命題は全ての `u8` に分かれる二つの辺と独立に与えた二確保の成否に限る。 `close_letter` のptr版は、同じ元から読んでDomain・slot・Allocationを順に終える。表中の「第1／第2」は確保時点の実元を表し、ポインタ数値が一致しても代用できない。関数内で再確保するループでは同じ記号を各周回の取得に束縛し直し、一周の所有者が次周へ残らないことを別に確認する。 [選択を継続するptr入力](inputs/own-inline_let.nl) · [ptrループ入力](inputs/own-loop.nl)

| 利用先 | 共通事実を使う条件 |
| --- | --- |
| 通常CHECK・C17 | 規則の適用先は各辺と結果の実元。到達不能の根拠、別名、権限、寿命、実際の終了を確認する。C17は評価済みの条件で値を運び、終了を重複させない。通常CHECKの受理だけから生成物の存在や挙動は導かない。 |
| 関数要約 | 形式引数・結果への投影と実束縛、正常または他の退出、該当する全効果・別名・世代を同じ辺に対応させる。呼出しの前提や副作用の網羅性を確認できなければ、この要約では証明を進めず、本体が利用できる場所で再確認する。 |
| 保証状態・外部検証への受渡し | 命題、固定ソースと設定、前提とその出所、使った結合、実元の世代、検査が覆う範囲を記録する。内部証拠を外部で機械根拠に数えるには、生成元の識別と信頼する仕様・ABI、証拠の適用先、および独立に照合できる証明手段が別途必要。手元の表はその受渡し例の手作業の記録。 |

通常の `--audit-summaries` を5本で実行し、集計の `answered` は **0**。ptr版の `open_letter`・`close_letter` は `returns another owner or link`・`takes another owner or link` が記録された。ptrループはこの監査モードで終了3、通常CHECKは0なので別モードとして扱う。今回の表は、現行通常コンパイラが本体なしで認証できた件数に含めない。外部ツール用の認証済み証拠発行も計測していない。 [通常監査の原ログ](audit/) · [現在のRelation](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/src/function_summary_internal.h#L21-L46) · [§28.8](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_v0_spec.md#288-future-semantic-interface-freedom)

## 保証状態を分けて記録する

一つの命題と適用範囲に対して、**安全性の判定（確認・具体的な反例・未確認）、前提（維持・失効・未確認）、旧証拠（継続・失効・未比較）、解析の判定（成立・精度不足・未測定）、観測（成功・失敗・観測不能・未実施）**を別々に残す。同一項目に複数の状態を付けられる。安全性違反と呼べるのは、同じ対象と前提で、実行あるいは妥当な独立証明により違反した辺か反例が確定したとき。観測不能から安全性の判定を更新しない。旧証拠と前提に依存関係がある場合、前提の失効は旧証拠も使えなくするが、失効理由は分ける。

| 対照と粒度 | この結果が示した状態 |
| --- | --- |
| ptrの二つの閉じ方、`close_letter(k)` への実元の引渡し | 各腕内で閉じる旧証拠の適用先が変わり、そのままでは継続不能。ソースの辺の表は同じ責務の終了を示す。通常CHECKの精度不足と、生成に失敗した同一候補の実行観測不能は併記する。 |
| ptrループの呼出し、各周回 | 通常CHECKの受理、生成時の精度不足、実行時の観測不能。受理はC17生成や実行時の保証へ転用しない。ループ固有の仕様範囲はMの裁定に委ねる。 |
| `i = 2` で最初の確保失敗 | 「二つの実元が存在する」という前提は成立しない。各腕で閉じるptr対照およびHeapArray対照で `N1 A2 F2 V0` を確認。適用範囲を満たさない旧前提と、空結果・他方の終了という有効な保証を分ける。 |
| 同じ対照の他の実行 | 境界 `i = 2, 3` ×二確保の成功・失敗4配分×3入力×2構成で48/48。戻り値と実際の解放順が一致、ASan/UBSan指摘0。この48観測から別の拒否候補の実行時保証は得られない。 |
| 第31回の区間台帳 27→28（共有式・2用途） | 局所引数の上界が使えなくなり旧証拠が失効。同じ実呼出しのbyte範囲はソース上で維持。現行CHECKでは解析不足、生成できずABIの実行観測は不能。算術超過の実例は得られていない。29は明示guardで再証明。 |

この対照では、安全性違反を観測していない。拒否された形を別の言語や処理系で受理したことから、安全性の主張を移し替えていない。判定の順は、命題と対象を固定し、前提の供給元、旧証拠の適用、現行検査の結果、得られた観測を照合する。複数の状態は件数の重複を許し、件数には対象となる義務数と観測数を添える。 [全48観測](observed/native.tsv) · [第31回の独立再実行](https://github.com/wakairo/NewLang_Evidence/blob/bf60bbcad04753bf063072f8b083f03f3755e30a/cycle31/c/assurance-audit/REPORT.md)

## 再実行

入力6本は冒頭の公開原本のバイト列で、各SHA-256は `observed/entries.tsv` に記録した。 `own-inline_let`／`own-inline_arms` と `heap-inline_let`／`heap-inline_arms` は `runtime-condition/{own,heap}/export_{inline_let,inline_arms}.nl`、二つの `*-loop` は `choice-called-from-loop/{own,heap}/s1_loop_let.nl` に対応する。 `trace.c` は採用前の固定 [確保ログ採取器](https://github.com/wakairo/NewLang_Evidence/blob/de740a4a47d22ef57cad38bc2d24aad020d4dada/cycle31/c/ledger/candidate-9bc408e/distinct-tags/trace.c) と同じバイト列。malloc／calloc／freeをリンク時に観測する。各プロセスで二回の確保を分離し、返り値と全ての実行時の解放イベントを比較する。確保前から保証の分岐を計算し、対象実装の出力から期待を作っていない。

固定ソースは `e32956140c001e4dcfa0234479d8ddaab4a70ba9`、tree `1eddf197ccd5606e2e5b7d301abcba629b2b5a85`。GCC 14.2.0、Release frontend-onlyで `newlangc` をビルド。コンパイラ埋込のsource identity `sha256:e194d0d114fb7b024bc50d8a748a42fd90896b83149f81237f796e725e0e399e`、今回の実行ファイルsha256 `346e92dbcf73c2e6321ca0b29da195480262f549d2cc7dcf269d577217e963ce`。

```sh
cd cycle32/b/assurance-state
compiler_repo=/path/to/fixed-compiler-checkout
compiler_build=/path/to/empty-build-dir
cmake -S "$compiler_repo" -B "$compiler_build" -DCMAKE_BUILD_TYPE=Release \
  -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_C_COMPILER=gcc-14
cmake --build "$compiler_build" --target newlangc
python3 verify.py "$compiler_build/newlangc" gcc-14 ./fresh-replay
cmp observed/entries.tsv fresh-replay/entries.tsv
cmp observed/native.tsv fresh-replay/native.tsv
"$compiler_build/newlangc" --audit-summaries inputs/own-inline_let.nl
"$compiler_build/newlangc" --audit-summaries inputs/own-loop.nl
```

`fresh-replay` は実行前に存在しない場所を使う。最後の二コマンドはそれぞれ終了3で、独立の監査モードのログを出す。
