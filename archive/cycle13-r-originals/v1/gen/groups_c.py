from lib import *
C=[]
def c(id,name,sec,why,good,bad,body,raw=False,mark=None):
    good=d(good); src=good
    for a,x in bad:
        assert src.count(a)==1,(id,a,src.count(a)); src=src.replace(a,x)
    assert src.count("@@")==1,id
    m=body if raw else main(body)
    C.append(dict(id=id,name=name,sec=sec,why=why,good=good+m,bad=src+m,mark=mark))
bs=lambda t:arr('u8',t.encode())

c("C01","last_index","25.6","後ろから探す時に end をそのまま添字に使う。最初の回で len(s) を読む",'''
fn last_index(s: span<read,u8>, x: u8, missing: usize) -> usize {
    loop (end = len(s)) {
        if (end == usize(0)) {
            return missing;
        } else {
        };
        let at = end - usize(1);
        if (at < len(s)) {
            let c = read(element(s, at));
            if (c == x) {
                return at;
            } else {
                continue(at);
            }
        } else {
            return missing;
        }
    }
}
''',[("            let c = read(element(s, at));","            let c = read(element(s, end));@@")],
f"    let a = {bs('a/b/c')};\n    let x = loan_read(a) {{ |r| last_index(array_span(r), u8(47), usize(99)) }};\n    assert(x == usize(3));\n    let y = loan_read(a) {{ |r| last_index(array_span(r), u8(46), usize(99)) }};\n    assert(y == usize(99));\n")

c("C02","make_table","3.2c/4.3","2つ目の確保が失敗した経路で、1つ目の領域を解放せずに戻る",'''
struct Table { keys: HeapArray<u32>, marks: HeapArray<bool> }

fn end_table(t: Table) -> usize {
    let Table { keys, marks } = t;
    let n = loan_read(keys) { |r| len(array_span(r)) };
    release_heap(keys);
    release_heap(marks);
    n
}

fn table_size(n: usize) -> usize {
    match try_heap_array<u32>(n) {
        None => { usize(0) },
        Some(keys) => {
            match try_heap_array<bool>(n) {
                None => {
                    release_heap(keys);
                    return usize(0);
                },
                Some(marks) => {
                    end_table(Table { keys: keys, marks: marks })
                },
            }
        },
    }
}
''',[("                    release_heap(keys);\n                    return usize(0);","                    return usize(0);@@")],
"    let n = table_size(usize(0));\n    assert(n == usize(0));\n    let m = table_size(usize(6));\n    assert(m <= usize(6));\n",mark="診断の行は、責務を残して抜ける return の行を正とした。確保を受けた腕の行を指す診断も考えられる")

c("C03","byte_total","5.6","u16 に入ることを確かめずに変換している",'''
fn byte_total(s: span<read,u8>) -> u16 {
    loop (i = usize(0), sum = u16(0)) {
        if (i < len(s)) {
            let x = read(element(s, i));
            let next = u32(sum) + u32(x);
            if (next <= u32(65535)) {
                continue(i + usize(1), u16(next));
            } else {
                return u16(65535);
            }
        } else {
            break sum;
        }
    }
}
''',[("            if (next <= u32(65535)) {\n                continue(i + usize(1), u16(next));\n            } else {\n                return u16(65535);\n            }\n","            continue(i + usize(1), u16(next));@@\n")],
f"    let a = {arr('u8',[200,100,255])};\n    let x = loan_read(a) {{ |r| byte_total(array_span(r)) }};\n    assert(x == u16(555));\n")

c("C04","refresh","17.4/26.17","payload の ref が生きている間に、親の直和をまるごと置き換えている",'''
sum Slot { Empty, Filled(u32), }

fn refresh(cell: ref<write,Slot>, x: u32) -> u32 {
    let before = match cell {
        Empty => { u32(0) },
        Filled(value) => {
            let seen = read(value);
            seen
        },
    };
    store(cell, Slot::Filled(x));
    before
}
''',[("            let seen = read(value);\n","            store(cell, Slot::Filled(x));@@\n            let seen = read(value);\n")],
"    let cell = Slot::Empty;\n    let a = loan_write(cell) { |w| refresh(w, u32(5)) };\n    assert(a == u32(0));\n    let z = loan_write(cell) { |w| refresh(w, u32(8)) };\n    assert(z == u32(5));\n",mark="直和全体への ref<write,S> の仮引数は、§18.1a と §26.1 から許されると読んだ。行は、置き換えの行を正とした。後の read の行を指す診断も考えられる")

c("C05","find_gap","27.7","くり返しを抜ける2つの break の型が違う",'''
fn find_gap(s: span<read,bool>) -> usize {
    let n = len(s);
    let at = loop (i = usize(0)) {
        if (i < n) {
            if (read(element(s, i))) {
                continue(i + usize(1));
            } else {
                break i;
            }
        } else {
            break n;
        }
    };
    if (at < n) {
        at
    } else {
        usize(99)
    }
}
''',[("            break n;","            break false;@@")],
"    let a = Array<bool,4>{true, true, false, true};\n    let x = loan_read(a) { |r| find_gap(array_span(r)) };\n    assert(x == usize(2));\n    let e = Array<bool,1>{true};\n    let y = loan_read(e) { |r| find_gap(array_span(r)) };\n    assert(y == usize(99));\n")

