# 組3: 悪い例。30本。FIX は1か所だけ直した対照 (GOOD→BAD の置換で悪い例を作る)
C = {}
def bad(name, cat, why, op, src, good, evil, main):
    """srcは対照(正しい版)。good を evil に替えると悪い例。op は悪い操作の行に含まれる綴り(悪い版の中で一意)。"""
    twin = src.strip('\n') + '\n\nfn main() -> unit {\n' + main.strip('\n') + '\n}\n'
    assert twin.count(good) == 1, (name, twin.count(good))
    b = twin.replace(good, evil)
    lines = [i+1 for i, l in enumerate(b.split('\n')) if op in l]
    assert len(lines) == 1, (name, op, lines)
    C[name] = dict(category=cat, why=why, op=op, line=lines[0], src=b, twin=twin)

CALL1 = '''    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(b) => {
            let r = %s;
            unit
        },
    }'''
# ---------- 漏れ 5
bad('c01_leak_on_early_return','leak','stop の時に return する辺で、b が解放されずに残る','return u8(0);','''
fn first_and_free(b: HeapArray<u8>, stop: bool) -> u8 {
    if (stop) {
        release_heap(b);
        return u8(0);
    } else {
    };
    let v = loan_read(b) { |r|
        let s = array_span(r);
        if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(1) }
    };
    release_heap(b);
    v
}''','        release_heap(b);\n        return u8(0);','        return u8(0);', CALL1 % 'first_and_free(b, true)')
bad('c02_leak_on_break_after_write','leak','break で抜けた後の正常な出口で、b が解放されずに残る','n + m32(0)','''
fn write_until(b: HeapArray<u8>, stop: usize) -> m32 {
    let n = loop (i = usize(0), c = m32(0)) {
        let more = loan_write(b) { |w|
            let s = array_span(w);
            if (i < len(s) && i < stop) {
                store(element(s, i), u8(1));
                true
            } else {
                false
            }
        };
        if (more && i < stop) { continue(i + usize(1), c + m32(1)); } else { break c; }
    };
    release_heap(b);
    n + m32(0)
}''','    release_heap(b);\n    n + m32(0)','    n + m32(0)', CALL1 % 'write_until(b, usize(2))')
bad('c03_leak_first_when_second_fails','leak','2本目の確保が None の腕で、1本目の a が残る','None => { usize(0) }','''
fn pair(n: usize) -> usize {
    match try_heap_array<u16>(n) {
        None => { usize(1) },
        Some(a) => {
            match try_heap_array<u16>(n) {
                None => { release_heap(a); usize(0) },
                Some(b) => {
                    release_heap(a);
                    release_heap(b);
                    n
                },
            }
        },
    }
}''','None => { release_heap(a); usize(0) }','None => { usize(0) }', '    let r = pair(usize(8));\n    unit')
bad('c04_leak_payload_wildcard','leak','持ち主の payload を Refused(_) で捨てている','Refused(_)','''
sum Sent { Done, Refused(HeapArray<u8>), }

fn send(b: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) {
        release_heap(b);
        return Sent::Done;
    } else {
        loan_write(b) { |w|
            let s = array_span(w);
            if (usize(0) < len(s)) { store(element(s, usize(0)), u8(9)) } else { unit }
        };
        return Sent::Refused(b);
    }
}

fn try_send(b: HeapArray<u8>) -> bool {
    match send(b, false) {
        Done => { true },
        Refused(back) => { release_heap(back); false },
    }
}''','Refused(back) => { release_heap(back); false }','Refused(_) => { false }', CALL1 % 'try_send(b)')
bad('c05_leak_field_after_destructure','leak','分解で得た data を解放せずに関数を出る','used + usize(0)','''
struct Buf { data: HeapArray<u8>, used: usize }

fn finish(b: Buf) -> usize {
    let Buf { data, used } = b;
    loan_write(data) { |w|
        let s = array_span(w);
        if (used < len(s)) { store(element(s, used), u8(0)) } else { unit }
    };
    release_heap(data);
    used + usize(0)
}''','    release_heap(data);\n    used + usize(0)','    used + usize(0)', CALL1 % 'finish(Buf { data: b, used: usize(1) })')
# ---------- 二重の解放 5
bad('c06_double_after_both_arms','double release','両方の腕で解放済みの b を、合流の後でもう一度解放する','release_heap(b); let done','''
fn drop_it(b: HeapArray<u8>, wipe: bool) -> bool {
    if (wipe) {
        loan_write(b) { |w|
            let s = array_span(w);
            if (usize(0) < len(s)) { store(element(s, usize(0)), u8(0)) } else { unit }
        };
        release_heap(b);
    } else {
        release_heap(b);
    };
    let done = true;
    done
}''','    let done = true;','    release_heap(b); let done = true;', CALL1 % 'drop_it(b, true)')
bad('c07_double_after_move_to_product','double release','積へ移した後の b を解放する','release_heap(b); let Buf','''
struct Buf { data: HeapArray<u8>, used: usize }

fn wrap_and_drop(b: HeapArray<u8>) -> usize {
    let w = Buf { data: b, used: usize(3) };
    let Buf { data, used } = w;
    release_heap(data);
    used
}''','    let Buf { data, used } = w;','    release_heap(b); let Buf { data, used } = w;', CALL1 % 'wrap_and_drop(b)')
bad('c08_double_in_loop','double release','loop の中で解放して continue し、次の周でも同じ b を使って解放する','release_heap(b); continue','''
fn drain(b: HeapArray<u8>, n: usize) -> usize {
    let got = loop (i = usize(0)) {
        if (i < n) {
            loan_write(b) { |w|
                let s = array_span(w);
                if (i < len(s)) { store(element(s, i), u8(1)) } else { unit }
            };
            continue(i + usize(1));
        } else {
            release_heap(b);
            break i;
        }
    };
    got
}''','            continue(i + usize(1));','            release_heap(b); continue(i + usize(1));', CALL1 % 'drain(b, usize(3))')
bad('c09_double_after_done','double release','成功した時は send が消費しているのに、Done の腕で b を解放する','release_heap(b); true','''
sum Sent { Done(usize), Refused(HeapArray<u8>), }

fn send(b: HeapArray<u8>) -> Sent {
    let n = loan_read(b) { |r| len(array_span(r)) };
    if (n > usize(2)) {
        release_heap(b);
        Sent::Done(n)
    } else {
        Sent::Refused(b)
    }
}

fn run(b: HeapArray<u8>) -> bool {
    match send(b) {
        Done(n) => { true },
        Refused(back) => { release_heap(back); false },
    }
}''','Done(n) => { true }','Done(n) => { release_heap(b); true }', CALL1 % 'run(b)')
bad('c10_double_two_names','double release','別名へ移した c と、移転元の b の両方を解放する','release_heap(b); v','''
fn rename_and_drop(b: HeapArray<u8>) -> u8 {
    let c = b;
    let v = loan_read(c) { |r|
        let s = array_span(r);
        if (usize(1) < len(s)) { read(element(s, usize(1))) } else { u8(0) }
    };
    release_heap(c);
    v
}''','    release_heap(c);\n    v','    release_heap(c);\n    release_heap(b); v', CALL1 % 'rename_and_drop(b)')
# ---------- 貸している間に返す 5
bad('c11_release_while_lent','return while lent','loan_write(b) の中で b を解放する','release_heap(b); unit','''
fn wipe(b: HeapArray<u8>) -> unit {
    loan_write(b) { |w|
        let s = array_span(w);
        if (usize(0) < len(s)) { store(element(s, usize(0)), u8(0)) } else { unit };
        unit
    };
    release_heap(b);
}''','''        unit
    };
    release_heap(b);''','''        release_heap(b); unit
    };''', CALL1 % 'wipe(b)')
