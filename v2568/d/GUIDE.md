# Pank の短い手引き

Pank は、範囲外の読み書き、解放した後の使用、解放漏れ、桁あふれが「起きない」とコンパイラが証明できた時だけ通す言語で、C に変換される。証明できなければ、正しいコードでも断る。その時は、**証明の材料になる確かめを、使う場所のすぐ前に置く。** データ構造と計算の手順は、C と同じように自由に選んでよい。迷ったら `SPEC.md` を検索する。

## 1. 書き方で C と違う所

```pank
struct Point { x: usize, y: usize }        // 注釈は // だけ。#define や定数の宣言は無い。定数は関数で返す
fn limit() -> usize { usize(1000000) }
fn grade(n: usize) -> u8 {                 // 数は必ず型を付ける。文字も数で書く（u8(65) は 'A'）
    if (n > limit()) { return u8(0); } else { unit };   // else は必ず要る。文として使う if の後に ;
    if (n == usize(1)) { u8(1) } else {    // else if は無い。中に入れる
        if (n == usize(2)) { u8(2) } else { u8(3) }     // 最後の、; の無い式が結果
    }
}
fn count(s: span<read,u8>, x: u8) -> usize {
    loop (i = usize(0), n = usize(0)) {    // くり返しはこれだけ。変わる値は loop の変数にして continue で渡す
        if (i >= len(s)) { break n; } else { unit };
        let hit = read(element(s, i)) == x;             // let は書き換えられない
        continue(i + usize(1), if (hit) { n + usize(1) } else { n });
    }
}
fn far(p: Point) -> bool { p@x > usize(9) || p@y > usize(9) && p@x > usize(3) }   // 欄は @
```

- 計算の記号は C と同じ順で結びつく（`a * b + c`、`b > cap - a`、`&&` は `||` より先）。`!` もある。**まとめる丸かっこは無いので、`{ }` で包む**（`{ a + b } * c`）。シフトは、ほかの計算と並べる時に `{ }` で包む。
- くり返しの中のくり返しと、再帰も書ける。内側のくり返しを別の関数に出すと、証明も診断も短くなる。
- `store`、`take`、`replace`、`swap` は組込みの名前なので、自分の関数の名前にできない（`P11-DUPLICATE-FUNCTION`）。`read`、`len`、`element` なども、同じ名前を付けない。
- `u8`、`u32`、`u64` などには `<<`、`>>` がある（回数は `usize`）。`&` と `|` は無いので、`%` と `/` を使う。小さい型へ直す時は、収まることが分かる形にする（`u8(n % usize(256))`）。

## 2. 確かめは、使う所の前に

桁あふれも証明が要る。引いてから比べると、確かめる式そのものがあふれない。

```pank
fn sum_in(a: usize, b: usize, cap: usize) -> Option<usize> {
    if (a > cap) { return Option<usize>::None; } else { unit };
    if (b > cap - a) { return Option<usize>::None; } else { unit };
    Option<usize>::Some(a + b)
}
```

呼んだ関数の結果の範囲（`blanks` が必ず `len(s)` 以下を返す、など）は、呼んだ側の証明に使えることが多い。**使えないと断られたら、呼んだ側でもう一度比べる。** 元から要る「終わりまで来たか」の確かめを、その場所に置くとよい。

確かめに落ちた時の書き方は3つあり、意味が違う。

| 書き方 | 落ちた時 | 使う所 |
| --- | --- | --- |
| `if` で、要求にある答えを返す | 決めた答え | 入力しだいで起きる事 |
| `assert(i < n)` | プログラムが止まる | 考え違いが無ければ起きない事。中に書けるのは、数、`let` の名前、`len(s)`、計算、比較だけ（関数は呼べない） |
| `if` で、適当な値を返す | **止まらずに、違う答えになる** | 避ける。どうしても書くなら、注釈に残す |

## 3. 範囲は、切って渡す

