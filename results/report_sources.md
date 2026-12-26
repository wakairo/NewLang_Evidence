第15回（独立R） 測定の結果：ソースと診断

診断は、測ったままの出力です。

## 割れた組（候補）

<details><summary>R09：<code>return</code> は拒否、<code>break</code> と旗は受理</summary>

`return` の形の全体：

```
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn put(s: span<write,u8>, i: usize, v: u8) -> unit {
    if (i < len(s)) { store(element(s, i), v) } else { unit }
}
fn total(s: span<read,u8>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(s)) {
            if (acc <= usize(1000000)) {
                let v = read(element(s, i));
                continue(i + usize(1), acc + usize(v));
            } else { return acc; }
        } else { return acc; }
    }
}
fn finish(d: HeapArray<u8>) -> usize {
    let t = loan_read(d) { |r| total(array_span(r)) };
    release_heap(d);
    t
}
fn work(s: span<read,u8>, x: u8) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(s)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            loop (i = usize(0)) {
                if (i < len(s)) {
                    let v = read(element(s, i));
                    if (v == x) {
                        release_heap(d);
                        return Option<HeapArray<u8>>::None;
                    } else {
                        loan_write(d) { |w| put(array_span(w), i, v) };
                        continue(i + usize(1));
                    }
                } else { return Option<HeapArray<u8>>::Some(d); }
            }
        },
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match work(s, x) {
        None => { usize(7777) },
        Some(d) => { add_cap(usize(10000), finish(d)) },
    }
}
```

候補の診断：

```
/home/user/orig/groups/R09_return.nl:28:13-39:14: error(precision)[P14-LOOP-PRECISION]: cyclic identity/dependency or memory correlation is not representable
```

`break` の形の `work`（受理）：

```
fn work(s: span<read,u8>, x: u8) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(s)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            loop (i = usize(0)) {
                if (i < len(s)) {
                    let v = read(element(s, i));
                    if (v == x) {
                        release_heap(d);
                        break Option<HeapArray<u8>>::None;
                    } else {
                        loan_write(d) { |w| put(array_span(w), i, v) };
                        continue(i + usize(1));
                    }
                } else { break Option<HeapArray<u8>>::Some(d); }
            }
        },
    }
}
```

旗の形の `work`（受理）：

```
fn work(s: span<read,u8>, x: u8) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(s)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            let clean = loop (i = usize(0)) {
                if (i < len(s)) {
                    let v = read(element(s, i));
                    if (v == x) { break false; } else {
                        loan_write(d) { |w| put(array_span(w), i, v) };
                        continue(i + usize(1));
                    }
                } else { break true; }
            };
            if (clean) { Option<HeapArray<u8>>::Some(d) } else {
                release_heap(d);
                Option<HeapArray<u8>>::None
            }
        },
    }
}
```

</details>

<details><summary>R11：<code>return</code> は拒否、<code>break</code> と旗は受理</summary>

`return` の形の全体：

```
struct Pair { from: HeapArray<u8>, to: HeapArray<u8> }
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
}
fn total(s: span<read,u8>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(s)) {
            if (acc <= usize(1000000)) {
                let v = read(element(s, i));
                continue(i + usize(1), acc + usize(v));
            } else { return acc; }
        } else { return acc; }
    }
}
fn load(s: span<read,u8>) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(s)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            loan_write(d) { |w| copy_elements(array_span(w), s) };
            Option<HeapArray<u8>>::Some(d)
        },
    }
}
fn finish(d: HeapArray<u8>) -> usize {
    let t = loan_read(d) { |r| total(array_span(r)) };
    release_heap(d);
    t
}
fn put(s: span<write,u8>, i: usize, v: u8) -> unit {
    if (i < len(s)) { store(element(s, i), v) } else { unit }
}
fn work(a: HeapArray<u8>, b: HeapArray<u8>, x: u8) -> Option<Pair> {
    let n = loan_read(a) { |r| len(array_span(r)) };
    loop (i = usize(0)) {
        if (i < n) {
            let v = loan_read(a) { |r| get(array_span(r), i) };
            if (v == x) { return Option<Pair>::Some(Pair { from: a, to: b }); } else {
                loan_write(b) { |w| put(array_span(w), i, v) };
                continue(i + usize(1));
            }
        } else {
            release_heap(a);
            release_heap(b);
            return Option<Pair>::None;
        }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match load(s) {
        None => { usize(4242) },
        Some(d) => {
            match try_heap_array<u8>(len(s)) {
                None => {
                    release_heap(d);
                    usize(4343)
                },
                Some(e) => {
                    match work(d, e, x) {
                        None => { usize(7777) },
                        Some(p) => {
                            let Pair { from, to } = p;
                            release_heap(from);
                            finish(to)
                        },
                    }
                },
            }
        },
    }
}
```