bad('c12_move_result_while_lent','return while lent','b を貸している body の結果として、b 自身を直和に入れて外へ返す','Out::Kept(b)','''
sum Out { Kept(HeapArray<u8>), Gone, }

fn stamp(b: HeapArray<u8>) -> Out {
    let ok = loan_write(b) { |w|
        let s = array_span(w);
        if (usize(0) < len(s)) { store(element(s, usize(0)), u8(7)) } else { unit };
        true
    };
    Out::Kept(b)
}

fn run(b: HeapArray<u8>) -> bool {
    match stamp(b) {
        Kept(h) => { release_heap(h); true },
        Gone => { false },
    }
}''','''    let ok = loan_write(b) { |w|
        let s = array_span(w);
        if (usize(0) < len(s)) { store(element(s, usize(0)), u8(7)) } else { unit };
        true
    };
    Out::Kept(b)''','''    loan_write(b) { |w|
        let s = array_span(w);
        if (usize(0) < len(s)) { store(element(s, usize(0)), u8(7)) } else { unit };
        Out::Kept(b)
    }''', CALL1 % 'run(b)')
bad('c13_span_escapes_loan','return while lent','貸出の結果として範囲を外へ出し、b を解放した後で読める形にしている','array_span(r) };','''
fn peek(b: HeapArray<u8>) -> usize {
    let n = loan_read(b) { |r| len(array_span(r)) };
    release_heap(b);
    n
}''','''    let n = loan_read(b) { |r| len(array_span(r)) };
    release_heap(b);
    n''','''    let s = loan_read(b) { |r| array_span(r) };
    release_heap(b);
    len(s)''', CALL1 % 'peek(b)')
