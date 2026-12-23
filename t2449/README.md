# #2449 PRのCI結果の継承判定と、所要時間（Track T）

[RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2449) の当てはめに使った道具と生データ。判定の規則そのものは [PR #2450](https://github.com/wakairo/NewLang_Compiler/pull/2450) の HEAD `8d4c6b8efd571fdc7558b5430be144d851c4cc98` 、`.github/ci-evidence/inherit.py`。

| ファイル | 中身 |
|---|---|
| `tools/backfill.py`, `data/backfill.json.gz` | 過去のmain 89件（`data/mains.txt`、2026-12-03〜12-23）への当てはめ。規則はPRの `decide` をそのまま使い、記録のない古いログから同じ意味の値を取り出して渡す |
| `tools/backfill_summary.py`, `data/backfill_summary.txt` | 割合、runner分、採否までの時間 |
| `tools/waits.py`, `data/waits.txt` | jobの待ちと、同時に動いていたjob数（`runs_all`、`jobs_all`） |
| `data/ubsan.txt` | UBSanの同じ試験どうしの比 |
| `tools/live_check.py`, `data/pr2450_records.json.gz` | #2450 のCIが出した実際の記録を規則に通した確認 |

注意

- 当てはめのmain側は、実際に走ったmainのjobのログ。本番の判定jobは、pushの直後に自分の機械で測るので、OSイメージの切替え中は結果が変わりうる。
- 古いログには全packageの一覧がない。OSイメージの版と、aptが入れたpackageの差分から決めた。GCC以外の道具の版は、この2つに含まれるとみなした。
- Actions APIは、一部だけの再実行でも、再実行していないjobを写して返す。写しは除いた。
- 独立Rの原本、期待値、R用のIssueは参照していない。
