# 組1: 書いてから返す。15組 x 4形 (ret, brk, flag, fn)
MAIN = '''
fn main() -> unit {
    let seen = t(usize(0));
    unit
}
'''
A = {}
def group(name, writes, returns, target, head, tail, forms, runs, fails=()):
    A[name] = dict(writes=writes, returns=returns, target=target, runs=runs, fails=fails,
                   files={f: head.strip('\n') + '\n' + forms[f].rstrip() + '\n' + tail.rstrip() + '\n' + MAIN for f in forms})

# ---- 01: refの先 / 整数 / 両方の出口が書く
group('01_find_into_ref', 'both', 'integer', 'ref', '', '''
export(c) fn t(k: usize) -> u64 {
    let data = Array<u8,4>{u8(5), u8(9), u8(12), u8(9)};
    let x = if (k == usize(0)) { u8(9) } else { if (k == usize(1)) { u8(7) } else { u8(5) } };
    let at = usize(77);
    let hit = loan_write(at) { |w|
        loan_read(data) { |r| find(array_span(r), x, w) }
    };
    let high = mul(u64(hit), u64(100));
    add(high, u64(at))
}
''', {
'ret': '''
fn find(s: span<read,u8>, x: u8, out: ref<write,usize>) -> u32 {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) {
                store(out, i);
                return u32(1);
            } else {
                continue(i + usize(1));
            }
        } else {
            store(out, len(s));
            return u32(0);
        }
    }
}''',
'brk': '''
fn find(s: span<read,u8>, x: u8, out: ref<write,usize>) -> u32 {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) {
                store(out, i);
                break u32(1);
            } else {
                continue(i + usize(1));
            }
        } else {
            store(out, len(s));
            break u32(0);
        }
    }
}''',
'flag': '''
fn find(s: span<read,u8>, x: u8, out: ref<write,usize>) -> u32 {
    let found = loop (i = usize(0), hit = false) {
        if (hit) {
            break true;
        } else {
            if (i < len(s)) {
                if (read(element(s, i)) == x) {
                    store(out, i);
                    continue(i, true);
                } else {
                    continue(i + usize(1), false);
                }
            } else {
                store(out, len(s));
                break false;
            }
        }
    };
    if (found) { u32(1) } else { u32(0) }
}''',
'fn': '''
fn hit_at(s: span<read,u8>, i: usize, x: u8, out: ref<write,usize>) -> bool {
    if (i < len(s)) {
        if (read(element(s, i)) == x) {
            store(out, i);
            true
        } else {
            false
        }
    } else {
        false
    }
}

fn find(s: span<read,u8>, x: u8, out: ref<write,usize>) -> u32 {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (hit_at(s, i, x, out)) {
                return u32(1);
            } else {
                continue(i + usize(1));
            }
        } else {
            store(out, len(s));
            return u32(0);
        }
    }
}'''}, [(0,101,0,0),(1,4,0,0),(2,100,0,0)])

# ---- 02: 積の欄 / 直和 / 両方
group('02_next_token_cursor', 'both', 'sum', 'product field', '''
struct Cur { pos: usize, line: u32 }
sum Tok { End, Byte(u8), Newline(u32), }
''', '''
fn code(t: Tok) -> u64 {
    match t {
        End => { u64(1) },
        Byte(b) => { add(u64(100), u64(b)) },
        Newline(n) => { add(u64(1000), u64(n)) },
    }
}

export(c) fn t(k: usize) -> u64 {
    let text = Array<u8,4>{u8(32), u8(65), u8(10), u8(32)};
    let cur = Cur { pos: usize(0), line: u32(0) };
    let a = loan_write(cur) { |w| loan_read(text) { |r| next(array_span(r), w) } };
    let b = loan_write(cur) { |w| loan_read(text) { |r| next(array_span(r), w) } };
    let c = loan_write(cur) { |w| loan_read(text) { |r| next(array_span(r), w) } };
    if (k == usize(0)) {
        code(a)
    } else {
        if (k == usize(1)) {
            code(b)
        } else {
            if (k == usize(2)) {
                code(c)
            } else {
                let high = mul(u64(cur@pos), u64(10));
                add(high, u64(cur@line))
            }
        }
    }
}
''', {
'ret': '''
fn next(s: span<read,u8>, c: ref<write,Cur>) -> Tok {
    let start = read(c@pos);
    loop (i = start) {
        if (i < len(s)) {
            let b = read(element(s, i));
            if (b == u8(32)) {
                continue(i + usize(1));
            } else {
                store(c@pos, i + usize(1));
                if (b == u8(10)) {
                    let line = inc(read(c@line));
                    store(c@line, line);
                    return Tok::Newline(line);
                } else {
                    return Tok::Byte(b);
                }
            }
        } else {
            store(c@pos, i);
            return Tok::End;
        }
    }
}''',
'brk': '''
fn next(s: span<read,u8>, c: ref<write,Cur>) -> Tok {
    let start = read(c@pos);
    loop (i = start) {
        if (i < len(s)) {
            let b = read(element(s, i));
            if (b == u8(32)) {
                continue(i + usize(1));
            } else {
                store(c@pos, i + usize(1));
                if (b == u8(10)) {
                    let line = inc(read(c@line));
                    store(c@line, line);
                    break Tok::Newline(line);
                } else {
                    break Tok::Byte(b);
                }
            }
        } else {
            store(c@pos, i);
            break Tok::End;
        }
    }
}''',
'flag': '''
fn next(s: span<read,u8>, c: ref<write,Cur>) -> Tok {
    let start = read(c@pos);
    loop (i = start, done = false, b = u8(0)) {
        if (done) {
            if (b == u8(10)) {
                let line = inc(read(c@line));
                store(c@line, line);
                break Tok::Newline(line);
            } else {
                break Tok::Byte(b);
            }
        } else {
            if (i < len(s)) {
                let now = read(element(s, i));
                if (now == u8(32)) {
                    continue(i + usize(1), false, now);
                } else {
                    store(c@pos, i + usize(1));
                    continue(i, true, now);
                }
            } else {
                store(c@pos, i);
                break Tok::End;
            }
        }
    }
}''',
'fn': '''
fn accept(c: ref<write,Cur>, b: u8, after: usize) -> Tok {
    store(c@pos, after);
    if (b == u8(10)) {
        let line = inc(read(c@line));
        store(c@line, line);
        Tok::Newline(line)
    } else {
        Tok::Byte(b)
    }
}

fn next(s: span<read,u8>, c: ref<write,Cur>) -> Tok {
    let start = read(c@pos);
    loop (i = start) {
        if (i < len(s)) {
            let b = read(element(s, i));
            if (b == u8(32)) {
                continue(i + usize(1));
            } else {
                return accept(c, b, i + usize(1));
            }
        } else {
            store(c@pos, i);
            return Tok::End;
        }
    }
}'''}, [(0,165,0,0),(1,1001,0,0),(2,1,0,0),(3,41,0,0)])