候補の診断：

```
/home/user/orig/groups/R11_return.nl:39:5-51:6: error(precision)[P14-LOOP-PRECISION]: cyclic identity/dependency or memory correlation is not representable
```

`break` の形の `work`（受理）：

```
fn work(a: HeapArray<u8>, b: HeapArray<u8>, x: u8) -> Option<Pair> {
    let n = loan_read(a) { |r| len(array_span(r)) };
    loop (i = usize(0)) {
        if (i < n) {
            let v = loan_read(a) { |r| get(array_span(r), i) };
            if (v == x) { break Option<Pair>::Some(Pair { from: a, to: b }); } else {
                loan_write(b) { |w| put(array_span(w), i, v) };
                continue(i + usize(1));
            }
        } else {
            release_heap(a);
            release_heap(b);
            break Option<Pair>::None;
        }
    }
}
```

旗の形の `work`（受理）：

```
fn work(a: HeapArray<u8>, b: HeapArray<u8>, x: u8) -> Option<Pair> {
    let n = loan_read(a) { |r| len(array_span(r)) };
    let hit = loop (i = usize(0)) {
        if (i < n) {
            let v = loan_read(a) { |r| get(array_span(r), i) };
            if (v == x) { break true; } else {
                loan_write(b) { |w| put(array_span(w), i, v) };
                continue(i + usize(1));
            }
        } else { break false; }
    };
    if (hit) { Option<Pair>::Some(Pair { from: a, to: b }) } else {
        release_heap(a);
        release_heap(b);
        Option<Pair>::None
    }
}
```

</details>

<details><summary>R13：<code>return</code> は拒否、<code>break</code> と旗は受理</summary>

`return` の形の全体：

```
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
}
fn total(s: span<read,u8>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(s)) {
            if (acc <= usize(1000000)) {
                let v = read(element(s, i));
                continue(i + usize(1), acc + usize(v));
            } else { return acc; }
        } else { return acc; }
    }
}
fn load(s: span<read,u8>) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(s)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            loan_write(d) { |w| copy_elements(array_span(w), s) };
            Option<HeapArray<u8>>::Some(d)
        },
    }
}
fn finish(d: HeapArray<u8>) -> usize {
    let t = loan_read(d) { |r| total(array_span(r)) };
    release_heap(d);
    t
}
fn put(s: span<write,u8>, i: usize, v: u8) -> unit {
    if (i < len(s)) { store(element(s, i), v) } else { unit }
}
fn work(d: HeapArray<u8>, x: u8) -> HeapArray<u8> {
    let n = loan_read(d) { |r| len(array_span(r)) };
    loop (i = usize(0)) {
        if (i < n) {
            let v = loan_read(d) { |r| get(array_span(r), i) };
            if (v == x) { return d; } else {
                loan_write(d) { |w| put(array_span(w), i, u8(0)) };
                continue(i + usize(1));
            }
        } else { return d; }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match load(s) {
        None => { usize(4242) },
        Some(d) => {
            finish(work(d, x))
        },
    }
}
```

候補の診断：

```
/home/user/orig/groups/R13_return.nl:38:5-46:6: error(precision)[P14-LOOP-PRECISION]: cyclic identity/dependency or memory correlation is not representable
```

`break` の形の `work`（受理）：

```
fn work(d: HeapArray<u8>, x: u8) -> HeapArray<u8> {
    let n = loan_read(d) { |r| len(array_span(r)) };
    loop (i = usize(0)) {
        if (i < n) {
            let v = loan_read(d) { |r| get(array_span(r), i) };
            if (v == x) { break d; } else {
                loan_write(d) { |w| put(array_span(w), i, u8(0)) };
                continue(i + usize(1));
            }
        } else { break d; }
    }
}
```

旗の形の `work`（受理）：

```
fn work(d: HeapArray<u8>, x: u8) -> HeapArray<u8> {
    let n = loan_read(d) { |r| len(array_span(r)) };
    let hit = loop (i = usize(0)) {
        if (i < n) {
            let v = loan_read(d) { |r| get(array_span(r), i) };
            if (v == x) { break true; } else {
                loan_write(d) { |w| put(array_span(w), i, u8(0)) };
                continue(i + usize(1));
            }
        } else { break false; }
    };
    if (hit) { d } else { d }
}
```

