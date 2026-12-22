# #2442 必須CIの費用と、コンパイラの計算量（Track T）

[RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2442) に対する集計の道具と生データ。観測だけで、CI設定・試験・Productionは変えていない。新しいCIの実行もかけていない。
基点は NewLang_Compiler main `151ddf83937110e6eea45694643f671508b76bc8` 、比較は `e39871c649e3e5f8b8540242664f070107b38fd9` 。取得は2026-12-22 22:47〜23:10Z。

## 範囲

- **費用**：必須の2つのworkflow（`Compiler validation`、`Compiler frontend/C17 reference`）の、直近300回ずつ。2026-12-03 05:36Z〜12-22 14:51Z、HEAD 300件（PR 212、main 88）。
- **失敗の構成**：同じ2つのworkflowで、残っている全履歴（2026-10-04〜12-22、1,649回と1,288回）のうち、失敗または再実行のあった425回。
- **計算量**：GCC 13.3.0、4コア、LLVMなし（`NEWLANG_FRONTEND_ONLY=ON`）のDebugとRelease。

独立R由来の試験は、名前と状態だけを使い、原本・期待値・失敗の中身は読んでいない。R用のIssueも読んでいない。`failure_detail.txt` の一部に、R由来の検査用Cのコンパイルエラーの行が含まれる。

## 注意（数え方で間違えやすい点）

- 「失敗したjobだけ再実行」をすると、APIは**再実行していないjobもattempt 2に写す**。開始時刻が作成時刻より前の行がそれで、費用から除いた。除かないと、3859d960 の再実行は42分でなく230分に見える。
- `copy` の形は、比較元が最後の `+ u8(1)` を証明できず拒否する。両方が受理する `copyplain`（最後の加算なし）も測った。
- 経過時間は、最初のrunの作成から必須8件の最後の完了まで。待ち時間は、jobの作成から開始まで。

## ファイル

| ファイル | 中身 |
|---|---|
| `data/heads.csv` | HEADごとの合計runner分、経過、最遅のjobと待ち時間、試験数、再実行 |
| `data/ci_summary.txt` | 上の集計、日ごとの推移、jobごとの時間、再実行の一覧 |
| `data/growth.txt` | 期間を通して存在した試験と、後から増えた試験に分けた推移 |
| `data/change_size.json` | 合格したPR 93件の変更行数と費用 |
| `data/top_tests.txt` | 時間の多い試験、上限に対する比、種類別の割合 |
| `data/trees.txt` | mainへのpush 88件が、合格済みのPRのHEADと同じtreeか |
| `data/failures.txt`, `failures.json.gz`, `failure_detail.txt`, `config_value.txt` | 失敗と構成の突合せ、GCCとProduction CHECKの食い違い、sanitizerの指摘 |
| `data/complexity_raw.tsv`, `complexity_summary.txt` | 時間と最大メモリ。1条件11回＋慣らし1回、順番は毎回混ぜた |
| `data/instructions.tsv`, `hot_functions.txt` | 命令数（callgrind、Debug）と、関数ごとの伸び |
| `data/probe-*` | 使い捨ての確認。`nl_fixed_end_dependencies` に2行足した写しの命令数と、`.nl` 2,350本（R由来を除く）の判定と診断。どれも変更前と同一 |
| `data/runs*.json.gz`, `jobs.json.gz`, `failjobs.json.gz`, `joblog.json.gz` | Actions APIとログから抜いた生データ |
| `data/tests_matrix.tsv.xz` | 全jobの全試験の時間と状態（約275万行を、試験×jobの表にしたもの） |

jobのログ本体（圧縮して280MB）は置いていない。GitHubに残っている間は、`jobs.json` のidで取り直せる。

## 作り直し方

作業用の場所で、`*.json.gz` を展開して `runs.json`・`jobs.json`・`runs_all.json`・`failjobs.json` を直下に、残りを `data/` に置く。

```
python3 tools/matrix.py unpack data/tests_matrix.tsv.xz data/tests.tsv.gz
python3 tools/ci_summary.py; python3 tools/growth.py        # 費用と推移
python3 tools/top_tests.py                                  # raw/asan/{a,b,h}/selection.json（ASanのartifact）が要る
python3 tools/failures.py; python3 tools/failure_detail.py; python3 tools/config_value.py   # raw/logs が要る
python3 tools/trees.py <NewLang_Compilerのclone>              # shallowだと誤った結果になる
gcc -O2 tools/runone.c -o runone; python3 tools/gen_chain.py ari 400 > in/ari400.nl
python3 tools/measure.py 11 data/complexity_raw.tsv; python3 tools/complexity_summary.py data/complexity_raw.tsv
bash tools/callgrind.sh
```