# ---- 03: 範囲 / Option / 片方だけ
def slot_head(): return 'struct Slot { used: bool, key: u32, val: u32 }'
group('03_put_first_free', 'one', 'Option', 'span', slot_head(), '''
fn code(r: Option<usize>) -> u64 {
    match r {
        None => { u64(99) },
        Some(i) => { u64(i) },
    }
}

export(c) fn t(k: usize) -> u64 {
    let tab = Array<Slot,3>{
        Slot { used: true, key: u32(10), val: u32(0) },
        Slot { used: false, key: u32(0), val: u32(0) },
        Slot { used: false, key: u32(0), val: u32(0) }
    };
    let a = loan_write(tab) { |w| put(array_span(w), u32(20), u32(1)) };
    let b = loan_write(tab) { |w| put(array_span(w), u32(30), u32(2)) };
    let c = loan_write(tab) { |w| put(array_span(w), u32(40), u32(3)) };
    let last = loan_read(tab) { |r|
        let e = element(array_span(r), usize(2));
        read(e@key)
    };
    let which = if (k == usize(0)) { code(a) } else { if (k == usize(1)) { code(b) } else { code(c) } };
    let high = mul(which, u64(1000));
    add(high, u64(last))
}
''', {
'ret': '''
fn put(t: span<write,Slot>, key: u32, val: u32) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < len(t)) {
            let e = element(t, i);
            if (read(e@used)) {
                continue(i + usize(1));
            } else {
                store(e, Slot { used: true, key: key, val: val });
                return Option<usize>::Some(i);
            }
        } else {
            return Option<usize>::None;
        }
    }
}''',
'brk': '''
fn put(t: span<write,Slot>, key: u32, val: u32) -> Option<usize> {
    let where = loop (i = usize(0)) {
        if (i < len(t)) {
            let e = element(t, i);
            if (read(e@used)) {
                continue(i + usize(1));
            } else {
                store(e, Slot { used: true, key: key, val: val });
                break Option<usize>::Some(i);
            }
        } else {
            break Option<usize>::None;
        }
    };
    where
}''',
'flag': '''
fn put(t: span<write,Slot>, key: u32, val: u32) -> Option<usize> {
    loop (i = usize(0), placed = false) {
        if (placed) {
            return Option<usize>::Some(i);
        } else {
            if (i < len(t)) {
                let e = element(t, i);
                if (read(e@used)) {
                    continue(i + usize(1), false);
                } else {
                    store(e, Slot { used: true, key: key, val: val });
                    continue(i, true);
                }
            } else {
                return Option<usize>::None;
            }
        }
    }
}''',
'fn': '''
fn claim(e: ref<write,Slot>, key: u32, val: u32) -> bool {
    if (read(e@used)) {
        false
    } else {
        store(e, Slot { used: true, key: key, val: val });
        true
    }
}

fn put(t: span<write,Slot>, key: u32, val: u32) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < len(t)) {
            if (claim(element(t, i), key, val)) {
                return Option<usize>::Some(i);
            } else {
                continue(i + usize(1));
            }
        } else {
            return Option<usize>::None;
        }
    }
}'''}, [(0,1030,0,0),(1,2030,0,0),(2,99030,0,0)])

# ---- 04: HeapArray(積の中, refの先) / unit / 両方
group('04_stamp_heap_unit', 'both', 'unit', 'HeapArray', 'struct Buf { data: HeapArray<u8>, used: usize }', '''
fn total(s: span<read,u8>) -> u64 {
    loop (i = usize(0), sum = u64(0)) {
        if (i < len(s)) {
            continue(i + usize(1), add(sum, u64(read(element(s, i)))));
        } else {
            return sum;
        }
    }
}

export(c) fn t(k: usize) -> u64 {
    match try_heap_array<u8>(usize(4)) {
        None => { u64(7777) },
        Some(h) => {
            let b = Buf { data: h, used: usize(0) };
            loan_write(b) { |w| stamp(w, k) };
            let used = b@used;
            let sum = loan_read(b) { |r| total(array_span(r@data)) };
            let Buf { data, used: ignored } = b;
            release_heap(data);
            let high = mul(u64(used), u64(10));
            add(high, sum)
        },
    }
}
''', {
'ret': '''
fn stamp(b: ref<write,Buf>, stop: usize) -> unit {
    let d = array_span(b@data);
    loop (i = usize(0)) {
        if (i < len(d)) {
            store(element(d, i), u8(1));
            if (i == stop) {
                store(b@used, i);
                return unit;
            } else {
                continue(i + usize(1));
            }
        } else {
            store(b@used, len(d));
            return unit;
        }
    }
}''',
'brk': '''
fn stamp(b: ref<write,Buf>, stop: usize) -> unit {
    let d = array_span(b@data);
    loop (i = usize(0)) {
        if (i < len(d)) {
            store(element(d, i), u8(1));
            if (i == stop) {
                store(b@used, i);
                break unit;
            } else {
                continue(i + usize(1));
            }
        } else {
            store(b@used, len(d));
            break unit;
        }
    }
}''',
'flag': '''
fn stamp(b: ref<write,Buf>, stop: usize) -> unit {
    let d = array_span(b@data);
    loop (i = usize(0), done = false) {
        if (done) {
            store(b@used, i);
            break unit;
        } else {
            if (i < len(d)) {
                store(element(d, i), u8(1));
                if (i == stop) {
                    continue(i, true);
                } else {
                    continue(i + usize(1), false);
                }
            } else {
                continue(len(d), true);
            }
        }
    }
}''',
'fn': '''
fn finish(b: ref<write,Buf>, n: usize) -> unit {
    store(b@used, n)
}

fn stamp(b: ref<write,Buf>, stop: usize) -> unit {
    let d = array_span(b@data);
    loop (i = usize(0)) {
        if (i < len(d)) {
            store(element(d, i), u8(1));
            if (i == stop) {
                return finish(b, i);
            } else {
                continue(i + usize(1));
            }
        } else {
            return finish(b, len(d));
        }
    }
}'''}, [(0,1,1,1),(1,12,1,1),(9,44,1,1)], [(0,1,7777,0,0)])