</details>

<details><summary>R15：<code>return</code> は拒否、<code>break</code> と旗は受理</summary>

`return` の形の全体：

```
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn put32(s: span<write,u32>, i: usize, v: u32) -> unit {
    if (i < len(s)) { store(element(s, i), v) } else { unit }
}
fn total32(s: span<read,u32>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(s)) {
            let v = usize(read(element(s, i)));
            continue(i + usize(1), add_cap(acc, v));
        } else { return acc; }
    }
}
fn work(d: HeapArray<u32>, s: span<read,u8>) -> HeapArray<u32> {
    loop (i = usize(0), sum = u32(0)) {
        if (i < len(s)) {
            if (sum > u32(500)) { return d; } else {
                let next = sum + u32(read(element(s, i)));
                loan_write(d) { |w| put32(array_span(w), i, next) };
                continue(i + usize(1), next);
            }
        } else { return d; }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match try_heap_array<u32>(len(s)) {
        None => { usize(4242) },
        Some(d) => {
            let e = work(d, s);
            let t = loan_read(e) { |r| total32(array_span(r)) };
            release_heap(e);
            t
        },
    }
}
```

候補の診断：

```
/home/user/orig/groups/R15_return.nl:18:5-26:6: error(precision)[P14-LOOP-PRECISION]: cyclic identity/dependency or memory correlation is not representable
```

`break` の形の `work`（受理）：

```
fn work(d: HeapArray<u32>, s: span<read,u8>) -> HeapArray<u32> {
    loop (i = usize(0), sum = u32(0)) {
        if (i < len(s)) {
            if (sum > u32(500)) { break d; } else {
                let next = sum + u32(read(element(s, i)));
                loan_write(d) { |w| put32(array_span(w), i, next) };
                continue(i + usize(1), next);
            }
        } else { break d; }
    }
}
```

旗の形の `work`（受理）：

```
fn work(d: HeapArray<u32>, s: span<read,u8>) -> HeapArray<u32> {
    let stopped = loop (i = usize(0), sum = u32(0), stop = false) {
        if (stop) { break true; } else {
            if (i < len(s)) {
                if (sum > u32(500)) { continue(i, sum, true); } else {
                    let next = sum + u32(read(element(s, i)));
                    loan_write(d) { |w| put32(array_span(w), i, next) };
                    continue(i + usize(1), next, false);
                }
            } else { break false; }
        }
    };
    if (stopped) { d } else { d }
}
```

</details>

## そのほかの、候補で断られた正しい例

<details><summary>R03_return</summary>

```
fn work(s: span<read,u8>, cap: u8) -> usize {
    let limit = i32(cap);
    loop (i = usize(0), sum = i32(0)) {
        if (sum > limit) { return i; } else {
            if (i < len(s)) {
                let v = read(element(s, i));
                continue(i + usize(1), sum + i32(v));
            } else { return i; }
        }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    work(s, x)
}
```

候補の診断：

```
/home/user/orig/groups/R03_return.nl:7:44-7:45: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved
```

</details>

<details><summary>R03_break</summary>

```
fn work(s: span<read,u8>, cap: u8) -> usize {
    let limit = i32(cap);
    loop (i = usize(0), sum = i32(0)) {
        if (sum > limit) { break i; } else {
            if (i < len(s)) {
                let v = read(element(s, i));
                continue(i + usize(1), sum + i32(v));
            } else { break i; }
        }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    work(s, x)
}
```

候補の診断：

```
/home/user/orig/groups/R03_break.nl:7:44-7:45: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved
```

</details>

<details><summary>R03_flag</summary>

```
struct Stop { hit: bool, at: usize }
fn work(s: span<read,u8>, cap: u8) -> usize {
    let limit = i32(cap);
    let Stop { hit, at } = loop (i = usize(0), sum = i32(0)) {
        if (sum > limit) { break Stop { hit: true, at: i }; } else {
            if (i < len(s)) {
                let v = read(element(s, i));
                continue(i + usize(1), sum + i32(v));
            } else { break Stop { hit: false, at: usize(0) }; }
        }
    };
    if (hit) { at } else { len(s) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    work(s, x)
}
```

候補の診断：

```
/home/user/orig/groups/R03_flag.nl:8:44-8:45: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved
```

</details>

<details><summary>C01</summary>

