# p2545：同じ証明の問いの答えを覚える（Track P、第15回）

候補は NewLang_Compiler の branch `claude/project-thread-90ny58`、設計は #2545 issuecomment-8091856304。基点は main 3ec29202。
道具の中のパス（`/tmp/m/...`）は作った時の作業場所のままです。

- `same.py OLD NEW OUT.jsonl SET.jsonl...`：判定、診断、時間を2つのコンパイラで比べる。集合は `track-t-memo` の `archive/` の `*public.jsonl`（17集合、15,535本）。
- `gen_exitmut.py`、`gen_loopfuzz.py`：くり返しの乱数を6,000本ずつ作る（`p2525/exitmut.py` と `cycle12-loops/loopfuzz.py` を使う）。
- `oom.py`：確保を1つずつ失敗させる（`p2531/oom/oom.c` を使う）。
- `asan.py`：ASanつきのコンパイラへ、全ての `.nl`、遅い例、乱数を流す。
- `lifetime.patch`、`lifetime.py`：**計測だけ**に使った写し。覚える期間、枠の数、記憶を使い始める回数を変える。256回の切り方に誤り（矛盾を探す途中で止まった答えを使う）があるので、候補には使わない。
- `results.txt`：結果。

分かったこと：1つの問いの中だけで覚えると、公開の集合の受理は348秒から334秒。1回の検査の全体で使い回せば、遅い200本で127秒が99秒（枠1,024）か87秒（枠65,536、7 MB）になる。