# ---- 05: HeapArray / HeapArrayを返す / 片方だけ
group('05_mark_and_hand_back', 'one', 'HeapArray', 'HeapArray', '', '''
export(c) fn t(k: usize) -> u64 {
    match try_heap_array<u32>(usize(3)) {
        None => { u64(7777) },
        Some(b0) => {
            let b1 = mark(b0, u32(5));
            let b2 = mark(b1, u32(6));
            let b3 = mark(b2, u32(7));
            let b4 = mark(b3, u32(8));
            let v = loan_read(b4) { |r|
                let s = array_span(r);
                if (k < len(s)) { read(element(s, k)) } else { u32(1000) }
            };
            release_heap(b4);
            u64(v)
        },
    }
}
''', {
'ret': '''
fn mark(b: HeapArray<u32>, x: u32) -> HeapArray<u32> {
    let n = loan_read(b) { |r| len(array_span(r)) };
    loop (i = usize(0)) {
        if (i < n) {
            let put = loan_write(b) { |w|
                let e = element(array_span(w), i);
                if (read(e) == u32(0)) {
                    store(e, x);
                    true
                } else {
                    false
                }
            };
            if (put) {
                return b;
            } else {
                continue(i + usize(1));
            }
        } else {
            return b;
        }
    }
}''',
'brk': '''
fn mark(b: HeapArray<u32>, x: u32) -> HeapArray<u32> {
    let n = loan_read(b) { |r| len(array_span(r)) };
    loop (i = usize(0)) {
        if (i < n) {
            let put = loan_write(b) { |w|
                let e = element(array_span(w), i);
                if (read(e) == u32(0)) {
                    store(e, x);
                    true
                } else {
                    false
                }
            };
            if (put) {
                break b;
            } else {
                continue(i + usize(1));
            }
        } else {
            break b;
        }
    }
}''',
'flag': '''
fn mark(b: HeapArray<u32>, x: u32) -> HeapArray<u32> {
    let n = loan_read(b) { |r| len(array_span(r)) };
    loop (i = usize(0), done = false) {
        if (done) {
            break unit;
        } else {
            if (i < n) {
                let put = loan_write(b) { |w|
                    let e = element(array_span(w), i);
                    if (read(e) == u32(0)) {
                        store(e, x);
                        true
                    } else {
                        false
                    }
                };
                continue(i + usize(1), put);
            } else {
                break unit;
            }
        }
    };
    b
}''',
'fn': '''
fn mark_in(s: span<write,u32>, x: u32) -> bool {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let e = element(s, i);
            if (read(e) == u32(0)) {
                store(e, x);
                return true;
            } else {
                continue(i + usize(1));
            }
        } else {
            return false;
        }
    }
}

fn mark(b: HeapArray<u32>, x: u32) -> HeapArray<u32> {
    let put = loan_write(b) { |w| mark_in(array_span(w), x) };
    b
}'''}, [(0,5,1,1),(1,6,1,1),(2,7,1,1),(3,1000,1,1)], [(0,1,7777,0,0)])

# ---- 06: HeapArrayを持つ積 / 持ち主を運ぶ直和 / 両方
_push = '''
fn push(w: ref<write,Buf>, x: u8) -> bool {
    let d = array_span(w@data);
    let at = read(w@used);
    if (at < len(d)) {
        store(element(d, at), x);
        store(w@used, at + usize(1));
        true
    } else {
        false
    }
}
'''
_inl = '''loan_write(b) { |w|
                let d = array_span(w@data);
                let at = read(w@used);
                if (at < len(d)) {
                    store(element(d, at), x);
                    store(w@used, at + usize(1));
                    true
                } else {
                    false
                }
            }'''
group('06_put_run_owner_sum', 'both', 'owner sum', 'HeapArray', '''
struct Buf { data: HeapArray<u8>, used: usize }
sum Put { Kept(Buf), Full(Buf), }
''', '''
fn close(base: u64, b: Buf) -> u64 {
    let Buf { data, used } = b;
    let first = loan_read(data) { |r|
        let s = array_span(r);
        if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(200) }
    };
    release_heap(data);
    let mid = mul(u64(used), u64(10));
    let sum = add(base, mid);
    add(sum, u64(first))
}

export(c) fn t(k: usize) -> u64 {
    match try_heap_array<u8>(usize(4)) {
        None => { u64(7777) },
        Some(h) => {
            match put_run(Buf { data: h, used: usize(0) }, u8(3), k) {
                Kept(b) => { close(u64(100), b) },
                Full(b) => { close(u64(200), b) },
            }
        },
    }
}
''', {
'ret': '''
fn put_run(b: Buf, x: u8, count: usize) -> Put {
    loop (i = usize(0)) {
        if (i < count) {
            let ok = %s;
            if (ok) {
                continue(i + usize(1));
            } else {
                return Put::Full(b);
            }
        } else {
            return Put::Kept(b);
        }
    }
}''' % _inl,
'brk': '''
fn put_run(b: Buf, x: u8, count: usize) -> Put {
    loop (i = usize(0)) {
        if (i < count) {
            let ok = %s;
            if (ok) {
                continue(i + usize(1));
            } else {
                break Put::Full(b);
            }
        } else {
            break Put::Kept(b);
        }
    }
}''' % _inl,
'flag': '''
fn put_run(b: Buf, x: u8, count: usize) -> Put {
    let fits = loop (i = usize(0), good = true) {
        if (good && i < count) {
            let ok = %s;
            continue(i + usize(1), ok);
        } else {
            break good;
        }
    };
    if (fits) { Put::Kept(b) } else { Put::Full(b) }
}''' % _inl,
'fn': _push + '''
fn put_all(w: ref<write,Buf>, x: u8, count: usize) -> bool {
    loop (i = usize(0)) {
        if (i < count) {
            if (push(w, x)) { continue(i + usize(1)); } else { return false; }
        } else {
            return true;
        }
    }
}

fn put_run(b: Buf, x: u8, count: usize) -> Put {
    let fits = loan_write(b) { |w| put_all(w, x, count) };
    if (fits) { return Put::Kept(b); } else { return Put::Full(b); }
}'''}, [(0,100,1,1),(2,123,1,1),(4,143,1,1),(6,243,1,1)], [(2,1,7777,0,0)])

