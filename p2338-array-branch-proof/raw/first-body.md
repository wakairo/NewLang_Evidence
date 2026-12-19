## P REPAIR FIRST · 呼出し値と別 span の境界

production を変更する前に独自の5原本を固定しました。基準は公開 HEAD `ab2859313b8470542c846916397e36d431818674` から作った同一バイナリ（SHA-256 `ec8ad854cd84b486f45a086d8a54242267ef712e0ca7d39544fa6cee7f8c0f69`）です。最初の書式では `assert(pick(...))` が既存の `ASSERT-CONDITION-PROFILE` で先に止まったため、その raw を保全し、実値を `let` に受ける版を別原本として固定しました。

固定 Copy `Array<usize,3>` を値で `change` に渡し、字句 write loan で whole と長さ1の other subspan を作り、`i == requested && i < len(other)` の腕だけ `element(whole, i + 1)` を更新します。呼出しは `(i, requested)=(0,0)` で位置1を57→71、次に `(1,1)` で書込みゼロ、次に `(0,0)` で71→97。後続の値呼出しで original=57、write=71、skip=71、next=97、兄弟29/83を期待します。別 span 原本は1,447 B、SHA-256 `8337aec4d378…`。同じ条件の Copy、ガード順逆、同一 whole span と literal bound の対照も固定しました。

公開 HEAD では5形すべて CHECK、通常／名前付き C17 に到達し、GCC/Clang strict C17 O0/O2 と native の全20組で期待値を実測しました。拒否時の標準出力ゼロと既存・不存在の名前付き出力保全の測定器も固定済みです。実行時の誤値は未観測です。ただし他の span の `len` は whole の字句位置証拠にならないため、先行する矛盾後に特化した singleton だけを残すことは根拠になりません。CHECK/C17 共通範囲照会の fail-closed と、同じ span から再証明できる正例を分けて修復します。各 raw と全 SHA は私有領域に固定し、元の FIRST/RED は保持しています。
