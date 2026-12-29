# 公開43,269本の全件基線

Compiler `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`、tree `f8bd437951551cc14740572808b235bf7a529897` の GCC 14.2 Release frontend-only。固定LISTの全43,269行について `--check`、通常のC生成を同じ環境で計測した。2 workerで2026-12-29 02:22:31 UTCに開始し、02:57:13.290 UTCに最後の行を保存した。経過は2,082.29秒。共同環境で別ビルド・別計測が並行した時間を含む。

| 入口 | 受理 | 診断を返した拒否 | 資源上限 | wall和（秒） | CPU和（秒） | 最大RSS（MiB） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CHECK | 19,017 | 24,238 | 14 | 1,869.296 | 1,453.411 | 1,220.4 |
| C生成 | 18,511 | 24,744 | 14 | 2,067.896 | 1,641.194 | 1,220.4 |

真正負例134本は両入口とも拒否し、資源上限・異常終了への置き換えは0本。CHECKの合否は同じ公開43,269本について第21回の保存済み表と一致した。正常原本は118/120本が両入口で受理され、S30とS32が同じ既知の精度境界で拒否された。

編集途中1,420本はCHECKが453受理・967拒否、C生成が238受理・1,182拒否。不完全な定義は実行入口を持たない場合があり、この行群は誤受理の分母から外して記録した。行別の先頭診断・CPU・wall・RSSは `public.jsonl.gz` に収録した。

## 両入口の集計差

506行すべてがCHECK受理からC生成拒否への差で、逆方向は0行。`entry-ledger.json.gz` は、組・入力名・入力SHA-256、C生成の経路、判定段、双方の終了コードと先頭診断を保持する。

| 入力の形 | 通常の生成経路 | 判定段と先頭診断 | 行数 |
| --- | --- | --- | ---: |
| 実行入口のない定義単位 | 実行C17 | 生成経路の `<v0-entry>` における呼出しの解決、`P3-UNKNOWN-CALLEE`（終了3） | 290 |
| 実行入口のない定義単位 | 実行C17 | CLIの実行入口確認、`C17-ENTRY-SIGNATURE`（終了4） | 83 |
| `extern(c)` 宣言あり、Cへの公開宣言なし | Cライブラリ、既存の `--c-header e.h` 指定 | CLIの公開入口確認、`EXPORT-NONE`（終了4） | 129 |
| `main` が `u8` / `usize` を返す定義 | 実行C17 | バックエンド、`V1-BACKEND-UNSUPPORTED`（終了4） | 3 |
| `main` に引数がある定義 | 実行C17 | CLIの実行入口確認、`C17-ENTRY-SIGNATURE`（終了4） | 1 |

上の4本の `main` は、現行仕様§28.1の実行入口の署名に合わない。代表原本の生診断も再確認した。候補計測では `entry-ledger.py BASELINE.jsonl --candidate CANDIDATE.jsonl` で、同じキーとSHA-256がある行だけを、既存の同じ差・既存の診断等の変化・新規の差・解消に分ける。 [現行仕様§28.1](https://github.com/wakairo/NewLang_Compiler/blob/fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79/docs/reference/NewLang_v0_spec.md#281-v0-semantic-compilation-unit)

入力の固定、公開R40、同じ1,420本の先行走行の入口、元の測定器は基線準備の保存先にある。保存資料の実ファイルは添付manifestでサイズとSHA-256を照合する。 [基線準備と固定入力](https://github.com/wakairo/NewLang_Evidence/tree/ea8f23322062613cf0fcdd9a7d8a2ec60e0ebad9/archive/cycle22-t/baseline-preflight)
