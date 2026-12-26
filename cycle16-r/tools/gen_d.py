# 組4: 普通のプログラム 7本
MAIN = '''
fn main() -> unit {
    let seen = t(usize(0));
    unit
}
'''
D = {}
def prog(name, what, runs, fails, src): D[name] = dict(what=what, runs=runs, fails=fails, src=src.strip('\n')+'\n'+MAIN)

prog('d01_ring_queue','輪のキュー。追加、取り出し、満杯と空',
 [(0,123,1,1),(1,4056,1,1),(2,99,1,1)], [(0,1,7777,0,0)], '''
struct Queue { items: HeapArray<u32>, head: usize, count: usize }

fn wrap(i: usize, cap: usize) -> usize {
    if (i < cap) { i } else { i - cap }
}

fn enqueue(q: ref<write,Queue>, x: u32) -> bool {
    let s = array_span(q@items);
    let cap = len(s);
    let head = read(q@head);
    let count = read(q@count);
    if (count < cap && head < cap) {
        let room = cap - head;
        let at = if (count < room) { head + count } else { count - room };
        if (at < cap) {
            store(element(s, at), x);
            store(q@count, count + usize(1));
            return true;
        } else {
            return false;
        }
    } else {
        return false;
    }
}

fn dequeue(q: ref<write,Queue>) -> Option<u32> {
    let s = array_span(q@items);
    let head = read(q@head);
    let count = read(q@count);
    if (count > usize(0) && head < len(s)) {
        let x = read(element(s, head));
        store(q@head, wrap(head + usize(1), len(s)));
        store(q@count, count - usize(1));
        return Option<u32>::Some(x);
    } else {
        return Option<u32>::None;
    }
}

fn next_digit(q: ref<write,Queue>, acc: u64) -> u64 {
    match dequeue(q) {
        None => { acc },
        Some(x) => {
            let high = mul(acc, u64(10));
            add(high, u64(x))
        },
    }
}

fn scenario(q: ref<write,Queue>, k: usize) -> u64 {
    let a = enqueue(q, u32(1));
    let b = enqueue(q, u32(2));
    let c = enqueue(q, u32(3));
    if (k == usize(0)) {
        let x = next_digit(q, u64(0));
        let y = next_digit(q, x);
        next_digit(q, y)
    } else {
        if (k == usize(1)) {
            let x = next_digit(q, u64(0));
            let y = next_digit(q, x);
            let z = next_digit(q, y);
            let d = enqueue(q, u32(4));
            let e = enqueue(q, u32(0));
            let f = enqueue(q, u32(5));
            let first = next_digit(q, u64(0));
            let g = enqueue(q, u32(6));
            let p1 = next_digit(q, first);
            let p2 = next_digit(q, p1);
            next_digit(q, p2)
        } else {
            let full = enqueue(q, u32(9));
            if (full) { u64(1) } else { u64(99) }
        }
    }
}

export(c) fn t(k: usize) -> u64 {
    match try_heap_array<u32>(usize(3)) {
        None => { u64(7777) },
        Some(h) => {
            let q = Queue { items: h, head: usize(0), count: usize(0) };
            let out = loan_write(q) { |w| scenario(w, k) };
            let Queue { items, head, count } = q;
            release_heap(items);
            out
        },
    }
}
''')
prog('d02_bracket_stack','スタックで括弧の対応を確かめる。早い return が複数',
 [(0,1,1,1),(1,203,1,1),(2,302,1,1),(3,404,1,1)], [(0,1,7777,0,0)], '''
struct Stack { data: HeapArray<u8>, used: usize }
sum Check { Balanced, Mismatch(usize), Unclosed(usize), TooDeep(usize), }

fn push(st: ref<write,Stack>, x: u8) -> bool {
    let d = array_span(st@data);
    let at = read(st@used);
    if (at < len(d)) {
        store(element(d, at), x);
        store(st@used, at + usize(1));
        true
    } else {
        false
    }
}

fn pop(st: ref<write,Stack>) -> Option<u8> {
    let d = array_span(st@data);
    let u = read(st@used);
    if (u == usize(0)) {
        return Option<u8>::None;
    } else {
        let top = u - usize(1);
        if (top < len(d)) {
            store(st@used, top);
            return Option<u8>::Some(read(element(d, top)));
        } else {
            return Option<u8>::None;
        }
    }
}

fn check(st: ref<write,Stack>, text: span<read,u8>) -> Check {
    loop (i = usize(0)) {
        if (i < len(text)) {
            let c = read(element(text, i));
            if (c == u8(40) || c == u8(91)) {
                if (push(st, c)) {
                    continue(i + usize(1));
                } else {
                    return Check::TooDeep(i);
                }
            } else {
                let want = if (c == u8(41)) { u8(40) } else { u8(91) };
                match pop(st) {
                    None => { return Check::Mismatch(i); },
                    Some(open) => {
                        if (open == want) { continue(i + usize(1)); } else { return Check::Mismatch(i); }
                    },
                }
            }
        } else {
            let left = read(st@used);
            if (left == usize(0)) { return Check::Balanced; } else { return Check::Unclosed(left); }
        }
    }
}

fn code(c: Check) -> u64 {
    match c {
        Balanced => { u64(1) },
        Mismatch(i) => { add(u64(200), u64(i)) },
        Unclosed(n) => { add(u64(300), u64(n)) },
        TooDeep(i) => { add(u64(400), u64(i)) },
    }
}

fn pick(k: usize) -> Array<u8,6> {
    if (k == usize(0)) {
        Array<u8,6>{u8(40), u8(91), u8(93), u8(40), u8(41), u8(41)}
    } else {
        if (k == usize(1)) {
            Array<u8,6>{u8(40), u8(41), u8(91), u8(41), u8(40), u8(41)}
        } else {
            if (k == usize(2)) {
                Array<u8,6>{u8(40), u8(40), u8(91), u8(93), u8(40), u8(41)}
            } else {
                Array<u8,6>{u8(40), u8(40), u8(40), u8(40), u8(40), u8(41)}
            }
        }
    }
}

export(c) fn t(k: usize) -> u64 {
    match try_heap_array<u8>(usize(4)) {
        None => { u64(7777) },
        Some(h) => {
            let st = Stack { data: h, used: usize(0) };
            let text = pick(k);
            let c = loan_write(st) { |w| loan_read(text) { |r| check(w, array_span(r)) } };
            let Stack { data, used } = st;
            release_heap(data);
            code(c)
        },
    }
}
''')
prog('d03_table_upsert','鍵と回数の表。あれば足し、なければ空きに入れる',
 [(0,3021,0,0),(1,3001,0,0),(7,3000,0,0),(9,3000,0,0)], [], '''
struct Row { live: bool, key: u32, hits: u32 }
sum Upsert { Updated(usize), Inserted(usize), NoRoom, }

fn upsert(rows: span<write,Row>, key: u32) -> Upsert {
    loop (i = usize(0)) {
        if (i < len(rows)) {
            let row = element(rows, i);
            if (read(row@live)) {
                if (read(row@key) == key) {
                    store(row@hits, inc(read(row@hits)));
                    return Upsert::Updated(i);
                } else {
                    continue(i + usize(1));
                }
            } else {
                store(row, Row { live: true, key: key, hits: u32(1) });
                return Upsert::Inserted(i);
            }
        } else {
            return Upsert::NoRoom;
        }
    }
}

fn hits(rows: span<read,Row>, key: u32) -> u32 {
    loop (i = usize(0)) {
        if (i < len(rows)) {
            let row = element(rows, i);
            if (read(row@live) && read(row@key) == key) { return read(row@hits); } else { continue(i + usize(1)); }
        } else {
            return u32(0);
        }
    }
}

fn count_all(rows: span<write,Row>, keys: span<read,u32>) -> u64 {
    loop (i = usize(0), lost = u64(0)) {
        if (i < len(keys)) {
            match upsert(rows, read(element(keys, i))) {
                Updated(at) => { continue(i + usize(1), lost); },
                Inserted(at) => { continue(i + usize(1), lost); },
                NoRoom => { continue(i + usize(1), add(lost, u64(1))); },
            }
        } else {
            return lost;
        }
    }
}

export(c) fn t(k: usize) -> u64 {
    let rows = Array<Row,3>{
        Row { live: false, key: u32(0), hits: u32(0) },
        Row { live: false, key: u32(0), hits: u32(0) },
        Row { live: false, key: u32(0), hits: u32(0) }
    };
    let keys = Array<u32,8>{u32(5), u32(1), u32(5), u32(8), u32(7), u32(5), u32(9), u32(7)};
    let lost = loan_write(rows) { |w| loan_read(keys) { |r| count_all(array_span(w), array_span(r)) } };
    let base = mul(lost, u64(1000));
    loan_read(rows) { |r|
        let s = array_span(r);
        if (k == usize(0)) {
            let five = mul(u64(hits(s, u32(5))), u64(7));
            add(base, five)
        } else {
            let want = if (k == usize(1)) { u32(1) } else { if (k == usize(7)) { u32(7) } else { u32(9) } };
            add(base, u64(hits(s, want)))
        }
    }
}
''')
prog('d04_growing_vector','伸びる配列への追加。新しい領域へ写して、古い領域を解放する',
 [(0,0,1,1),(2,203,1,1),(5,515,3,3)], [(5,1,7777,0,0),(5,2,8203,1,1),(5,3,8410,2,2)], '''
struct Vec { data: HeapArray<u32>, used: usize }
sum Grown { Ok(Vec), Failed(Vec), }

fn grow(v: Vec) -> Grown {
    let cap = loan_read(v) { |r| len(array_span(r@data)) };
    if (cap <= usize(1000)) {
        let want = cap * usize(2);
        match try_heap_array<u32>(want) {
            None => { return Grown::Failed(v); },
            Some(fresh) => {
                let Vec { data, used } = v;
                loan_write(fresh) { |w|
                    loan_read(data) { |r|
                        let to = array_span(w);
                        let from = array_span(r);
                        if (len(from) <= len(to)) {
                            copy_elements(subspan(to, usize(0), len(from)), from)
                        } else {
                            unit
                        }
                    }
                };
                release_heap(data);
                return Grown::Ok(Vec { data: fresh, used: used });
            },
        }
    } else {
        return Grown::Failed(v);
    }
}

fn put(v: ref<write,Vec>, x: u32) -> bool {
    let d = array_span(v@data);
    let at = read(v@used);
    if (at < len(d)) {
        store(element(d, at), x);
        store(v@used, at + usize(1));
        true
    } else {
        false
    }
}

fn append(v: Vec, x: u32) -> Grown {
    if (loan_write(v) { |w| put(w, x) }) {
        Grown::Ok(v)
    } else {
        match grow(v) {
            Failed(old) => { Grown::Failed(old) },
            Ok(big) => {
                if (loan_write(big) { |w| put(w, x) }) { Grown::Ok(big) } else { Grown::Failed(big) }
            },
        }
    }
}

fn finish(v: Vec, base: u64) -> u64 {
    let Vec { data, used } = v;
    let total = loan_read(data) { |r|
        let s = array_span(r);
        loop (i = usize(0), acc = u64(0)) {
            if (i < len(s) && i < used) {
                continue(i + usize(1), add(acc, u64(read(element(s, i)))));
            } else {
                break acc;
            }
        }
    };
    release_heap(data);
    let high = mul(u64(used), u64(100));
    let sum = add(high, base);
    add(sum, total)
}

fn step(v: Vec, k: usize, i: usize) -> Grown {
    if (i <= k && i <= usize(5)) { append(v, u32(i)) } else { Grown::Ok(v) }
}

export(c) fn t(k: usize) -> u64 {
    match try_heap_array<u32>(usize(2)) {
        None => { u64(7777) },
        Some(h) => {
            let v0 = Vec { data: h, used: usize(0) };
            let v1 = match step(v0, k, usize(1)) { Ok(v) => { v }, Failed(v) => { return finish(v, u64(8000)); }, };
            let v2 = match step(v1, k, usize(2)) { Ok(v) => { v }, Failed(v) => { return finish(v, u64(8000)); }, };
            let v3 = match step(v2, k, usize(3)) { Ok(v) => { v }, Failed(v) => { return finish(v, u64(8000)); }, };
            let v4 = match step(v3, k, usize(4)) { Ok(v) => { v }, Failed(v) => { return finish(v, u64(8000)); }, };
            match step(v4, k, usize(5)) {
                Ok(v) => { finish(v, u64(0)) },
                Failed(v) => { finish(v, u64(8000)) },
            }
        },
    }
}
''')
prog('d05_parse_into_table','「名前=数;」の列を解析して表に入れる。誤りの位置を返す',
 [(0,2112,1,1),(1,503,1,1),(2,602,1,1)], [(0,1,7777,0,0)], '''
struct Entry { name: u8, value: u32 }
struct Table { rows: HeapArray<Entry>, used: usize }
struct Cur { pos: usize }
sum Item { End, Got(Entry), Bad(usize), }
sum Parsed { Good(usize), Syntax(usize), Full(usize), }

fn peek(s: span<read,u8>, c: ref<write,Cur>) -> Option<u8> {
    let i = read(c@pos);
    if (i < len(s)) { Option<u8>::Some(read(element(s, i))) } else { Option<u8>::None }
}

fn eat(s: span<read,u8>, c: ref<write,Cur>, want: u8) -> bool {
    let i = read(c@pos);
    if (i < len(s)) {
        if (read(element(s, i)) == want) {
            store(c@pos, i + usize(1));
            return true;
        } else {
            return false;
        }
    } else {
        return false;
    }
}

fn number(s: span<read,u8>, c: ref<write,Cur>) -> Option<u32> {
    let start = read(c@pos);
    loop (i = start, v = u32(0)) {
        if (i < len(s) && v <= u32(1000)) {
            let d = read(element(s, i));
            if (d >= u8(48) && d <= u8(57)) {
                let ten = v * u32(10);
                continue(i + usize(1), ten + u32(d - u8(48)));
            } else {
                if (i == start) {
                    return Option<u32>::None;
                } else {
                    store(c@pos, i);
                    return Option<u32>::Some(v);
                }
            }
        } else {
            return Option<u32>::None;
        }
    }
}

fn item(s: span<read,u8>, c: ref<write,Cur>) -> Item {
    let name = match peek(s, c) {
        None => { return Item::End; },
        Some(b) => { b },
    };
    if (eat(s, c, name)) {
        if (eat(s, c, u8(61))) {
            match number(s, c) {
                None => { return Item::Bad(read(c@pos)); },
                Some(v) => {
                    if (eat(s, c, u8(59))) {
                        return Item::Got(Entry { name: name, value: v });
                    } else {
                        return Item::Bad(read(c@pos));
                    }
                },
            }
        } else {
            return Item::Bad(read(c@pos));
        }
    } else {
        return Item::Bad(read(c@pos));
    }
}

fn insert(t: ref<write,Table>, e: Entry) -> bool {
    let d = array_span(t@rows);
    let at = read(t@used);
    if (at < len(d)) {
        store(element(d, at), e);
        store(t@used, at + usize(1));
        true
    } else {
        false
    }
}

fn parse(s: span<read,u8>, c: ref<write,Cur>, t: ref<write,Table>) -> Parsed {
    loop (n = usize(0)) {
        match item(s, c) {
            End => { return Parsed::Good(n); },
            Bad(at) => { return Parsed::Syntax(at); },
            Got(e) => {
                if (insert(t, e) && n < len(s)) {
                    continue(n + usize(1));
                } else {
                    return Parsed::Full(n);
                }
            },
        }
    }
}

fn sum_values(s: span<read,Entry>) -> u64 {
    loop (i = usize(0), acc = u64(0)) {
        if (i < len(s)) {
            let e = element(s, i);
            continue(i + usize(1), add(acc, u64(read(e@value))));
        } else {
            return acc;
        }
    }
}

export(c) fn t(k: usize) -> u64 {
    match try_heap_array<Entry>(usize(2)) {
        None => { u64(7777) },
        Some(h) => {
            let tab = Table { rows: h, used: usize(0) };
            let cur = Cur { pos: usize(0) };
            let good = Array<u8,10>{u8(97), u8(61), u8(49), u8(48), u8(48), u8(59), u8(98), u8(61), u8(57), u8(59)};
            let wrong = Array<u8,10>{u8(97), u8(61), u8(49), u8(97), u8(59), u8(59), u8(98), u8(61), u8(57), u8(59)};
            let many = Array<u8,12>{u8(97), u8(61), u8(49), u8(59), u8(98), u8(61), u8(50), u8(59), u8(99), u8(61), u8(51), u8(59)};
            let p = loan_write(tab) { |w|
                loan_write(cur) { |c|
                    if (k == usize(0)) {
                        loan_read(good) { |r| parse(array_span(r), c, w) }
                    } else {
                        if (k == usize(1)) {
                            loan_read(wrong) { |r| parse(array_span(r), c, w) }
                        } else {
                            loan_read(many) { |r| parse(array_span(r), c, w) }
                        }
                    }
                }
            };
            let total = loan_read(tab) { |r| sum_values(array_span(r@rows)) };
            let Table { rows, used } = tab;
            release_heap(rows);
            match p {
                Good(n) => {
                    let high = mul(u64(n), u64(1000));
                    let sum = add(high, total);
                    add(sum, u64(3))
                },
                Syntax(at) => { add(u64(500), u64(at)) },
                Full(n) => { add(u64(600), u64(n)) },
            }
        },
    }
}
''')
prog('d06_run_length','連長圧縮。出力先が足りなければ位置を返し、足りれば使った長さを返す',
 [(0,632,1,1),(4,904,1,1),(6,632,1,1)], [(0,1,7777,0,0)], '''
struct Out { data: HeapArray<u8>, used: usize }

fn emit(o: ref<write,Out>, count: u8, value: u8) -> bool {
    let d = array_span(o@data);
    let at = read(o@used);
    if (at < len(d)) {
        let next = at + usize(1);
        if (next < len(d)) {
            store(element(d, at), count);
            store(element(d, next), value);
            store(o@used, next + usize(1));
            return true;
        } else {
            return false;
        }
    } else {
        return false;
    }
}

fn run_at(s: span<read,u8>, start: usize) -> u8 {
    if (start < len(s)) {
        let first = read(element(s, start));
        loop (i = start, n = u8(0)) {
            if (i < len(s) && n < u8(255)) {
                if (read(element(s, i)) == first) {
                    continue(i + usize(1), n + u8(1));
                } else {
                    return n;
                }
            } else {
                return n;
            }
        }
    } else {
        return u8(0);
    }
}

fn encode(s: span<read,u8>, o: ref<write,Out>) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let n = run_at(s, i);
            if (emit(o, n, read(element(s, i)))) {
                let step = usize(n);
                let room = len(s) - i;
                if (step > usize(0) && step <= room) { continue(i + step); } else { return Option<usize>::Some(i); }
            } else {
                return Option<usize>::Some(i);
            }
        } else {
            return Option<usize>::None;
        }
    }
}

export(c) fn t(k: usize) -> u64 {
    let text = Array<u8,6>{u8(9), u8(9), u8(9), u8(7), u8(8), u8(8)};
    let cap = if (k == usize(4)) { usize(4) } else { usize(6) };
    match try_heap_array<u8>(cap) {
        None => { u64(7777) },
        Some(h) => {
            let o = Out { data: h, used: usize(0) };
            let failed = loan_write(o) { |w| loan_read(text) { |r| encode(array_span(r), w) } };
            let used = o@used;
            let edge = loan_read(o) { |r|
                let s = array_span(r@data);
                if (usize(4) < len(s)) {
                    let a = mul(u64(read(element(s, usize(0)))), u64(10));
                    add(a, u64(read(element(s, usize(4)))))
                } else {
                    u64(0)
                }
            };
            let Out { data, used: spent } = o;
            release_heap(data);
            match failed {
                None => {
                    let high = mul(u64(used), u64(100));
                    add(high, edge)
                },
                Some(at) => { add(u64(900), u64(at)) },
            }
        },
    }
}
''')
prog('d07_priority_list','優先度の順に並ぶ表への挿入と、先頭の取り出し',
 [(0,70,1,1),(1,50,1,1),(2,30,1,1),(3,10,1,1),(4,5,1,1)], [(0,1,7777,0,0)], '''
struct Job { rank: u32, id: u32 }
struct Jobs { rows: HeapArray<Job>, used: usize }

fn insert(q: ref<write,Jobs>, job: Job) -> bool {
    let s = array_span(q@rows);
    let used = read(q@used);
    if (used < len(s)) {
        store(q@used, used + usize(1));
        loop (i = used) {
            if (i == usize(0)) {
                store(element(s, usize(0)), job);
                return true;
            } else {
                let before = i - usize(1);
                if (i < len(s) && before < len(s)) {
                    let prev = read(element(s, before));
                    if (prev@rank > job@rank) {
                        store(element(s, i), prev);
                        continue(before);
                    } else {
                        store(element(s, i), job);
                        return true;
                    }
                } else {
                    return false;
                }
            }
        }
    } else {
        return false;
    }
}

fn take_last(q: ref<write,Jobs>) -> Option<Job> {
    let s = array_span(q@rows);
    let used = read(q@used);
    if (used > usize(0) && used <= len(s)) {
        let at = used - usize(1);
        store(q@used, at);
        return Option<Job>::Some(read(element(s, at)));
    } else {
        return Option<Job>::None;
    }
}

export(c) fn t(k: usize) -> u64 {
    match try_heap_array<Job>(usize(4)) {
        None => { u64(7777) },
        Some(h) => {
            let q = Jobs { rows: h, used: usize(0) };
            let last = loan_write(q) { |w|
                insert(w, Job { rank: u32(5), id: u32(50) });
                insert(w, Job { rank: u32(1), id: u32(10) });
                insert(w, Job { rank: u32(7), id: u32(70) });
                insert(w, Job { rank: u32(3), id: u32(30) });
                insert(w, Job { rank: u32(0), id: u32(99) });
                loop (i = usize(0)) {
                    let got = take_last(w);
                    if (i < k) { continue(i + usize(1)); } else { break got; }
                }
            };
            let Jobs { rows, used } = q;
            release_heap(rows);
            match last {
                None => { u64(5) },
                Some(j) => { u64(j@id) },
            }
        },
    }
}
''')