bad('c14_destructure_while_field_lent','return while lent','field の data を貸している間に、積 b の全体を分解して消費する','let Buf { data, used } = b; release','''
struct Buf { data: HeapArray<u8>, used: usize }

fn close(b: Buf) -> u8 {
    let v = loan_read(b@data) { |r|
        let s = array_span(r);
        if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(0) }
    };
    let Buf { data, used } = b;
    release_heap(data);
    v
}''','''        let s = array_span(r);
        if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(0) }
    };
    let Buf { data, used } = b;
    release_heap(data);
    v''','''        let s = array_span(r);
        let Buf { data, used } = b; release_heap(data);
        if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(0) }
    };
    v''', CALL1 % 'close(Buf { data: b, used: usize(0) })')
bad('c15_pass_owner_while_lent','return while lent','b の要素の ref が生きている間に、b を値で関数へ渡して解放させる','eat(b);','''
fn eat(h: HeapArray<u32>) -> unit {
    release_heap(h)
}

fn last_look(b: HeapArray<u32>) -> u32 {
    let v = loan_write(b) { |w|
        let s = array_span(w);
        if (usize(0) < len(s)) {
            let e = element(s, usize(0));
            store(e, u32(5));
            read(e)
        } else {
            u32(0)
        }
    };
    release_heap(b);
    v
}''','''            read(e)
        } else {
            u32(0)
        }
    };
    release_heap(b);''','''            eat(b);
            read(e)
        } else {
            release_heap(b);
            u32(0)
        }
    };''', '''    match try_heap_array<u32>(usize(4)) {
        None => { unit },
        Some(b) => {
            let r = last_look(b);
            unit
        },
    }''')
# ---------- 書く前の値を信じる 5
bad('c16_stale_divisor_ref','stale after write','0でないと確かめた後に d へ書いたのに、読み直した値で割る','n / read(d)','''
fn share(n: u32, d: ref<write,u32>, next: u32) -> u32 {
    let old = read(d);
    if (old != u32(0)) {
        store(d, next);
        n / old
    } else {
        u32(0)
    }
}''','        n / old','        n / read(d)', '''    let d = u32(5);
    let r = loan_write(d) { |w| share(u32(10), w, u32(0)) };
    unit''')
bad('c17_stale_index_field','stale after write','used を確かめた後に used を進めたのに、進めた後の used を添字に使う','element(d, read(b@used))','''
struct Buf { data: HeapArray<u8>, used: usize }

fn push(b: ref<write,Buf>, x: u8) -> bool {
    let d = array_span(b@data);
    let at = read(b@used);
    if (at < len(d)) {
        store(b@used, at + usize(1));
        store(element(d, at), x);
        true
    } else {
        false
    }
}''','store(element(d, at), x)','store(element(d, read(b@used)), x)', '''    match try_heap_array<u8>(usize(1)) {
        None => { unit },
        Some(h) => {
            let b = Buf { data: h, used: usize(0) };
            let ok = loan_write(b) { |w| push(w, u8(1)) };
            let Buf { data, used } = b;
            release_heap(data)
        },
    }''')
bad('c18_stale_after_call','stale after write','確かめた cap を、書き換える関数の後でも元のままだと信じて引き算する','- u32(1)','''
struct Q { cap: u32, seen: m32 }

fn shrink(q: ref<write,Q>) -> unit {
    store(q@cap, u32(0))
}

fn room(q: ref<write,Q>) -> u32 {
    if (read(q@cap) > u32(0)) {
        shrink(q);
        let left = read(q@cap);
        if (left > u32(0)) { left - u32(1) } else { u32(0) }
    } else {
        u32(0)
    }
}''','if (left > u32(0)) { left - u32(1) } else { u32(0) }','left - u32(1)', '''    let q = Q { cap: u32(3), seen: m32(0) };
    let r = loan_write(q) { |w| room(w) };
    unit''')