# ---- 07: refの先 / Option / 片方だけ
group('07_first_above_into_ref', 'one', 'Option', 'ref', '', '''
export(c) fn t(k: usize) -> u64 {
    let data = Array<u8,3>{u8(3), u8(8), u8(20)};
    let low = if (k == usize(0)) { u8(5) } else { if (k == usize(1)) { u8(50) } else { u8(0) } };
    let note = u32(7);
    let got = loan_read(data) { |r|
        loan_write(note) { |w| first_above(array_span(r), low, w) }
    };
    let v = match got {
        None => { u64(0) },
        Some(x) => { u64(x) },
    };
    let high = mul(v, u64(1000));
    add(high, u64(note))
}
''', {
'ret': '''
fn first_above(s: span<read,u8>, low: u8, out: ref<write,u32>) -> Option<u8> {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let v = read(element(s, i));
            if (v > low) {
                store(out, u32(100));
                return Option<u8>::Some(v);
            } else {
                continue(i + usize(1));
            }
        } else {
            return Option<u8>::None;
        }
    }
}''',
'brk': '''
fn first_above(s: span<read,u8>, low: u8, out: ref<write,u32>) -> Option<u8> {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let v = read(element(s, i));
            if (v > low) {
                store(out, u32(100));
                break Option<u8>::Some(v);
            } else {
                continue(i + usize(1));
            }
        } else {
            break Option<u8>::None;
        }
    }
}''',
'flag': '''
fn first_above(s: span<read,u8>, low: u8, out: ref<write,u32>) -> Option<u8> {
    loop (i = usize(0), hit = false, best = u8(0)) {
        if (hit) {
            store(out, u32(100));
            return Option<u8>::Some(best);
        } else {
            if (i < len(s)) {
                let v = read(element(s, i));
                continue(i + usize(1), v > low, v);
            } else {
                return Option<u8>::None;
            }
        }
    }
}''',
'fn': '''
fn take_above(v: u8, low: u8, out: ref<write,u32>) -> Option<u8> {
    if (v > low) {
        store(out, u32(100));
        Option<u8>::Some(v)
    } else {
        Option<u8>::None
    }
}

fn first_above(s: span<read,u8>, low: u8, out: ref<write,u32>) -> Option<u8> {
    loop (i = usize(0)) {
        if (i < len(s)) {
            match take_above(read(element(s, i)), low, out) {
                None => { continue(i + usize(1)); },
                Some(v) => { return Option<u8>::Some(v); },
            }
        } else {
            return Option<u8>::None;
        }
    }
}'''}, [(0,8100,0,0),(1,7,0,0),(2,3100,0,0)])

# ---- 08: 積の欄 / 整数 / 片方だけ
group('08_draw_until_short', 'one', 'integer', 'product field',
 'struct Acc { balance: u32, fails: u32 }', '''
export(c) fn t(k: usize) -> u64 {
    let acc = Acc { balance: u32(100), fails: u32(0) };
    let third = if (k == usize(0)) { u32(40) } else { u32(20) };
    let reqs = Array<u32,3>{u32(30), u32(50), third};
    let short = loan_write(acc) { |a|
        loan_read(reqs) { |r| draw(a, array_span(r)) }
    };
    let high = mul(u64(short), u64(1000));
    let mid = mul(u64(acc@balance), u64(10));
    let sum = add(high, mid);
    add(sum, u64(acc@fails))
}
''', {
'ret': '''
fn draw(a: ref<write,Acc>, reqs: span<read,u32>) -> u32 {
    loop (i = usize(0)) {
        if (i < len(reqs)) {
            let want = read(element(reqs, i));
            let have = read(a@balance);
            if (want <= have) {
                store(a@balance, have - want);
                continue(i + usize(1));
            } else {
                store(a@fails, inc(read(a@fails)));
                return want;
            }
        } else {
            return u32(0);
        }
    }
}''',
'brk': '''
fn draw(a: ref<write,Acc>, reqs: span<read,u32>) -> u32 {
    let short = loop (i = usize(0)) {
        if (i < len(reqs)) {
            let want = read(element(reqs, i));
            let have = read(a@balance);
            if (want <= have) {
                store(a@balance, have - want);
                continue(i + usize(1));
            } else {
                store(a@fails, inc(read(a@fails)));
                break want;
            }
        } else {
            break u32(0);
        }
    };
    short
}''',
'flag': '''
fn draw(a: ref<write,Acc>, reqs: span<read,u32>) -> u32 {
    loop (i = usize(0), stop = false, short = u32(0)) {
        if (stop) {
            store(a@fails, inc(read(a@fails)));
            break short;
        } else {
            if (i < len(reqs)) {
                let want = read(element(reqs, i));
                let have = read(a@balance);
                if (want <= have) {
                    store(a@balance, have - want);
                    continue(i + usize(1), false, u32(0));
                } else {
                    continue(i, true, want);
                }
            } else {
                break u32(0);
            }
        }
    }
}''',
'fn': '''
fn draw_one(a: ref<write,Acc>, want: u32) -> bool {
    let have = read(a@balance);
    if (want <= have) {
        store(a@balance, have - want);
        true
    } else {
        store(a@fails, inc(read(a@fails)));
        false
    }
}

fn draw(a: ref<write,Acc>, reqs: span<read,u32>) -> u32 {
    loop (i = usize(0)) {
        if (i < len(reqs)) {
            let want = read(element(reqs, i));
            if (draw_one(a, want)) { continue(i + usize(1)); } else { return want; }
        } else {
            return u32(0);
        }
    }
}'''}, [(0,40201,0,0),(1,0,0,0)])