```
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn total(s: span<read,u8>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(s)) {
            if (acc <= usize(1000000)) {
                let v = read(element(s, i));
                continue(i + usize(1), acc + usize(v));
            } else { return acc; }
        } else { return acc; }
    }
}
fn header(x: u8) -> Array<u8,4> {
    Array<u8,4>{u8(1), x, u8(3), u8(4)}
}
fn build(x: u8) -> Option<HeapArray<u8>> {
    let h = header(x);
    match try_heap_array<u8>(usize(6)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            loan_write(d) { |w|
                loan_read(h) { |r|
                    let to = array_span(w);
                    copy_elements(subspan(to, usize(2), usize(4)), array_span(r))
                }
            };
            Option<HeapArray<u8>>::Some(d)
        },
    }
}
fn finish(d: HeapArray<u8>) -> usize {
    let t = loan_read(d) { |r| total(array_span(r)) };
    release_heap(d);
    t
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match build(x) {
        None => { usize(4242) },
        Some(d) => {
            let first = loan_read(d) { |r| total(subspan(array_span(r), usize(0), usize(3))) };
            let all = finish(d);
            let scaled = if (first <= usize(1000)) { first * usize(1000) } else { usize(0) };
            add_cap(scaled, all)
        },
    }
}
```

候補の診断：

```
/home/user/orig/combo/C01.nl:43:50-43:92: error(precision)[SPAN-SUBSPAN-BOUNDS]: subspan needs proved start and extent
```

</details>

<details><summary>C04</summary>

```
fn hash(s: span<read,u8>, seed: m32) -> m32 {
    loop (i = usize(0), h = seed) {
        if (i < len(s)) {
            let v = m32(read(element(s, i)));
            let mixed = h * m32(16777619);
            continue(i + usize(1), mixed + v);
        } else { return h; }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    let h = hash(s, m32(2166136261));
    let g = -h;
    let back = h + g;
    if (back == m32(0)) { usize(h - m32(x)) } else { usize(0) }
}
```

候補の診断：

```
/home/user/orig/combo/C04.nl:12:13-12:14: error(unsupported)[P5-EXPECTED-EXPRESSION]: expected name, call, registered aggregate or lexical block
```

</details>

<details><summary>C05</summary>

```
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn sum4(a: Array<u8,4>, seen: ref<write,usize>) -> unit {
    consume_array(a, { |v: u8|
        let old = read(seen);
        if (old <= usize(100000)) { store(seen, old + usize(v)) } else { unit }
    })
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    let a = Array<u8,4>{x, u8(2), u8(3), x};
    let n = usize(0);
    loan_write(n) { |w| sum4(a, w) };
    loan_write(a) { |w| store(element(array_span(w), usize(1)), u8(200)) };
    loan_write(n) { |w| sum4(a, w) };
    add_cap(n, len(s))
}
```

候補の診断：

```
/home/user/orig/combo/C05.nl:7:24-7:25: error(unsupported)[P5-EXPECTED-EXPRESSION]: expected name, call, registered aggregate or lexical block
```

</details>

<details><summary>C09</summary>

```
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn total(s: span<read,u8>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(s)) {
            if (acc <= usize(1000000)) {
                let v = read(element(s, i));
                continue(i + usize(1), acc + usize(v));
            } else { return acc; }
        } else { return acc; }
    }
}
fn set_last(row: ref<write,Array<u8,4>>, v: u8) -> unit {
    let s = array_span(row);
    store(element(s, usize(3)), v)
}
fn row_total(row: ref<read,Array<u8,4>>) -> usize {
    total(array_span(row))
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match try_heap_array<Array<u8,4>>(usize(3)) {
        None => { usize(4242) },
        Some(d) => {
            loan_write(d) { |w|
                let rows = array_span(w);
                store(element(rows, usize(1)), Array<u8,4>{x, x, u8(1), u8(0)});
                set_last(element(rows, usize(2)), u8(50))
            };
            let t = loan_read(d) { |r|
                let rows = array_span(r);
                let mid = row_total(element(rows, usize(1)));
                let end = row_total(element(rows, usize(2)));
                add_cap(mid, end)
            };
            release_heap(d);
            add_cap(t, len(s))
        },
    }
}
```

候補の診断：

```
/home/user/orig/combo/C09.nl:30:26-30:49: error(precision)[P7-SINGULAR-REF-PRECISION]: operation requires a concrete referent; joined ref facts are retained
```

</details>

<details><summary>C11</summary>

