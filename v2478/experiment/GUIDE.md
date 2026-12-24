# Pankの説明（20分）

Pankは、Cのように確保と解放を自分で書く言語です。違いは、**解放後の使用、二重解放、解放忘れをコンパイラが断る**ことです。`example.nl` を開きながら読んでください。進め方の目安は、1〜3節が12分、4節が3分、質問と `example.nl` の試し書きが5分です。

## 1. Cとの対応

| C | Pank |
| --- | --- |
| `Node *p`（`NULL` もある） | `Option<ptr<Node>>`。中身は `None` か `Some(p)` |
| `Node *p`（必ずある） | `ptr<Node>` |
| `if (p) {...} else {...}` | `match p { None => { ... }, Some(q) => { ... }, }` |
| `x = p->count;` | `let r = ref_from_ptr(read, p, s);` のあと `let x = read(r@count);` |
| `p->count = x;` | `let w = ref_from_ptr(write, p, s);` のあと `store(w@count, x);` |
| 古い値を受け取りながら書く | `let old = replace(w@count, x);` |
| `return x;`（関数の終わり） | 最後に `;` を付けずに `x`。値が無ければ `unit` |
| `5`、`NULL` | `u8(5)`、`Option<ptr<Node>>::None` |
| `f(p);`（main から） | `loan_read(life) { \|s\| f(p, s) };` |

## 2. `life` と `s`

- `life` は「この仲間の要素は、まだ生きている」ことの証拠です。型は `LifetimeDomain` で、`main` が持ちます。
- 要素を触る関数は、`life` を一時的に借りた `s` を受け取ります。`main` では `loan_read(life) { |s| ... }` の中だけで `s` が使えます。
- `s` を受け取った関数から、別の関数へは `s` をそのまま渡せます。

## 3. 解放

解放は決まった3行です。渡されたプログラムにも同じ形があります。

```
let empty = loan_exclusive_read(life) { |ending| destroy(a, ending) };   // 中身を終わらせる
deallocate(own, erase_slot<Item>(empty));                                // メモリを返す
finalize_domain(life);                                                   // 全部返した後に1回だけ
```

## 4. つまずきやすい所

- 1つの式に演算子は1つです。`a + b >= c` は、`let t = a + b;` と `t >= c` に分けます。
- 同じ `{ }` の中で、同じ名前の `let` は2回使えません。
- `if` には `else` が要ります。することが無ければ `else { unit }` です。

| 診断 | 意味 |
| --- | --- |
| `P3-STALE-POINTER` | 解放した要素に、まだ触っているか、つながりが残っている。**原因は、示された行より前にあることが多い** |
| `P3-GOVERNED-ROOTS-LIVE` | 解放していない要素がある |
| `P5-SCOPE-OBLIGATION` | 解放の責任が、使われないまま残っている |
| `P5-DUPLICATE-BINDING` | 同じ名前の `let` が2回ある |
| `only one infix operator` | 1つの式に演算子が2つある |

コンパイラが断らなかったことは、解放の誤りが無いことを意味します。**並びや値が正しいことは意味しません。** そこは確認（`assert`）で確かめます。

## 試し書き

`example.nl` の `bump` を、1ではなく2増やすように変え、`newlangc --check example.nl` を実行してください。