# ---- 09: 範囲 / 直和 / 片方だけ
group('09_edit_first_match', 'one', 'sum', 'span', 'sum Edit { Missing, Same, Changed(usize), }', '''
export(c) fn t(k: usize) -> u64 {
    let data = Array<u8,4>{u8(1), u8(2), u8(3), u8(2)};
    let from = if (k == usize(1)) { u8(7) } else { u8(2) };
    let into = if (k == usize(2)) { u8(2) } else { u8(9) };
    let e = loan_write(data) { |w| edit(array_span(w), from, into) };
    let now = loan_read(data) { |r| read(element(array_span(r), usize(1))) };
    let base = match e {
        Missing => { u64(0) },
        Same => { u64(500) },
        Changed(i) => {
            let step = mul(u64(i), u64(10));
            add(step, u64(1000))
        },
    };
    add(base, u64(now))
}
''', {
'ret': '''
fn edit(s: span<write,u8>, from: u8, into: u8) -> Edit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let e = element(s, i);
            if (read(e) == from) {
                if (from == into) {
                    return Edit::Same;
                } else {
                    store(e, into);
                    return Edit::Changed(i);
                }
            } else {
                continue(i + usize(1));
            }
        } else {
            return Edit::Missing;
        }
    }
}''',
'brk': '''
fn edit(s: span<write,u8>, from: u8, into: u8) -> Edit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let e = element(s, i);
            if (read(e) == from) {
                if (from == into) {
                    break Edit::Same;
                } else {
                    store(e, into);
                    break Edit::Changed(i);
                }
            } else {
                continue(i + usize(1));
            }
        } else {
            break Edit::Missing;
        }
    }
}''',
'flag': '''
fn edit(s: span<write,u8>, from: u8, into: u8) -> Edit {
    loop (i = usize(0), hit = false) {
        if (i < len(s)) {
            let e = element(s, i);
            if (hit) {
                if (from == into) {
                    return Edit::Same;
                } else {
                    store(e, into);
                    return Edit::Changed(i);
                }
            } else {
                if (read(e) == from) {
                    continue(i, true);
                } else {
                    continue(i + usize(1), false);
                }
            }
        } else {
            return Edit::Missing;
        }
    }
}''',
'fn': '''
fn change(e: ref<write,u8>, i: usize, into: u8) -> Edit {
    if (read(e) == into) {
        Edit::Same
    } else {
        store(e, into);
        Edit::Changed(i)
    }
}

fn edit(s: span<write,u8>, from: u8, into: u8) -> Edit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let e = element(s, i);
            if (read(e) == from) {
                return change(e, i, into);
            } else {
                continue(i + usize(1));
            }
        } else {
            return Edit::Missing;
        }
    }
}'''}, [(0,1019,0,0),(1,2,0,0),(2,502,0,0)])

# ---- 10: 範囲 / unit / 片方だけ
group('10_clear_first', 'one', 'unit', 'span', '', '''
export(c) fn t(k: usize) -> u64 {
    let data = Array<u16,3>{u16(4), u16(5), u16(4)};
    let x = if (k == usize(0)) { u16(4) } else { if (k == usize(1)) { u16(5) } else { u16(9) } };
    loan_write(data) { |w| clear_first(array_span(w), x) };
    loan_read(data) { |r|
        let s = array_span(r);
        let a = mul(u64(read(element(s, usize(0)))), u64(100));
        let b = mul(u64(read(element(s, usize(1)))), u64(10));
        let ab = add(a, b);
        add(ab, u64(read(element(s, usize(2)))))
    }
}
''', {
'ret': '''
fn clear_first(s: span<write,u16>, x: u16) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) {
                store(element(s, i), u16(0));
                return unit;
            } else {
                continue(i + usize(1));
            }
        } else {
            return unit;
        }
    }
}''',
'brk': '''
fn clear_first(s: span<write,u16>, x: u16) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) {
                store(element(s, i), u16(0));
                break unit;
            } else {
                continue(i + usize(1));
            }
        } else {
            break unit;
        }
    }
}''',
'flag': '''
fn clear_first(s: span<write,u16>, x: u16) -> unit {
    loop (i = usize(0), more = true) {
        if (more && i < len(s)) {
            if (read(element(s, i)) == x) {
                store(element(s, i), u16(0));
                continue(i, false);
            } else {
                continue(i + usize(1), true);
            }
        } else {
            break unit;
        }
    };
}''',
'fn': '''
fn clear_if(e: ref<write,u16>, x: u16) -> bool {
    if (read(e) == x) {
        store(e, u16(0));
        true
    } else {
        false
    }
}

fn clear_first(s: span<write,u16>, x: u16) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (clear_if(element(s, i), x)) { return unit; } else { continue(i + usize(1)); }
        } else {
            return unit;
        }
    }
}'''}, [(0,54,0,0),(1,404,0,0),(2,454,0,0)])