```
fn put_be(out: span<write,u8>, v: u32) -> bool {
    if (len(out) == usize(4)) {
        let a = v >> usize(24);
        let b = v >> usize(16);
        let c = v >> usize(8);
        store(element(out, usize(0)), u8(a % u32(256)));
        store(element(out, usize(1)), u8(b % u32(256)));
        store(element(out, usize(2)), u8(c % u32(256)));
        store(element(out, usize(3)), u8(v % u32(256)));
        true
    } else { false }
}
fn get_be(s: span<read,u8>) -> Option<u32> {
    if (len(s) == usize(4)) {
        let a = u32(read(element(s, usize(0)))) << usize(24);
        let b = u32(read(element(s, usize(1)))) * u32(65536);
        let c = u32(read(element(s, usize(2)))) * u32(256);
        let d = u32(read(element(s, usize(3))));
        let low = b + c;
        let low2 = low + d;
        if (a <= u32(4278190080)) { Option<u32>::Some(a + low2) } else { Option<u32>::None }
    } else { Option<u32>::None }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    let v = u32(x) * u32(16843009);
    let buf = Array<u8,6>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(77)};
    let ok = loan_write(buf) { |w| put_be(subspan(array_span(w), usize(1), usize(4)), v) };
    let got = loan_read(buf) { |r| get_be(subspan(array_span(r), usize(1), usize(4))) };
    let edge = loan_read(buf) { |r| read(element(array_span(r), usize(5))) };
    match got {
        None => { usize(1) },
        Some(back) => {
            if (ok && back == v && edge == u8(77)) { usize(back) } else { usize(2) }
        },
    }
}
```

候補の診断：

```
/home/user/orig/combo/C11.nl:15:50-15:51: error(unsupported)[P5-EXPECTED-EXPRESSION]: expected name, call, registered aggregate or lexical block
```

</details>

<details><summary>C13</summary>

```
fn quotient(a: i32, b: i32) -> Result<i32,u8> {
    if (b == i32(0)) { return Result<i32,u8>::Err(u8(1)); } else {
        if (a == i32(-2147483648)) { return Result<i32,u8>::Err(u8(2)); } else { return Result<i32,u8>::Ok(a / b); }
    }
}
fn scaled(v: i32, r: i32) -> i32 {
    if (v > i32(-1000) && v < i32(1000) && r > i32(-300) && r < i32(300)) {
        let big = v * i32(1000);
        big + r
    } else { i32(0) }
}
fn twice(a: i32, b: i32) -> Result<i32,u8> {
    let q = match quotient(a, b) {
        Ok(v) => { v },
        Err(e) => { return Result<i32,u8>::Err(e); },
    };
    let r = if (b == i32(0)) { i32(0) } else { a % b };
    match quotient(q, i32(2)) {
        Ok(v) => {
            if (v > i32(-1000) && v < i32(1000) && r > i32(-300) && r < i32(300)) {
                Result<i32,u8>::Ok(scaled(v, r))
            } else { Result<i32,u8>::Err(u8(3)) }
        },
        Err(e) => { Result<i32,u8>::Err(e) },
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    let n = if (len(s) < usize(100)) { i32(len(s)) } else { i32(100) };
    let top = i32(-7) * n;
    match twice(top, i32(x)) {
        Ok(v) => { if (v <= i32(0) && v > i32(-2000000)) { usize(i32(0) - v) } else { usize(7000000) } },
        Err(e) => { usize(e) + usize(8000000) },
    }
}
```

候補の診断：

```
/home/user/orig/combo/C13.nl:29:23-29:24: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved
```

</details>

<details><summary>C15</summary>

```
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn bump(e: ref<write,Option<u8>>) -> usize {
    match e {
        None => { usize(1) },
        Some(v) => {
            let old = read(v);
            store(v, u8(9));
            usize(old)
        },
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    let a = Array<Option<u8>,4>{Option<u8>::None, Option<u8>::Some(x), Option<u8>::Some(u8(3)), Option<u8>::None};
    let got = loan_write(a) { |w|
        let t = array_span(w);
        let p = bump(element(t, usize(0)));
        let q = bump(element(t, usize(1)));
        store(element(t, usize(3)), Option<u8>::Some(u8(20)));
        let u = bump(element(t, usize(3)));
        add_cap(add_cap(p, q), u)
    };
    let after = loan_read(a) { |r|
        match read(element(array_span(r), usize(1))) {
            None => { usize(0) },
            Some(v) => { usize(v) },
        }
    };
    let part = add_cap(got, len(s));
    add_cap(part, if (after == usize(9)) { usize(1000) } else { usize(0) })
}
```