`span` は、先頭と長さが1つになった、借りた範囲である。入力の全体と位置を持ち回るより、**見てよい部分だけを切って渡す**方が、証明も点検も短い。受け取った関数は、その部分の外を読めない。

```pank
fn blanks(s: span<read,u8>) -> usize {     // s の先頭にある空白の数
    loop (n = usize(0)) {
        if (n >= len(s)) { return n; } else { unit };
        if (read(element(s, n)) == u8(32)) { continue(n + usize(1)); } else { return n; }
    }
}
fn first_mark(line: span<read,u8>) -> Option<u8> {
    let n = blanks(line);
    if (n >= len(line)) { return Option<u8>::None; } else { unit };   // 空白だけの行。次の行の証明にもなる
    let rest = subspan(line, n, len(line) - n);                       // subspan(元, 始まり, 長さ)
    Option<u8>::Some(read(element(rest, usize(0))))
}
fn copy_all(to: span<write,u8>, from: span<read,u8>) -> bool {
    if (len(from) > len(to)) { return false; } else { unit };
    copy_elements(subspan(to, usize(0), len(from)), from);            // 長さは同じにする
    true
}
```

- `span` は引数で渡せるが、返すこと、`struct` や配列に入れること、`loop` や `if` で選ぶことはできない。**入力の中の場所を残す時は、始まりと長さを数で持ち、使う時に元と比べて切る。** その数がどの入力の物かは、コンパイラには分からない。名前と注釈で残す。
- 同じ型の `span` を2つ受け取る関数は、渡す順を間違えても通る。

## 4. 状態は `sum`、欄は1つずつ書く

```pank
sum Door { Shut, Open(usize) }             // Open は、開いている秒数を持つ
fn wait(d: Door) -> Door {
    match d {                              // 全部の場合を書く。足りないと断られる
        Shut => { Door::Shut },
        Open(sec) => { if (sec >= usize(30)) { Door::Shut } else { Door::Open(sec + usize(1)) } },
    }
}
struct Seat { row: u32, taken: bool }
fn sit(seats: span<write,Seat>, i: usize) -> bool {
    if (i >= len(seats)) { return false; } else { unit };
    let seat = element(seats, i);          // 要素への参照
    if (read(seat@taken)) { return false; } else { unit };
    store(seat@taken, true);
    true
}
```

- 場合を足すと、`match` を直し忘れた所を全部コンパイラが示す。**状態を数で持って `==` で比べると、直し忘れは見つからない。** 数が要る時（`struct` の欄や配列には `sum` を入れられない）は、数と `sum` を直す関数を1組だけ作り、ほかでは数を書かない。
- `struct` の欄に、`sum`、`Option`、固定の配列、`span` は入れられない。

## 5. 確保した物は、全部の出口で1度だけ返す

```pank
struct Pile { data: HeapArray<u8>, used: usize }
fn bigger(p: Pile, more: usize) -> Option<Pile> {      // p を受け取り、失敗したら p を解放して None
    let Pile { data, used } = p;                        // 中身を取り出すと、p は使えなくなる
    let n = loan_read(data) { |r| len(array_span(r)) };
    if (more > limit() || n > limit()) { release_heap(data); return Option<Pile>::None; } else { unit };
    match try_heap_array<u8>(n + more) {                // 中身は 0
        None => { release_heap(data); Option<Pile>::None },
        Some(big) => {
            let ok = loan_read(data) { |r| loan_write(big) { |w| copy_all(array_span(w), array_span(r)) } };
            release_heap(data);
            Option<Pile>::Some(Pile { data: big, used: used })
        },
    }
}
```

- `loan_read(x) { |r| … }` と `loan_write(x) { |w| … }` の間だけ、中身を借りられる。その中では `return`、外の `loop` への `continue` と `break` は書けない。結果を値で返し、外で `if` か `match` する。
- 配列は loop の変数にできない。**大きくしながら使う時は、配列を持つ `struct` を `loan_write` で借り、`replace` で入れ替える。** 入れ替える前に、古い配列から得た `span` の `{ }` を終わらせる。