# ---- 11: HeapArray / Option<HeapArray> / 両方 (失敗では解放する)
group('11_build_or_drop', 'both', 'owner Option', 'HeapArray', '', '''
fn total(s: span<read,u8>) -> u64 {
    loop (i = usize(0), sum = u64(0)) {
        if (i < len(s)) {
            continue(i + usize(1), add(sum, u64(read(element(s, i)))));
        } else {
            return sum;
        }
    }
}

export(c) fn t(k: usize) -> u64 {
    match build(usize(4), k) {
        None => { u64(5) },
        Some(b) => {
            let sum = loan_read(b) { |r| total(array_span(r)) };
            release_heap(b);
            add(sum, u64(100))
        },
    }
}
''', {
'ret': '''
fn build(n: usize, bad: usize) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(n) {
        None => { return Option<HeapArray<u8>>::None; },
        Some(b) => {
            loop (i = usize(0)) {
                if (i < n) {
                    if (i == bad) {
                        loan_write(b) { |w| store(element(array_span(w), i), u8(255)) };
                        release_heap(b);
                        return Option<HeapArray<u8>>::None;
                    } else {
                        loan_write(b) { |w| store(element(array_span(w), i), u8(1)) };
                        continue(i + usize(1));
                    }
                } else {
                    return Option<HeapArray<u8>>::Some(b);
                }
            }
        },
    }
}''',
'brk': '''
fn build(n: usize, bad: usize) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(n) {
        None => { Option<HeapArray<u8>>::None },
        Some(b) => {
            loop (i = usize(0)) {
                if (i < n) {
                    if (i == bad) {
                        loan_write(b) { |w| store(element(array_span(w), i), u8(255)) };
                        release_heap(b);
                        break Option<HeapArray<u8>>::None;
                    } else {
                        loan_write(b) { |w| store(element(array_span(w), i), u8(1)) };
                        continue(i + usize(1));
                    }
                } else {
                    break Option<HeapArray<u8>>::Some(b);
                }
            }
        },
    }
}''',
'flag': '''
fn build(n: usize, bad: usize) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(n) {
        None => { Option<HeapArray<u8>>::None },
        Some(b) => {
            let good = loop (i = usize(0), ok = true) {
                if (ok && i < n) {
                    let fine = i != bad;
                    let v = if (fine) { u8(1) } else { u8(255) };
                    loan_write(b) { |w| store(element(array_span(w), i), v) };
                    continue(i + usize(1), fine);
                } else {
                    break ok;
                }
            };
            if (good) {
                Option<HeapArray<u8>>::Some(b)
            } else {
                release_heap(b);
                Option<HeapArray<u8>>::None
            }
        },
    }
}''',
'fn': '''
fn fill(s: span<write,u8>, bad: usize) -> bool {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (i == bad) {
                store(element(s, i), u8(255));
                return false;
            } else {
                store(element(s, i), u8(1));
                continue(i + usize(1));
            }
        } else {
            return true;
        }
    }
}

fn build(n: usize, bad: usize) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(n) {
        None => { Option<HeapArray<u8>>::None },
        Some(b) => {
            if (loan_write(b) { |w| fill(array_span(w), bad) }) {
                return Option<HeapArray<u8>>::Some(b);
            } else {
                release_heap(b);
                return Option<HeapArray<u8>>::None;
            }
        },
    }
}'''}, [(2,5,1,1),(9,104,1,1)], [(9,1,5,0,0)])

# ---- 12: HeapArrayを持つ積の欄 / 整数 / 片方だけ
group('12_pop_until', 'one', 'integer', 'product field', 'struct Stack { data: HeapArray<u32>, used: usize }', '''
fn push(st: ref<write,Stack>, x: u32) -> bool {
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

export(c) fn t(k: usize) -> u64 {
    match try_heap_array<u32>(usize(4)) {
        None => { u64(7777) },
        Some(h) => {
            let st = Stack { data: h, used: usize(0) };
            let x = if (k == usize(0)) { u32(20) } else { if (k == usize(1)) { u32(77) } else { u32(40) } };
            let n = loan_write(st) { |w|
                push(w, u32(10));
                push(w, u32(20));
                push(w, u32(30));
                push(w, u32(40));
                pop_until(w, x)
            };
            let Stack { data, used } = st;
            release_heap(data);
            let high = mul(u64(n), u64(10));
            add(high, u64(used))
        },
    }
}
''', {
'ret': '''
fn pop_until(st: ref<write,Stack>, x: u32) -> u32 {
    let d = array_span(st@data);
    loop (n = u32(0)) {
        let u = read(st@used);
        if (u == usize(0)) {
            return n;
        } else {
            let top = u - usize(1);
            if (top < len(d)) {
                store(st@used, top);
                if (read(element(d, top)) == x) {
                    return inc(n);
                } else {
                    continue(inc(n));
                }
            } else {
                return u32(99);
            }
        }
    }
}''',
'brk': '''
fn pop_until(st: ref<write,Stack>, x: u32) -> u32 {
    let d = array_span(st@data);
    loop (n = u32(0)) {
        let u = read(st@used);
        if (u == usize(0)) {
            break n;
        } else {
            let top = u - usize(1);
            if (top < len(d)) {
                store(st@used, top);
                if (read(element(d, top)) == x) {
                    break inc(n);
                } else {
                    continue(inc(n));
                }
            } else {
                break u32(99);
            }
        }
    }
}''',
'flag': '''
fn pop_until(st: ref<write,Stack>, x: u32) -> u32 {
    let d = array_span(st@data);
    loop (n = u32(0), hit = false) {
        let u = read(st@used);
        if (hit || u == usize(0)) {
            return n;
        } else {
            let top = u - usize(1);
            if (top < len(d)) {
                store(st@used, top);
                continue(inc(n), read(element(d, top)) == x);
            } else {
                return u32(99);
            }
        }
    }
}''',
'fn': '''
fn pop(st: ref<write,Stack>) -> Option<u32> {
    let d = array_span(st@data);
    let u = read(st@used);
    if (u == usize(0)) {
        Option<u32>::None
    } else {
        let top = u - usize(1);
        if (top < len(d)) {
            store(st@used, top);
            Option<u32>::Some(read(element(d, top)))
        } else {
            Option<u32>::None
        }
    }
}

fn pop_until(st: ref<write,Stack>, x: u32) -> u32 {
    loop (n = u32(0)) {
        match pop(st) {
            None => { return n; },
            Some(v) => {
                if (v == x) { return inc(n); } else { continue(inc(n)); }
            },
        }
    }
}'''}, [(0,31,1,1),(1,40,1,1),(2,13,1,1)], [(0,1,7777,0,0)])