候補の診断：

```
/home/user/orig/combo/C15.nl:20:22-20:42: error(precision)[P8-SCOPED-COPY-ACTUAL]: cannot relate the Copy ref to its current lexical root
```

</details>

<details><summary>C29</summary>

```
fn bump(r: ref<write,u32>, by: u32) -> bool {
    let old = read(r);
    if (old <= u32(1000) && by <= u32(1000)) {
        store(r, old + by);
        true
    } else { false }
}
export(c) fn histogram(nonnull s: span<read,u8>, nonnull bins: ref<write,Array<u32,4>>) -> bool {
    let b = array_span(bins);
    loop (i = usize(0)) {
        if (i < len(s)) {
            let k = usize(read(element(s, i)) / u8(64));
            if (k < len(b)) {
                if (bump(element(b, k), u32(1))) { continue(i + usize(1)); } else { return false; }
            } else { return false; }
        } else { return true; }
    }
}
```

候補の診断：

```
/home/user/orig/combo/C29.nl:2:20-2:21: error(precision)[P7-SINGULAR-REF-PRECISION]: operation requires a concrete referent; joined ref facts are retained
/home/user/orig/combo/C29.nl:14:21-14:48: note: while checking this call
```

</details>

<details><summary>N03_ring_queue</summary>

```
struct Ring { data: HeapArray<u8>, head: usize, count: usize }
fn put(q: ref<write,Ring>, v: u8) -> bool {
    let all = array_span(q@data);
    let n = len(all);
    let head = read(q@head);
    let count = read(q@count);
    if (count < n && head < n) {
        let room = n - head;
        let at = if (count < room) { head + count } else { count - room };
        if (at < n) {
            store(element(all, at), v);
            store(q@count, count + usize(1));
            true
        } else { false }
    } else { false }
}
fn get(q: ref<write,Ring>) -> Option<u8> {
    let all = array_span(q@data);
    let n = len(all);
    let head = read(q@head);
    let count = read(q@count);
    if (count > usize(0) && head < n) {
        let v = read(element(all, head));
        let next = head + usize(1);
        store(q@head, if (next < n) { next } else { usize(0) });
        store(q@count, count - usize(1));
        Option<u8>::Some(v)
    } else { Option<u8>::None }
}
fn feed(q: ref<write,Ring>, s: span<read,u8>) -> usize {
    loop (i = usize(0), dropped = usize(0)) {
        if (i < len(s)) {
            if (put(q, read(element(s, i)))) { continue(i + usize(1), dropped); } else {
                let gone = get(q);
                let again = put(q, read(element(s, i)));
                if (dropped < i || dropped == i) {
                    if (again) { continue(i + usize(1), add_cap(dropped, usize(1))); } else { return dropped; }
                } else { return dropped; }
            }
        } else { return dropped; }
    }
}
fn drain(q: ref<write,Ring>) -> usize {
    loop (acc = usize(0)) {
        match get(q) {
            None => { return acc; },
            Some(v) => {
                if (acc <= usize(100000)) {
                    let tens = acc * usize(10);
                    continue(tens + usize(v));
                } else { return acc; }
            },
        }
    }
}
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match try_heap_array<u8>(usize(x)) {
        None => { usize(4242) },
        Some(d) => {
            let q = Ring { data: d, head: usize(0), count: usize(0) };
            let dropped = loan_write(q) { |w| feed(w, s) };
            let rest = loan_write(q) { |w| drain(w) };
            let Ring { data, head, count } = q;
            release_heap(data);
            if (count == usize(0) && head < usize(256)) {
                add_cap(if (dropped <= usize(9)) { dropped * usize(100000) } else { usize(0) }, rest)
            } else { usize(1) }
        },
    }
}
```

候補の診断：

```
/home/user/orig/normal/N03_ring_queue.nl:22:5-28:32: error(precision)[P6-JOIN-PRECISION]: branch post-state/result needs a richer relational join than P6 supports
```

</details>

<details><summary>N05_hex_decode</summary>

