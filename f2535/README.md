# f2535：第14回の審査（Track F）

基点は main `926f45df`。候補を見る前に固定した。`!!!` は危険なのに受理、` x ` は正しいのに拒否。

- `ccall.py [-v] newlangc…`：Cを呼ぶ形（#2531）。結果の値、渡した後の事実、重なり、二重渡し、名前、宣言できる形。試作 `a3e7f9f0` の `pairs.py` に無い形。`good/new` は `read` の事実を残す規則で初めて通る。`stop` は断るか、呼ぶ直前に止まればよい。`?` は文が決めていない形。
- `ccall_run.py newlangc`：二重渡しを、Cの関数が始まる前に止めるか。生成したCを動かす。18例×`contracts` 2通り。
- `owner.py [-v] newlangc…`：持ち主を運ぶ直和と `Option`（#2533）。`#nomain` は `main` を空にした版。`--run` は、受理した正しい例を、確保の失敗を1つずつ入れて ASan/LSan で動かす。
- `ownsim.py`：`owner.py` の答えを、コンパイラを使わない実行器で確かめる（全部の入力×確保の失敗）。食い違いだけを `??` で出す。
- `both.py [-v] newlangc…`：直和から取り出した持ち主をCに貸す。
- `mixed.py newlangc…`：`HeapArray` と `Allocation`・`Storage` を一緒に持つ積。§26.26a の文の境目。

候補の前の結果
- 試作 `a3e7f9f0`（古い規則）：`ccall.py` は危険な例を全部断る。`ccall_run.py` は `list-*` の5例を止めない（先頭の1バイトの規則がまだ無い。道具が見つけることの確認になる）。
- main：`owner.py`・`both.py`・`mixed.py` は、型の宣言で全部断る。`both.py` の13例は、直和を `Option` に替えて試作に流し、答えどおり。