```pank
fn grow(p: ref<write,Pile>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => {
            let ok = loan_write(big) { |w| copy_all(array_span(w), array_span(p@data)) };
            if (ok) { release_heap(replace(p@data, big)); } else { release_heap(big); };
            ok
        },
    }
}
fn push(p: ref<write,Pile>, x: u8) -> bool {           // 足りなければ2倍にする
    let used = read(p@used);
    if (used > limit()) { return false; } else { unit };
    let room = { let s = array_span(p@data); len(s) };
    if (used >= room) { if (!grow(p, used * usize(2) + usize(16))) { return false; } else { unit } } else { unit };
    let s = array_span(p@data);
    if (used >= len(s)) { return false; } else { unit };
    store(element(s, used), x);
    store(p@used, used + usize(1));
    true
}
fn fill(p: ref<write,Pile>, in: span<read,u8>) -> bool {
    loop (i = usize(0)) {
        if (i >= len(in)) { return true; } else { unit };
        if (!push(p, read(element(in, i)))) { return false; } else { unit };
        continue(i + usize(1));
    }
}
export(c) fn twice(nonnull in: span<read,u8>, nonnull out: span<write,u8>) -> i32 {   // 3 はメモリ不足、2 は out が短い
    match try_heap_array<u8>(usize(16)) {
        None => { i32(3) },
        Some(first) => {
            let p = Pile { data: first, used: usize(0) };
            let code = loan_write(p) { |w|                          // この中だけ、p を ref で渡せる
                if (fill(w, in) && fill(w, in)) {
                    let used = read(w@used);
                    let s = array_span(w@data);
                    if (used <= len(s) && copy_all(out, subspan(s, usize(0), used))) { i32(0) } else { i32(2) }
                } else { i32(3) }
            };
            let Pile { data, used } = p;
            release_heap(data);
            code
        },
    }
}
```

- 早く `return` する道ごとに、持っている物を全部 `release_heap` する。忘れても、2度しても断られる。
- 要素にできるのは、数、`bool`、それだけの `struct`。

## 6. C との入口

```pank
export(c) fn upper(nonnull in: span<read,u8>, nonnull out: span<write,u8>, nonnull used: ref<write,usize>) -> i32 {
    store(used, usize(0));
    if (len(in) > len(out)) { return i32(2); } else { unit };
    loop (i = usize(0)) {
        if (i >= len(in) || i >= len(out)) { break unit; } else { unit };
        let c = read(element(in, i));
        store(element(out, i), if (c >= u8(97) && c <= u8(122)) { c - u8(32) } else { c });
        continue(i + usize(1));
    };
    store(used, len(in));
    i32(0)
}
```

これは C の `int32_t upper(const uint8_t *in, size_t in_len, uint8_t *out, size_t out_len, size_t *used)` になる。

## 7. 断られた時

| 診断 | 直し方 |
| --- | --- |
| `SPAN-ELEMENT-BOUNDS`、`SPAN-SUBSPAN-BOUNDS` | すぐ前で、位置か長さを `len` と比べる |
| `…-ADDITION-PRECISION` など | あふれない証明が無い。上限と比べてから計算する |
| `P5-SCOPE-OBLIGATION` | その出口で、確保した物を返していない |
| `P3-USE-AFTER-CONSUME` | 解放した物か、渡した物を使っている |
| `P6-EXHAUSTIVENESS` | `match` に、書いていない場合がある |

1回の検査で、診断がいくつか並ぶことがある。上から直す。後の物は、前の物を直すと消えることがある。

**通っても、答えが正しいとは限らない。** 人が確かめるのは、答えと順番、数で持った位置の持ち主、同じ型の引数の順、`assert` が正しい入力で落ちないこと、「起きないはず」の枝、終わらないくり返し。