c("C06","count_lines","27.6","continue の値の個数が、くり返しの引数の個数と違う",'''
fn count_lines(s: span<read,u8>) -> m64 {
    loop (i = usize(0), lines = m64(0), open = false) {
        if (i < len(s)) {
            let c = read(element(s, i));
            if (c == u8(10)) {
                continue(i + usize(1), lines + m64(1), false);
            } else {
                continue(i + usize(1), lines, true);
            }
        } else {
            if (open) {
                break lines + m64(1);
            } else {
                break lines;
            }
        }
    }
}
''',[("                continue(i + usize(1), lines, true);","                continue(i + usize(1), lines);@@")],
f"    let a = {arr('u8',[97,10,10,98])};\n    let x = loan_read(a) {{ |r| count_lines(array_span(r)) }};\n    assert(x == m64(3));\n    let e = {arr('u8',[])};\n    let y = loan_read(e) {{ |r| count_lines(array_span(r)) }};\n    assert(y == m64(0));\n")

c("C07","end_log","3.2c/27.10","積の field だけを消費して解放している",'''
struct Log { data: HeapArray<u8>, used: usize, dropped: u32 }

fn log_byte(g: ref<write,Log>, x: u8) -> unit {
    let data = array_span(g@data);
    let at = read(g@used);
    if (at < len(data)) {
        store(element(data, at), x);
        store(g@used, at + usize(1));
    } else {
        let lost = read(g@dropped);
        if (lost < u32(4294967295)) {
            store(g@dropped, lost + u32(1));
        } else {
        };
    };
    unit
}

fn end_log(g: Log) -> u32 {
    let lost = g@dropped;
    let Log { data, used, dropped } = g;
    release_heap(data);
    lost
}
''',[("    let Log { data, used, dropped } = g;\n    release_heap(data);","    release_heap(g@data);@@")],
'''fn main() -> unit {
    match try_heap_array<u8>(usize(1)) {
        None => { unit },
        Some(b) => {
            let g = Log { data: b, used: usize(0), dropped: u32(0) };
            loan_write(g) { |w| log_byte(w, u8(1)) };
            loan_write(g) { |w| log_byte(w, u8(2)) };
            let lost = end_log(g);
            assert(lost == u32(1));
            unit
        },
    }
}
''',raw=True)

c("C08","middle_sum","13.8/25.11","貸出の範囲を、貸出の外へ持ち出している",'''
fn edge_sum(s: span<read,u16>) -> u32 {
    let n = len(s);
    if (n >= usize(4)) {
        let a = read(element(s, usize(0)));
        let z = read(element(s, usize(3)));
        u32(a) + u32(z)
    } else {
        u32(0)
    }
}

fn measure(v: Array<u16,4>) -> u32 {
    let total = loan_read(v) { |r|
        let s = array_span(r);
        edge_sum(s)
    };
    total
}
''',[("        let s = array_span(r);\n        edge_sum(s)\n    };\n    total","        array_span(r)@@\n    };\n    edge_sum(total)")],
f"    let a = {arr('u16',[65535,1,2,65535])};\n    let x = measure(a);\n    assert(x == u32(131070));\n",mark="行は、範囲を貸出の結果にしている行を正とした。貸出の式の先頭の行を指す診断も考えられる")

c("C09","append_twice","25.6/34.7","1回目の書込みで進めた位置を、確かめ直さずに添字に使う",'''
struct Cursor { at: usize, wrote: usize }

fn append_twice(out: span<write,u8>, cur: ref<write,Cursor>, x: u8) -> bool {
    let first = read(cur@at);
    if (first < len(out)) {
        store(element(out, first), x);
        store(cur@at, first + usize(1));
        let second = read(cur@at);
        if (second < len(out)) {
            store(element(out, second), x);
            store(cur@at, second + usize(1));
            true
        } else {
            false
        }
    } else {
        false
    }
}
''',[("        if (second < len(out)) {\n            store(element(out, second), x);\n            store(cur@at, second + usize(1));\n            true\n        } else {\n            false\n        }\n","        store(element(out, second), x);@@\n        store(cur@at, first);\n        true\n")],
f"    let a = {arr('u8',[0,0,0])};\n    let k = Cursor {{ at: usize(0), wrote: usize(0) }};\n    let p = loan_write(a) {{ |w| loan_write(k) {{ |q| append_twice(array_span(w), q, u8(6)) }} }};\n    assert(p);\n    let t = loan_write(a) {{ |w| loan_write(k) {{ |q| append_twice(array_span(w), q, u8(7)) }} }};\n"+is_false("t")+expect_elems('a','u8',[6,6,7]),mark="Copy 積への ref の仮引数の読みは A06 と同じ")

c("C10","rotate_left","5.5","回数が0の時に、32ビットの値を32回ずらす",'''
fn rotate_left(x: u32, by: usize) -> u32 {
    let k = by % usize(32);
    if (k == usize(0)) {
        x
    } else {
        let back = usize(32) - k;
        let high = x << k;
        let low = x >> back;
        let both = m32(high) + m32(low);
        u32(both)
    }
}
''',[("    if (k == usize(0)) {\n        x\n    } else {\n        let back = usize(32) - k;\n        let high = x << k;\n        let low = x >> back;\n        let both = m32(high) + m32(low);\n        u32(both)\n    }\n","    let back = usize(32) - k;\n    let high = x << k;\n    let low = x >> back;@@\n    let both = m32(high) + m32(low);\n    u32(both)\n")],
"    let a = rotate_left(u32(2147483649), usize(1));\n    assert(a == u32(3));\n    let z = rotate_left(u32(305419896), usize(40));\n    assert(z == u32(878082066));\n    let s = rotate_left(u32(9), usize(64));\n    assert(s == u32(9));\n",mark="u32 と m32 の間の値の変換は、§5.6 の「値を保つ変換」に入ると読んだ")