# ---- 13: refの先 / Option / 片方だけ
group('13_parse_number', 'one', 'Option', 'ref', '', '''
export(c) fn t(k: usize) -> u64 {
    let text = Array<u8,5>{u8(49), u8(50), u8(44), u8(55), u8(52)};
    let at = if (k == usize(0)) { usize(0) } else { if (k == usize(1)) { usize(3) } else { usize(2) } };
    let got = loan_read(text) { |r|
        loan_write(at) { |w| number(array_span(r), w) }
    };
    let v = match got {
        None => { u64(999) },
        Some(n) => { u64(n) },
    };
    let high = mul(v, u64(100));
    add(high, u64(at))
}
''', {
'ret': '''
fn number(s: span<read,u8>, at: ref<write,usize>) -> Option<u32> {
    let start = read(at);
    loop (i = start, v = u32(0)) {
        if (i < len(s)) {
            let c = read(element(s, i));
            if (c >= u8(48) && c <= u8(57)) {
                if (v <= u32(1000000)) {
                    let d = u32(c - u8(48));
                    let ten = v * u32(10);
                    continue(i + usize(1), ten + d);
                } else {
                    return Option<u32>::None;
                }
            } else {
                if (i == start) {
                    return Option<u32>::None;
                } else {
                    store(at, i);
                    return Option<u32>::Some(v);
                }
            }
        } else {
            if (i == start) {
                return Option<u32>::None;
            } else {
                store(at, i);
                return Option<u32>::Some(v);
            }
        }
    }
}''',
'brk': '''
fn number(s: span<read,u8>, at: ref<write,usize>) -> Option<u32> {
    let start = read(at);
    loop (i = start, v = u32(0)) {
        if (i < len(s)) {
            let c = read(element(s, i));
            if (c >= u8(48) && c <= u8(57)) {
                if (v <= u32(1000000)) {
                    let d = u32(c - u8(48));
                    let ten = v * u32(10);
                    continue(i + usize(1), ten + d);
                } else {
                    break Option<u32>::None;
                }
            } else {
                if (i == start) {
                    break Option<u32>::None;
                } else {
                    store(at, i);
                    break Option<u32>::Some(v);
                }
            }
        } else {
            if (i == start) {
                break Option<u32>::None;
            } else {
                store(at, i);
                break Option<u32>::Some(v);
            }
        }
    }
}''',
'flag': '''
fn number(s: span<read,u8>, at: ref<write,usize>) -> Option<u32> {
    let start = read(at);
    loop (i = start, v = u32(0), any = false, done = false) {
        if (done) {
            if (any) {
                store(at, i);
                return Option<u32>::Some(v);
            } else {
                return Option<u32>::None;
            }
        } else {
            if (i < len(s)) {
                let c = read(element(s, i));
                if (c >= u8(48) && c <= u8(57)) {
                    if (v <= u32(1000000)) {
                        let d = u32(c - u8(48));
                        let ten = v * u32(10);
                        continue(i + usize(1), ten + d, true, false);
                    } else {
                        return Option<u32>::None;
                    }
                } else {
                    continue(i, v, any, true);
                }
            } else {
                continue(i, v, any, true);
            }
        }
    }
}''',
'fn': '''
fn digit(s: span<read,u8>, i: usize) -> Option<u32> {
    if (i < len(s)) {
        let c = read(element(s, i));
        if (c >= u8(48) && c <= u8(57)) {
            Option<u32>::Some(u32(c - u8(48)))
        } else {
            Option<u32>::None
        }
    } else {
        Option<u32>::None
    }
}

fn finish(at: ref<write,usize>, start: usize, i: usize, v: u32) -> Option<u32> {
    if (i == start) {
        Option<u32>::None
    } else {
        store(at, i);
        Option<u32>::Some(v)
    }
}

fn number(s: span<read,u8>, at: ref<write,usize>) -> Option<u32> {
    let start = read(at);
    loop (i = start, v = u32(0)) {
        match digit(s, i) {
            None => { return finish(at, start, i, v); },
            Some(d) => {
                if (i < len(s) && v <= u32(1000000) && d <= u32(9)) {
                    let ten = v * u32(10);
                    continue(i + usize(1), ten + d);
                } else {
                    return Option<u32>::None;
                }
            },
        }
    }
}'''}, [(0,1202,0,0),(1,7405,0,0),(2,99902,0,0)])

# ---- 14: HeapArray2本 / 持ち主を運ぶ直和 / 片方だけ
_probe = '''loan_write(a) { |wa|
                let ea = element(array_span(wa), i);
                if (read(ea) == x) {
                    store(ea, u32(90));
                    u8(1)
                } else {
                    loan_write(b) { |wb|
                        let eb = element(array_span(wb), i);
                        if (read(eb) == x) {
                            store(eb, u32(90));
                            u8(2)
                        } else {
                            u8(0)
                        }
                    }
                }
            }'''
def _choose(kind):
    t = lambda a, e: ('return %s;' if kind=='ret' else 'break %s;') % e
    return '''
fn choose(a: HeapArray<u32>, b: HeapArray<u32>, x: u32) -> Pick {
    let na = loan_read(a) { |r| len(array_span(r)) };
    let nb = loan_read(b) { |r| len(array_span(r)) };
    loop (i = usize(0)) {
        if (i < na && i < nb) {
            let hit = %s;
            if (hit == u8(1)) {
                release_heap(b);
                %s
            } else {
                if (hit == u8(2)) {
                    release_heap(a);
                    %s
                } else {
                    continue(i + usize(1));
                }
            }
        } else {
            release_heap(a);
            release_heap(b);
            %s
        }
    }
}''' % (_probe, t(0,'Pick::First(a)'), t(0,'Pick::Second(b)'), t(0,'Pick::Neither(u32(4))'))
_finish14 = '''
    if (which == u8(1)) {
        release_heap(b);
        Pick::First(a)
    } else {
        if (which == u8(2)) {
            release_heap(a);
            Pick::Second(b)
        } else {
            release_heap(a);
            release_heap(b);
            Pick::Neither(u32(4))
        }
    }
}'''
group('14_choose_owner', 'one', 'owner sum', 'HeapArray',
 'sum Pick { First(HeapArray<u32>), Second(HeapArray<u32>), Neither(u32), }', '''
fn total(s: span<read,u32>) -> u64 {
    loop (i = usize(0), sum = u64(0)) {
        if (i < len(s)) {
            continue(i + usize(1), add(sum, u64(read(element(s, i)))));
        } else {
            return sum;
        }
    }
}

fn count_up(s: span<write,u32>, from: u32) -> unit {
    loop (i = usize(0), v = from) {
        if (i < len(s)) {
            store(element(s, i), v);
            continue(i + usize(1), inc(v));
        } else {
            return unit;
        }
    }
}

fn close(base: u64, h: HeapArray<u32>) -> u64 {
    let sum = loan_read(h) { |r| total(array_span(r)) };
    release_heap(h);
    add(base, sum)
}

export(c) fn t(k: usize) -> u64 {
    let x = if (k == usize(0)) { u32(2) } else { if (k == usize(1)) { u32(6) } else { u32(9) } };
    match try_heap_array<u32>(usize(3)) {
        None => { u64(7777) },
        Some(a) => {
            match try_heap_array<u32>(usize(3)) {
                None => {
                    release_heap(a);
                    u64(8888)
                },
                Some(b) => {
                    loan_write(a) { |w| count_up(array_span(w), u32(1)) };
                    loan_write(b) { |w| count_up(array_span(w), u32(4)) };
                    match choose(a, b, x) {
                        First(h) => { close(u64(1000), h) },
                        Second(h) => { close(u64(2000), h) },
                        Neither(n) => { u64(n) },
                    }
                },
            }
        },
    }
}
''', {
'ret': _choose('ret'), 'brk': _choose('brk'),
'flag': '''
fn choose(a: HeapArray<u32>, b: HeapArray<u32>, x: u32) -> Pick {
    let na = loan_read(a) { |r| len(array_span(r)) };
    let nb = loan_read(b) { |r| len(array_span(r)) };
    let which = loop (i = usize(0), found = u8(0)) {
        if (found == u8(0) && i < na && i < nb) {
            let hit = %s;
            continue(i + usize(1), hit);
        } else {
            break found;
        }
    };''' % _probe + _finish14,
'fn': '''
fn mark(s: span<write,u32>, x: u32) -> bool {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let e = element(s, i);
            if (read(e) == x) {
                store(e, u32(90));
                return true;
            } else {
                continue(i + usize(1));
            }
        } else {
            return false;
        }
    }
}

fn choose(a: HeapArray<u32>, b: HeapArray<u32>, x: u32) -> Pick {
    if (loan_write(a) { |w| mark(array_span(w), x) }) {
        release_heap(b);
        return Pick::First(a);
    } else {
        release_heap(a);
        if (loan_write(b) { |w| mark(array_span(w), x) }) {
            return Pick::Second(b);
        } else {
            release_heap(b);
            return Pick::Neither(u32(4));
        }
    }
}'''}, [(0,1094,2,2),(1,2099,2,2),(2,4,2,2)], [(0,1,7777,0,0),(0,2,8888,1,1)])