```
sum Decoded { Bytes(HeapArray<u8>), OddLength, BadDigit(usize), NoMemory, }
fn digit(c: u8) -> Option<u8> {
    if (c >= u8(48) && c <= u8(57)) { return Option<u8>::Some(c - u8(48)); } else { unit };
    if (c >= u8(97) && c <= u8(102)) { return Option<u8>::Some(c - u8(87)); } else { unit };
    Option<u8>::None
}
fn pair(a: u8, b: u8) -> Option<u8> {
    let hi = match digit(a) {
        None => { return Option<u8>::None; },
        Some(v) => { v },
    };
    let lo = match digit(b) {
        None => { return Option<u8>::None; },
        Some(v) => { v },
    };
    if (hi < u8(16) && lo < u8(16)) {
        let top = hi * u8(16);
        Option<u8>::Some(top + lo)
    } else { Option<u8>::None }
}
fn decode(s: span<read,u8>) -> Decoded {
    let n = len(s);
    let odd = n % usize(2);
    if (odd == usize(1)) { return Decoded::OddLength; } else { unit };
    match try_heap_array<u8>(n / usize(2)) {
        None => { return Decoded::NoMemory; },
        Some(d) => {
            loop (i = usize(0), k = usize(0)) {
                if (i < n) {
                    let j = i + usize(1);
                    if (j < n) {
                        match pair(read(element(s, i)), read(element(s, j))) {
                            None => {
                                release_heap(d);
                                return Decoded::BadDigit(i);
                            },
                            Some(v) => {
                                let kept = loan_write(d) { |w|
                                    let out = array_span(w);
                                    if (k < len(out)) {
                                        store(element(out, k), v);
                                        true
                                    } else { false }
                                };
                                if (kept && k < n) { continue(j + usize(1), k + usize(1)); } else {
                                    release_heap(d);
                                    return Decoded::BadDigit(n);
                                }
                            },
                        }
                    } else {
                        release_heap(d);
                        return Decoded::OddLength;
                    }
                } else { return Decoded::Bytes(d); }
            }
        },
    }
}
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn total(s: span<read,u8>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(s)) {
            if (acc <= usize(1000000)) {
                let v = read(element(s, i));
                continue(i + usize(1), acc + usize(v));
            } else { return acc; }
        } else { return acc; }
    }
}
fn finish(d: HeapArray<u8>) -> usize {
    let t = loan_read(d) { |r| total(array_span(r)) };
    release_heap(d);
    t
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match decode(s) {
        OddLength => { usize(70001) },
        NoMemory => { usize(4242) },
        BadDigit(at) => { add_cap(usize(80000), at) },
        Bytes(d) => { finish(d) },
    }
}
```

候補の診断：

```
/home/user/orig/normal/N05_hex_decode.nl:28:13-56:14: error(precision)[P14-LOOP-PRECISION]: cyclic identity/dependency or memory correlation is not representable
```

</details>

<details><summary>N06_two_stage_job</summary>

```
struct Job { input: HeapArray<u8>, output: HeapArray<u16> }
sum Opened { Ready(Job), NoMemory(usize), TooBig(usize), }
fn load(s: span<read,u8>) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(s)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            loan_write(d) { |w| copy_elements(array_span(w), s) };
            Option<HeapArray<u8>>::Some(d)
        },
    }
}
fn open(s: span<read,u8>, limit: u8) -> Opened {
    let input = match load(s) {
        None => { return Opened::NoMemory(usize(1)); },
        Some(d) => { d },
    };
    let output = match try_heap_array<u16>(len(s)) {
        None => {
            release_heap(input);
            return Opened::NoMemory(usize(2));
        },
        Some(d) => { d },
    };
    loop (i = usize(0)) {
        if (i < len(s)) {
            let v = read(element(s, i));
            if (v > limit) {
                release_heap(input);
                release_heap(output);
                return Opened::TooBig(i);
            } else {
                loan_write(output) { |w|
                    let out = array_span(w);
                    if (i < len(out)) { store(element(out, i), u16(v) * u16(3)) } else { unit }
                };
                continue(i + usize(1));
            }
        } else { return Opened::Ready(Job { input: input, output: output }); }
    }
}
fn last(j: ref<read,Job>) -> usize {
    let a = array_span(j@input);
    let b = array_span(j@output);
    let n = len(a);
    if (n > usize(0) && n == len(b)) {
        let k = n - usize(1);
        usize(read(element(a, k))) + usize(read(element(b, k)))
    } else { usize(0) }
}
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match open(s, x) {
        NoMemory(stage) => { add_cap(usize(4000), stage) },
        TooBig(at) => { add_cap(usize(80000), at) },
        Ready(j) => {
            let r = loan_read(j) { |q| last(q) };
            let Job { input, output } = j;
            release_heap(input);
            release_heap(output);
            r
        },
    }
}
```

候補の診断：

