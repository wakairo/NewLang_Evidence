# 公開編集版 r20-L1-403-12 のCHECK時間

対象は公開編集セットの `oneside/r20-L1-403-12.nl`。入力SHA-256は `fab67ae7f6bccca274610fcb9cd47c6280c2a617feee464d34d26659ffb3d774`。基線 `fb131b48`、先行固定 `c222b1a9`、試作 `d6df8a71` の実行ファイルは個々のSHA-256で固定した。元の二つの計測はいずれも空の一時ディレクトリで `newlangc --check <入力>` を逐次実行した。上限はアドレス空間4GiB、CPU150秒、壁時計180秒で、CPUはLinux `wait4` のuser+sys。CPU affinityを固定していない。

| 収集 | 順序 | 基線 CPU秒 | c222 CPU秒 | 試作 CPU秒 | c222/基線 |
| --- | --- | ---: | ---: | ---: | ---: |
| T | 基線、c222 | 24.771 | 37.256 |  | 1.504 |
| T | c222、基線 | 25.693 | 37.482 |  | 1.459 |
| P | 基線、c222、試作 | 30.444 | 23.418 | 27.447 | 0.769 |
| P | 試作、c222、基線 | 22.320 | 26.148 | 25.776 | 1.171 |

Tの壁時計中央値は基線28.594秒、c222 47.885秒。Pでは基線33.959秒、c222 30.556秒、試作39.022秒。Pは三つの入力に対し三版を正逆に測り、このCHECKは18個票のうち6行。すべて終了コード3、初診 `SPAN-ELEMENT-BOUNDS` 行404。ピークRSSは約926,600KiB。Tは同居のビルド・テストを観測し、Pはc222 LLVM Debug CTestの2 workers等と並行していた。旧データにはuser/sys内訳、major/minor faults、各実行中のcgroup CPU消費とthrottleが残っていない。T内の2組は増加し、P内の2組は方向が分かれた。

Tの固定データは `paired-editing-plan.json`、`paired-editing.jsonl`、`paired-editing-summary.json` に対応する。Pの固定原票 `runs.jsonl` のSHA-256は `98319949f978beec1a10e682ecc2c918802e5ad44a07df3b192554a270edcf66`。追加対照の `paired-heavy-check.py` は正逆の各個票にwall、user、sys、major/minor faults、RSS、context switches、CPU quotaとcgroup統計を記録する。[Pの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/ba7eb5cf4c3196a10c0557558d6f243f4d1b78cb/cycle22/p-conformance-pointer-slot/performance)

## 公開全件の完走後に行ったT追加対照

2026-12-29 03:53:34.884–03:55:43.083 UTC。版の順序は基線、c222、試作とその逆順。Tの公開全件プロセス終了後に三版を逐次実行し、`--check`の入力SHA、三版の実ファイルSHA、時間・資源上限は計画ファイルで照合した。6実行はすべて終了3、先頭 `SPAN-ELEMENT-BOUNDS` 行404。

| 版 | CPU秒中央値 | user秒中央値 | sys秒中央値 | wall秒中央値 | RSS中央値 KiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| 基線 | 20.938 | 18.779 | 2.159 | 20.952 | 926,480 |
| c222 | 20.554 | 19.273 | 1.281 | 20.576 | 926,408 |
| 試作 | 22.536 | 21.113 | 1.423 | 22.568 | 926,500 |

c222/基線のCPU比は正順0.940・逆順1.023、user比は1.018・1.034。元のT対照で観測した+46〜50%のCPU差は再現しなかった。試作/基線CPU比は1.031・1.122、試作/c222は両順約1.096。この拒否CHECKの試作では両順ともCPU時間が増えた。major faultsは全回0、minor faultsは240,904–240,918。個々のサンプルのcgroupは実行中平均で約2 CPUを消費し、throttleは0だった。1分loadavgは窓の前後で2.30–3.15。

計画、個票、集計は `heavy-check-plan.json`、`heavy-check-runs.jsonl`、`heavy-check-summary.json` に保存した。個票のSHA-256は `53ecd71e627c452cdf7e93cb07bf2d1f0a749cadd5cd1706d862308f802e0ca2`。