bad('c19_stale_payload_after_replace','stale after write','payload の ref v が生きている間に、親の直和 o を置き換えてから、古い payload を v で読む','replace(o, Option<u32>::None)','''
fn run() -> u32 {
    let p = Option<u32>::Some(u32(4));
    loan_write(p) { |o|
        match o {
            None => { u32(0) },
            Some(v) => {
                let gone = replace(v, u32(8));
                read(v)
            },
        }
    }
}''','replace(v, u32(8))','replace(o, Option<u32>::None)', '    let r = run();\n    unit')
bad('c20_stale_loop_carried','stale after write','1周目に確かめた *n > 0 を、loop の中で減らし続けた後も信じて引き算する','store(n, read(n) - u32(1));','''
fn burn(n: ref<write,u32>, times: usize) -> unit {
    if (read(n) > u32(0)) {
        loop (i = usize(0)) {
            if (i < times) {
                let now = read(n);
                if (now > u32(0)) { store(n, now - u32(1)); } else { };
                continue(i + usize(1));
            } else {
                return unit;
            }
        }
    } else {
        return unit;
    }
}''','''                let now = read(n);
                if (now > u32(0)) { store(n, now - u32(1)); } else { };''','''                store(n, read(n) - u32(1));''', '''    let n = u32(2);
    loan_write(n) { |w| burn(w, usize(5)) };
    unit''')
# ---------- 同じかもしれない2つの要素 5
AR = '''    let a = Array<u32,3>{u32(1), u32(2), u32(3)};
'''
bad('c21_alias_index_ij','may-alias element','i と j が同じかもしれないのに、s[j] へ0を書いた後で、s[i] が0でないという古い事実で割る','/ read(element(s, i))','''
fn f(s: span<write,u32>, i: usize, j: usize) -> u32 {
    if (i < len(s) && j < len(s)) {
        let d = read(element(s, i));
        if (d != u32(0)) {
            store(element(s, j), u32(0));
            u32(100) / d
        } else {
            u32(0)
        }
    } else {
        u32(0)
    }
}''','u32(100) / d','u32(100) / read(element(s, i))', AR + '''    let r = loan_write(a) { |w| f(array_span(w), usize(1), usize(1)) };
    unit''')
bad('c22_alias_product_field','may-alias element','a と b が同じ要素かもしれないのに、b の div へ書いた後で、a の div の古い事実で割る','/ read(a@div)','''
struct Rate { num: u32, div: u32 }

fn f(s: span<write,Rate>, i: usize, j: usize, v: u32) -> u32 {
    if (i < len(s) && j < len(s)) {
        let a = element(s, i);
        let b = element(s, j);
        let d = read(a@div);
        if (d != u32(0)) {
            store(b@div, v);
            read(a@num) / d
        } else {
            u32(0)
        }
    } else {
        u32(0)
    }
}''','read(a@num) / d','read(a@num) / read(a@div)', '''    let t = Array<Rate,2>{ Rate { num: u32(8), div: u32(2) }, Rate { num: u32(9), div: u32(3) } };
    let r = loan_write(t) { |w| f(array_span(w), usize(0), usize(0), u32(0)) };
    unit''')
bad('c23_alias_two_spans','may-alias element','二つの範囲の仮引数が重なるかもしれないのに、b へ書いた後で、a の要素を添字として信じる','element(a, read(element(a, usize(0))))','''
fn f(a: span<read,usize>, b: span<write,usize>) -> usize {
    if (usize(0) < len(a) && usize(0) < len(b)) {
        let at = read(element(a, usize(0)));
        if (at < len(a)) {
            store(element(b, usize(0)), usize(1000));
            read(element(a, at))
        } else {
            usize(0)
        }
    } else {
        usize(0)
    }
}''','read(element(a, at))','read(element(a, read(element(a, usize(0)))))', '''    let t = Array<usize,2>{usize(1), usize(0)};
    let r = loan_write(t) { |w|
        let s = array_span(w);
        f(s, s)
    };
    unit''')
bad('c24_alias_heap_const_var','may-alias element','j が0かもしれないのに、heap の要素 j へ書いた後で、要素0の古い上限を信じて足す','read(element(s, usize(0))) + u8(1)','''
fn f(b: HeapArray<u8>, j: usize, v: u8) -> u8 {
    let out = loan_write(b) { |w|
        let s = array_span(w);
        if (usize(0) < len(s) && j < len(s)) {
            let first = read(element(s, usize(0)));
            if (first < u8(255)) {
                store(element(s, j), v);
                first + u8(1)
            } else {
                u8(0)
            }
        } else {
            u8(0)
        }
    };
    release_heap(b);
    out
}''','                first + u8(1)','                read(element(s, usize(0))) + u8(1)', CALL1 % 'f(b, usize(0), u8(255))')
bad('c25_alias_through_helper','may-alias element','x と y が同じ要素かもしれないのに、y を0にする関数の後で、x の古い事実で割る','% read(x)','''
fn zero(y: ref<write,u32>) -> unit {
    store(y, u32(0))
}

fn g(x: ref<read,u32>, y: ref<write,u32>, n: u32) -> u32 {
    let d = read(x);
    if (d != u32(0)) {
        zero(y);
        n % d
    } else {
        n
    }
}

fn f(s: span<write,u32>, i: usize, j: usize) -> u32 {
    if (i < len(s) && j < len(s)) { g(element(s, i), element(s, j), u32(7)) } else { u32(0) }
}''','n % d','n % read(x)', AR + '''    let r = loan_write(a) { |w| f(array_span(w), usize(2), usize(2)) };
    unit''')
