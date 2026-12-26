# 第13回の証拠の索引（2026-12-26 JST）

基点は main `fb4fdf46`。採用は1本：main `926f45dffc333e8a8ce471e6db63f09934456b0b`（PR #2532、候補 `4d83a10d0b708e77d5bffb6e15fa27d2734012e5`。PR #2530 を含む）。結論と残件は [締めの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8085363427) 。

## 何を知る前に試料を固定したか

| 試料 | 固定した人と時点 | 結果（候補 `4d83a10d`） |
| --- | --- | --- |
| 独立原本（#2523）14組・普通の関数・負例 | R。00:29:00Z。候補の最初の公開（00:43Z）より前 | [結果](https://github.com/wakairo/NewLang_Compiler/issues/2523#issuecomment-8084517530) 判定が割れた組 8→0、誤受理0 |
| 同・第2版28ソース | R。04:26:28Z。候補は公開済みだが、Rは取り出す前。差分とPRは読まない約束 | 同上 |
| [原本と期待値](https://github.com/wakairo/NewLang_Evidence/tree/a932ec577729d98d5c52b369de0720bc5594714a/archive/cycle13-r-originals) | 公開済み。Cが、全253ファイルの `SHA256SUMS` と、第2版28件の固定時の値を確かめた | **もう隠した試料としては使えない** |
| 判定の一貫性と診断の行（#2528） | T。候補より先。半分は非公開 | [結果](https://github.com/wakairo/NewLang_Compiler/issues/2528#issuecomment-8085335145) |
| 審査の基準と反例（#2528） | F。候補より先 | [結果](https://github.com/wakairo/NewLang_Compiler/issues/2528#issuecomment-8084278270) |
| 40関数、移行12件、知られた20件（#2526） | V。前の回から固定 | [結果](https://github.com/wakairo/NewLang_Compiler/issues/2526#issuecomment-8084267422) |

## Cが手で書いた例（`c-probes/`）

`bad` と `m`（`m8` を除く）は断られるべき例、`ok` は正しい例。

- `integers-bytes/`：1本目の審査。`g.py` が作る。
- `loops/`：2本目の審査。`t_`、`k`、`m` は、無関係な条件の数と検査の時間を見る例。`ok_infeasible` と `ok_nest` は、正しいのに断られる（残件）。
- `extern-c/`：試作 `a3e7f9f0` の審査。**`m4` と `n3` は、同じ物を2回渡す形が通ってしまう例**（第14回で直す）。`m3` と `m8` は手前で止まる書き方で、証拠に数えない。
- `cls.sh`：2つのコンパイラの判定、診断、生成Cを比べる。環境変数 `A` と `B` を渡し忘れると、全部「同じ」と出る。
- `cycle12-originals-on-4d83a10d.json`：第12回の独立原本を候補で流した結果（23/23）。

## 所在

| Track | commit |
| --- | --- |
| P 1本目 #2524 | branch `claude/project-thread-e26tky` の `p2524/` |
| P 2本目 #2525 | [b0e2f28f](https://github.com/wakairo/NewLang_Evidence/tree/b0e2f28f97b01e5ce2dea2e85af1a10480ac2398/p2525) |
| P 試作 #2531 | [b8fd1598](https://github.com/wakairo/NewLang_Evidence/tree/b8fd15987e8ae94776631fa48dfceb2413891c56/p2531) |
| F #2528 | [05110e5a](https://github.com/wakairo/NewLang_Evidence/tree/05110e5affbf2a67693d8a72ce47a892c59d401a/f2528) |
| T #2528 | [58608590](https://github.com/wakairo/NewLang_Evidence/tree/5860859050ddbb10b63cfc63f72da7055d0ca01a/archive/cycle13-results) |
| V #2526 | [da34662a](https://github.com/wakairo/NewLang_Evidence/tree/da34662ad0b8384c4956c019c3a9684273637ba5/v2526) |
| V 往復の試作 #2527 | [1b78b09a](https://github.com/wakairo/NewLang_Evidence/tree/1b78b09a41d68ebf67e7cf048923d46df479b7f1/roundtrip) |
| M 設計表と §31.2 #2526・#2531 | [db512a10](https://github.com/wakairo/NewLang_Evidence/tree/db512a107de8503cd2d4a8f2dac67b6e8ec63ce2) |
| B #2529・#2531 | [1d5c240f](https://github.com/wakairo/NewLang_Evidence/tree/1d5c240f5eb9e507ec3d61b0394035872d2ea201) |