# ---- 15: HeapArrayと別のref / 持ち主を運ぶ直和(失敗に持ち主なし) / 片方だけ
def _load(kind):
    t = lambda e: ('return %s;' if kind=='ret' else 'break %s;') % e
    return '''
fn load(src: span<read,u8>, cap: usize, seen: ref<write,usize>) -> Load {
    match try_heap_array<u8>(cap) {
        None => { Load::NoMemory },
        Some(b) => {
            loop (i = usize(0)) {
                if (i < len(src)) {
                    let c = read(element(src, i));
                    if (c == u8(0)) {
                        store(seen, i);
                        %s
                    } else {
                        if (i < cap) {
                            loan_write(b) { |w| store(element(array_span(w), i), c) };
                            continue(i + usize(1));
                        } else {
                            release_heap(b);
                            store(seen, i);
                            %s
                        }
                    }
                } else {
                    %s
                }
            }
        },
    }
}''' % (t('Load::Loaded(Buf { data: b, used: i })'), t('Load::TooLong(i)'), t('Load::Loaded(Buf { data: b, used: i })'))
group('15_load_line', 'one', 'owner sum', 'HeapArray', '''
struct Buf { data: HeapArray<u8>, used: usize }
sum Load { Loaded(Buf), TooLong(usize), NoMemory, }
''', '''
fn code(l: Load) -> u64 {
    match l {
        NoMemory => { u64(7) },
        TooLong(n) => { add(u64(2000), u64(n)) },
        Loaded(b) => {
            let Buf { data, used } = b;
            let first = loan_read(data) { |r|
                let s = array_span(r);
                if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(0) }
            };
            release_heap(data);
            let mid = mul(u64(used), u64(100));
            let sum = add(mid, u64(1000));
            add(sum, u64(first))
        },
    }
}

export(c) fn t(k: usize) -> u64 {
    let src = Array<u8,4>{u8(65), u8(66), u8(67), u8(0)};
    let seen = usize(9);
    let l = loan_read(src) { |r|
        loan_write(seen) { |w|
            let s = array_span(r);
            if (k == usize(1)) { load(subspan(s, usize(0), usize(2)), usize(5), w) } else { load(s, k, w) }
        }
    };
    let high = mul(code(l), u64(10));
    add(high, u64(seen))
}
''', {
'ret': _load('ret'), 'brk': _load('brk'),
'flag': '''
fn load(src: span<read,u8>, cap: usize, seen: ref<write,usize>) -> Load {
    match try_heap_array<u8>(cap) {
        None => { Load::NoMemory },
        Some(b) => {
            let end = loop (i = usize(0), stop = false) {
                if (stop) {
                    store(seen, i);
                    break i;
                } else {
                    if (i < len(src)) {
                        let c = read(element(src, i));
                        if (c != u8(0) && i < cap) {
                            loan_write(b) { |w| store(element(array_span(w), i), c) };
                            continue(i + usize(1), false);
                        } else {
                            continue(i, true);
                        }
                    } else {
                        break i;
                    }
                }
            };
            let long = if (end < len(src)) { read(element(src, end)) != u8(0) } else { false };
            if (long) {
                release_heap(b);
                Load::TooLong(end)
            } else {
                Load::Loaded(Buf { data: b, used: end })
            }
        },
    }
}''',
'fn': '''
sum Copied { All(usize), Zero(usize), Over(usize), }

fn copy_line(d: span<write,u8>, src: span<read,u8>, seen: ref<write,usize>) -> Copied {
    loop (i = usize(0)) {
        if (i < len(src)) {
            let c = read(element(src, i));
            if (c == u8(0)) {
                store(seen, i);
                return Copied::Zero(i);
            } else {
                if (i < len(d)) {
                    store(element(d, i), c);
                    continue(i + usize(1));
                } else {
                    store(seen, i);
                    return Copied::Over(i);
                }
            }
        } else {
            return Copied::All(i);
        }
    }
}

fn load(src: span<read,u8>, cap: usize, seen: ref<write,usize>) -> Load {
    match try_heap_array<u8>(cap) {
        None => { Load::NoMemory },
        Some(b) => {
            match loan_write(b) { |w| copy_line(array_span(w), src, seen) } {
                All(n) => { return Load::Loaded(Buf { data: b, used: n }); },
                Zero(n) => { return Load::Loaded(Buf { data: b, used: n }); },
                Over(n) => {
                    release_heap(b);
                    return Load::TooLong(n);
                },
            }
        },
    }
}'''}, [(3,13653,1,1),(2,20022,1,1),(0,20000,0,0),(1,12659,1,1)], [(3,1,79,0,0)])
