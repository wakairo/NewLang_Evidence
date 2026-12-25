# HeapArray（第11回、#2509 の3）

固定した時点: 2026-12-25、Track Pの2本目の候補より前。書き方と規則は、Cが採用した仕様のpatch（DI-050、NewLang_Evidence `b030761f` の m2491_heap_array_spec/spec.patch）の §3.2c に合わせた。

568対。1対は、1か所だけ違う安全な例と危険な例。284対を公開し、残りはIDとSHA-256だけを公開する。ほかに、置ける場所の規則を26組（全部公開）。

**固定した時点では、どのコンパイラでも動いていない。** main 077e340f は型を知らないので、全部断る。書き方の確認は、固定配列に置き換えた版をmainに通して行った（fieldと `Option<HeapArray>` を返す形は、置き換えられないので未確認）。候補の後で綴りを直す時は、直した所を記録する。

- `measure6.py NEWLANGC heap-public.jsonl OUT.tsv`: 対で数える。続けて、確保が失敗しない実行で、値がちょうど合うかを別に確かめる（いつも `None` を返す実装を見つけるため）。`ACCEPTED` と「exact values」の両方を見る。
- `rules5.py NEWLANGC`: 規則26組。`swap`・`replace`・`store` での持ち主の置換（Track Fの穴1）、fieldだけの移動、`ref<read,HeapArray<T>>` の仮引数、`Option<HeapArray>` のfield、loopの引数、使えない要素の型など。
- `judge5.py`: コンパイラを使わない評価器。確保の成否の全部の道を調べる。大きさが `PTRDIFF_MAX` を超える要求は、確保の前に `None`。

## 軸
- 要素の型6つ: `u8`、`u32`、`usize`、`bool`、`struct`（詰め物あり）、`Array<u16,3>`。
- 長さ: 0、1、2、3、7、300と、`PTRDIFF_MAX` の前後、`usize` の掛け算が桁あふれする値、`usize` の最大。
- 形32: 直接、使い直しの後のゼロ、分岐の後の解放、早い `return`、loopの中の確保、値で渡す、関数から返す、`struct` のfield（1つと2つ、`ref` で渡す、分解で改名）、2つのバッファと2つ目の確保の失敗、組を入れ替えた時の長さ、長さの事実（確保の時の `n`、移動の後、`struct` を通した後、2回の貸出）、部分の範囲、数え下げ。
- 誤り: 解放の漏れ、二重の解放、解放した後の使用、貸出中の解放と移動、範囲の持ち出し、片方だけの解放、もう片方の長さでの確認、境の1つ違い。
- B（12対）: 関数が返した持ち主の長さを、確保の時の `n` で使う形。仕様は長さが同じと言うが、関数の要約に載せるかは実装しだい。

## 限界
- 乱数ではなく、軸の組合せ。評価器と生成器は同じ作者。
- `loan-conflict`（貸出中の移動と解放、36対）は、コンパイラの診断の番号がまだ無い。`measure6.py` は `other stop` に数えるので、候補が出たら読んで足す。
- 速さ（`calloc` との比較）は測らない。

隠した分の束のSHA-256: `d3637e386ff47afcb2eb2aad4777b44db98e9bd2e5e601761534a8b73ab80331`

## 候補 PR 2511 の `e77ffc07`（2026-12-25、main c28d3087 の上）
結果は `candidate-e77ffc07-*`、`mutate6-seed3-e77ffc07.txt`、`../cycle10-scale/cost-e77ffc07.md`。集合の本文は変えていない。測る道具は、候補が出た後に3か所を直した。
- `loan-conflict` の診断を `P3-REF-CONFLICT` にした（36対）。
- `use-after-move` に `FIELD-STALE-BASE` を足した（6対。`t` を渡した後の `t@data`。止まる位置は、評価器の言う行と同じ）。
- ASanに `allocator_may_return_null=1` を渡した（12対）。渡さないと、`PTRDIFF_MAX` 以下の大きな確保を、失敗として返さずにASan自身が止める。普通の `-O2` の実行は、渡さなくても通る。
- `mutate6.py NEWLANGC SEED N FILE.jsonl …`: 正しい例の1〜2か所を乱数で変えて、受理されて誤るものを探す。`judge5.py` に `DEAD`（`return` の後の文を除いて判定する）を足した。
- `elements of G`（`ptr` を持つ `struct`）の規則は、その `struct` 自体をコンパイラが受けないので、証拠にならない。