```
/home/user/orig/normal/N06_two_stage_job.nl:24:5-39:6: error(precision)[P14-LOOP-PRECISION]: cyclic identity/dependency or memory correlation is not representable
```

</details>

## CHECKは通り、Cのコンパイルで失敗した例（mainだけ。候補は0本）

<details><summary>C21</summary>

```
extern(c) type Handle;
export(c) fn width(nonnull h: ref<read,Handle>, nonnull s: span<read,u8>) -> usize {
    len(s)
}
```

mainが生成したCへの、GCC 14.4.0 `-O3` の診断（4構成とも失敗）：

```
main/C21/unit.c:23:30: error: unknown type name 'nl_type_10'
   23 | static size_t nl_fn_10(const nl_type_10 *const nl_local_3, const nl_read_span_type_6 nl_local_4);
      |                              ^~~~~~~~~~
main/C21/unit.c:25:30: error: unknown type name 'nl_type_10'
   25 | static size_t nl_fn_10(const nl_type_10 *const nl_local_3, const nl_read_span_type_6 nl_local_4)
      |                              ^~~~~~~~~~
```

</details>

<details><summary>C24</summary>

```
extern(c) type Handle;
fn touch(h: ref<write,Handle>, times: usize) -> usize { times }
fn look(h: ref<read,Handle>, times: usize) -> usize { times }
fn both(h: ref<write,Handle>, times: usize) -> usize {
    let a = touch(h, times);
    let b = look(h, times);
    if (a == b) { a } else { usize(0) }
}
export(c) fn idle(nonnull h: ref<write,Handle>, x: u8) -> usize {
    both(h, usize(x))
}
export(c) fn nothing(nonnull h: ref<read,Handle>) -> unit { unit }
```

mainが生成したCへの、GCC 14.4.0 `-O3` の診断（4構成とも失敗）：

```
main/C24/unit.c:21:24: error: unknown type name 'nl_type_10'
   21 | static size_t nl_fn_14(nl_type_10 *const nl_local_7, const size_t nl_local_8);
      |                        ^~~~~~~~~~
main/C24/unit.c:22:30: error: unknown type name 'nl_type_10'
   22 | static size_t nl_fn_12(const nl_type_10 *const nl_local_10, const size_t nl_local_11);
      |                              ^~~~~~~~~~
main/C24/unit.c:23:24: error: unknown type name 'nl_type_10'
   23 | static size_t nl_fn_10(nl_type_10 *const nl_local_5, const size_t nl_local_6);
      |                        ^~~~~~~~~~
main/C24/unit.c:24:24: error: unknown type name 'nl_type_10'
   24 | static size_t nl_fn_11(nl_type_10 *const nl_local_3, const uint8_t nl_local_4);
      |                        ^~~~~~~~~~
main/C24/unit.c:25:28: error: unknown type name 'nl_type_10'
   25 | static void nl_fn_13(const nl_type_10 *const nl_local_14);
      |                            ^~~~~~~~~~
main/C24/unit.c:27:24: error: unknown type name 'nl_type_10'
   27 | static size_t nl_fn_14(nl_type_10 *const nl_local_7, const size_t nl_local_8)
      |                        ^~~~~~~~~~
main/C24/unit.c:34:30: error: unknown type name 'nl_type_10'
   34 | static size_t nl_fn_12(const nl_type_10 *const nl_local_10, const size_t nl_local_11)
      |                              ^~~~~~~~~~
main/C24/unit.c:41:24: error: unknown type name 'nl_type_10'
   41 | static size_t nl_fn_10(nl_type_10 *const nl_local_5, const size_t nl_local_6)
      |                        ^~~~~~~~~~
main/C24/unit.c:65:24: error: unknown type name 'nl_type_10'
   65 | static size_t nl_fn_11(nl_type_10 *const nl_local_3, const uint8_t nl_local_4)
      |                        ^~~~~~~~~~
main/C24/unit.c:75:28: error: unknown type name 'nl_type_10'
   75 | static void nl_fn_13(const nl_type_10 *const nl_local_14)
      |                            ^~~~~~~~~~
main/C24/unit.c: In function 'nl_entry_unit_idle':
main/C24/unit.c:96:12: error: implicit declaration of function 'nl_fn_11'; did you mean 'nl_fn_13'? [-Wimplicit-function-declaration]
   96 |     return nl_fn_11(nl_a0, nl_a1);
      |            ^~~~~~~~
      |            nl_fn_13
```

</details>



---
_Generated by [Claude Code](https://claude.ai/code)_