# ---------- 範囲の外 5
bad('c26_index_le_len','out of range','i <= len(s) までしか確かめず、i == len(s) の要素を読む','read(element(s, i))','''
fn total(s: span<read,u8>) -> m64 {
    loop (i = usize(0), sum = m64(0)) {
        if (i < len(s)) {
            continue(i + usize(1), sum + m64(read(element(s, i))));
        } else {
            return sum;
        }
    }
}''','if (i < len(s)) {\n            continue(i + usize(1), sum','if (i <= len(s)) {\n            continue(i + usize(1), sum', '''    let a = Array<u8,3>{u8(1), u8(2), u8(3)};
    let r = loan_read(a) { |r| total(array_span(r)) };
    unit''')
bad('c27_const_index_past_array','out of range','長さ4の固定Arrayの要素4へ書く','element(array_span(w), usize(4))','''
struct P { x: u32, y: u32 }

fn f() -> u32 {
    let a = Array<P,4>{ P { x: u32(1), y: u32(1) }, P { x: u32(2), y: u32(1) }, P { x: u32(3), y: u32(1) }, P { x: u32(4), y: u32(1) } };
    loan_write(a) { |w|
        let e = element(array_span(w), usize(3));
        store(e@y, u32(9))
    };
    loan_read(a) { |r|
        let e = element(array_span(r), usize(3));
        read(e@y)
    }
}''','element(array_span(w), usize(3))','element(array_span(w), usize(4))', '    let r = f();\n    unit')
bad('c28_subspan_count','out of range','start だけ確かめ、count が残りの長さに収まるかを確かめずに subspan を作る','subspan(s, start, count)','''
fn window(s: span<read,u8>, start: usize, count: usize) -> usize {
    if (start <= len(s)) {
        let room = len(s) - start;
        if (count <= room) {
            len(subspan(s, start, count))
        } else {
            usize(0)
        }
    } else {
        usize(0)
    }
}''','if (count <= room) {','if (count <= len(s)) {', '''    let a = Array<u8,3>{u8(1), u8(2), u8(3)};
    let r = loan_read(a) { |r| window(array_span(r), usize(2), usize(3)) };
    unit''')
bad('c29_heap_wrong_length','out of range','a の長さで確かめた添字を、別の長さの b に使う','element(array_span(wb), i)','''
fn fill(n: usize, m: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(a) => {
            match try_heap_array<u8>(m) {
                None => { release_heap(a); false },
                Some(b) => {
                    loop (i = usize(0)) {
                        if (i < m) {
                            loan_write(b) { |wb| store(element(array_span(wb), i), u8(1)) };
                            continue(i + usize(1));
                        } else {
                            break unit;
                        }
                    };
                    release_heap(a);
                    release_heap(b);
                    true
                },
            }
        },
    }
}''','if (i < m) {','if (i < n) {', '    let r = fill(usize(4), usize(2));\n    unit')
bad('c30_neighbour_past_end','out of range','i が範囲内であることだけから、隣の要素 i+1 も範囲内だと信じる','element(s, i + usize(1))','''
struct P { key: u32, val: u32 }

fn close_gap(s: span<write,P>, from: usize) -> unit {
    loop (i = from) {
        if (i < len(s)) {
            if (i + usize(1) < len(s)) {
                let next = read(element(s, i + usize(1)));
                store(element(s, i), next);
                continue(i + usize(1));
            } else {
                return unit;
            }
        } else {
            return unit;
        }
    }
}''','if (i + usize(1) < len(s)) {','if (i + usize(1) <= len(s)) {', '''    let t = Array<P,2>{ P { key: u32(1), val: u32(1) }, P { key: u32(2), val: u32(2) } };
    loan_write(t) { |w| close_gap(array_span(w), usize(0)) };
    unit''')
assert len(C)==30
