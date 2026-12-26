# 組2: 範囲の要素。20本
MAIN = '''
fn main() -> unit {
    let seen = t(usize(0));
    unit
}
'''
P = 'struct P { x: i32, y: u32, on: bool }\n'
ARR = '''    let a = Array<P,4>{
        P { x: i32(-1), y: u32(10), on: true },
        P { x: i32(2), y: u32(20), on: false },
        P { x: i32(3), y: u32(30), on: true },
        P { x: i32(4), y: u32(40), on: false }
    };
'''
SEED = '''
fn seed(s: span<write,P>) -> unit {
    loop (i = usize(0), y = u32(10)) {
        if (i < len(s)) {
            store(element(s, i), P { x: i32(7), y: y, on: true });
            continue(i + usize(1), up10(y));
        } else {
            return unit;
        }
    }
}
'''
SUMY = '''
fn sum_y(s: span<read,P>) -> u64 {
    loop (i = usize(0), acc = u64(0)) {
        if (i < len(s)) {
            let e = element(s, i);
            continue(i + usize(1), add(acc, u64(read(e@y))));
        } else {
            return acc;
        }
    }
}
'''
def heap(body, n=4):
    return '''
export(c) fn t(k: usize) -> u64 {
    match try_heap_array<P>(usize(%d)) {
        None => { u64(7777) },
        Some(h) => {
            loan_write(h) { |w| seed(array_span(w)) };
%s
            release_heap(h);
            out
        },
    }
}
''' % (n, body.strip('\n'))
def arr(body): return '\nexport(c) fn t(k: usize) -> u64 {\n' + ARR + body.strip('\n') + '\n}\n'
B = {}
def case(name, container, index, op, src, runs, fails=()):
    B[name] = dict(container=container, index=index, op=op, runs=runs, fails=fails, src=src.strip('\n')+'\n'+MAIN)
H = [(0,1,7777,0,0)]

case('b01_array_const_read', 'local Array', 'const', 'read field', P + arr('''
    loan_read(a) { |r|
        let e = element(array_span(r), usize(2));
        u64(read(e@y))
    }'''), [(0,30,0,0)])
case('b02_array_var_read', 'local Array', 'var', 'read field', P + arr('''
    loan_read(a) { |r|
        let s = array_span(r);
        if (k < len(s)) {
            let e = element(s, k);
            u64(read(e@y))
        } else {
            u64(5)
        }
    }'''), [(0,10,0,0),(3,40,0,0),(4,5,0,0)])
case('b03_array_const_write', 'local Array', 'const', 'write field', P + SUMY + arr('''
    loan_write(a) { |w|
        let e = element(array_span(w), usize(1));
        store(e@y, u32(25))
    };
    loan_read(a) { |r| sum_y(array_span(r)) }'''), [(0,105,0,0)])
case('b04_array_var_write', 'local Array', 'var', 'write field', P + SUMY + arr('''
    loan_write(a) { |w|
        let s = array_span(w);
        if (k < len(s)) {
            let e = element(s, k);
            store(e@y, u32(0));
            store(e@on, true);
        } else {
        }
    };
    loan_read(a) { |r| sum_y(array_span(r)) }'''), [(0,90,0,0),(3,60,0,0),(9,100,0,0)])
case('b05_array_const_pass_element', 'local Array', 'const', 'pass element ref', P + SUMY + '''
fn flip(e: ref<write,P>) -> u32 {
    let old = read(e@y);
    if (read(e@on)) { store(e@y, u32(1)); } else { store(e@y, u32(2)); };
    old
}
''' + arr('''
    let old = loan_write(a) { |w| flip(element(array_span(w), usize(3))) };
    let sum = loan_read(a) { |r| sum_y(array_span(r)) };
    let high = mul(u64(old), u64(1000));
    add(high, sum)'''), [(0,40062,0,0)])
case('b06_array_var_pass_field', 'local Array', 'var', 'pass field ref', P + SUMY + '''
fn halve(y: ref<write,u32>) -> unit {
    store(y, read(y) / u32(2))
}
''' + arr('''
    loan_write(a) { |w|
        let s = array_span(w);
        loop (i = usize(0)) {
            if (i < len(s)) {
                let e = element(s, i);
                halve(e@y);
                continue(i + usize(1));
            } else {
                break unit;
            }
        }
    };
    loan_read(a) { |r| sum_y(array_span(r)) }'''), [(0,50,0,0)])
case('b07_span_const_read', 'span parameter', 'const', 'read field', P + '''
fn third(s: span<read,P>) -> u32 {
    if (usize(2) < len(s)) {
        let e = element(s, usize(2));
        read(e@y)
    } else {
        u32(9)
    }
}
''' + arr('''
    loan_read(a) { |r|
        let s = array_span(r);
        if (k <= len(s)) { u64(third(subspan(s, usize(0), k))) } else { u64(8) }
    }'''), [(0,9,0,0),(2,9,0,0),(3,30,0,0),(5,8,0,0)])
case('b08_span_var_read', 'span parameter', 'var', 'read field', P + '''
fn largest(s: span<read,P>) -> usize {
    loop (i = usize(0), at = usize(0), best = i32(-1000)) {
        if (i < len(s)) {
            let e = element(s, i);
            let x = read(e@x);
            if (x > best) {
                continue(i + usize(1), i, x);
            } else {
                continue(i + usize(1), at, best);
            }
        } else {
            return at;
        }
    }
}
''' + arr('''
    loan_read(a) { |r|
        let s = array_span(r);
        if (k <= len(s)) { u64(largest(subspan(s, usize(0), k))) } else { u64(8) }
    }'''), [(0,0,0,0),(1,0,0,0),(3,2,0,0),(4,3,0,0)])
case('b09_span_const_write', 'span parameter', 'const', 'write field', P + SUMY + '''
fn mark_ends(s: span<write,P>) -> unit {
    let n = len(s);
    if (n > usize(0)) {
        let first = element(s, usize(0));
        store(first@y, u32(1));
        let last = element(s, n - usize(1));
        store(last@y, u32(2));
    } else {
    }
}
''' + arr('''
    loan_write(a) { |w|
        let s = array_span(w);
        if (k <= len(s)) { mark_ends(subspan(s, usize(0), k)) } else { unit }
    };
    loan_read(a) { |r| sum_y(array_span(r)) }'''), [(0,100,0,0),(1,92,0,0),(4,53,0,0)])
case('b10_span_var_write', 'span parameter', 'var', 'write field', P + SUMY + '''
fn turn_off(s: span<write,P>) -> u32 {
    loop (i = usize(0), n = u32(0)) {
        if (i < len(s)) {
            let e = element(s, i);
            if (read(e@on)) {
                store(e@on, false);
                store(e@y, u32(0));
                continue(i + usize(1), inc(n));
            } else {
                continue(i + usize(1), n);
            }
        } else {
            return n;
        }
    }
}
''' + arr('''
    let n = loan_write(a) { |w| turn_off(array_span(w)) };
    let sum = loan_read(a) { |r| sum_y(array_span(r)) };
    let high = mul(u64(n), u64(1000));
    add(high, sum)'''), [(0,2060,0,0)])
case('b11_span_const_pass_element', 'span parameter', 'const', 'pass element ref', P + SUMY + '''
fn bump(e: ref<write,P>, by: u32) -> bool {
    let y = read(e@y);
    if (y <= u32(1000) && by <= u32(1000)) {
        store(e@y, y + by);
        true
    } else {
        false
    }
}

fn bump_first(s: span<write,P>, by: u32) -> bool {
    if (usize(0) < len(s)) { bump(element(s, usize(0)), by) } else { false }
}
''' + arr('''
    let by = if (k == usize(0)) { u32(5) } else { u32(1001) };
    let ok = loan_write(a) { |w| bump_first(array_span(w), by) };
    let sum = loan_read(a) { |r| sum_y(array_span(r)) };
    if (ok) { add(sum, u64(1000)) } else { sum }'''), [(0,1105,0,0),(1,100,0,0)])
case('b12_span_var_pass_field', 'span parameter', 'var', 'pass field ref', P + SUMY + '''
fn set_max(y: ref<write,u32>, floor: u32) -> unit {
    if (read(y) < floor) { store(y, floor) } else { unit }
}

fn raise_all(s: span<write,P>, floor: u32) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let e = element(s, i);
            set_max(e@y, floor);
            continue(i + usize(1));
        } else {
            return unit;
        }
    }
}
''' + arr('''
    loan_write(a) { |w| raise_all(array_span(w), u32(25)) };
    loan_read(a) { |r| sum_y(array_span(r)) }'''), [(0,120,0,0)])
case('b13_heap_const_read', 'HeapArray', 'const', 'read field', P + SEED + heap('''
            let out = loan_read(h) { |r|
                let e = element(array_span(r), usize(3));
                u64(read(e@y))
            };'''), [(0,40,1,1)], H)
case('b14_heap_var_read', 'HeapArray', 'var', 'read field', P + SEED + heap('''
            let out = loan_read(h) { |r|
                let s = array_span(r);
                if (k < len(s)) {
                    let e = element(s, k);
                    if (read(e@on)) { u64(read(e@y)) } else { u64(1) }
                } else {
                    u64(2)
                }
            };'''), [(0,10,1,1),(2,30,1,1),(4,2,1,1)], H)
case('b15_heap_const_write', 'HeapArray', 'const', 'write field', P + SEED + SUMY + heap('''
            loan_write(h) { |w|
                let e = element(array_span(w), usize(0));
                store(e@y, u32(500))
            };
            let out = loan_read(h) { |r| sum_y(array_span(r)) };'''), [(0,590,1,1)], H)
case('b16_heap_var_write', 'HeapArray', 'var', 'write field', P + SEED + SUMY + heap('''
            loan_write(h) { |w|
                let s = array_span(w);
                loop (i = usize(0)) {
                    if (i < len(s)) {
                        let e = element(s, i);
                        if (i < k) { store(e@y, u32(1)); } else { store(e@on, false); };
                        continue(i + usize(1));
                    } else {
                        break unit;
                    }
                }
            };
            let out = loan_read(h) { |r| sum_y(array_span(r)) };'''), [(0,100,1,1),(2,72,1,1),(9,4,1,1)], H)
case('b17_heap_const_pass_element', 'HeapArray', 'const', 'pass element ref', P + SEED + '''
fn weigh(e: ref<read,P>) -> u64 {
    if (read(e@on)) { add(u64(read(e@y)), u64(1000)) } else { u64(read(e@y)) }
}
''' + heap('''
            let out = loan_read(h) { |r| weigh(element(array_span(r), usize(1))) };'''), [(0,1020,1,1)], H)
case('b18_heap_var_pass_field', 'HeapArray', 'var', 'pass field ref', P + SEED + SUMY + '''
fn put(y: ref<write,u32>, v: u32) -> u32 {
    replace(y, v)
}
''' + heap('''
            let old = loan_write(h) { |w|
                let s = array_span(w);
                if (k < len(s)) {
                    let e = element(s, k);
                    put(e@y, u32(3))
                } else {
                    u32(0)
                }
            };
            let sum = loan_read(h) { |r| sum_y(array_span(r)) };
            let high = mul(u64(old), u64(1000));
            let out = add(high, sum);'''), [(0,10093,1,1),(3,40063,1,1),(4,100,1,1)], H)
case('b19_heap_product_field_swap', 'HeapArray', 'var', 'swap two elements field', P + SEED + '''
struct Table { rows: HeapArray<P>, used: usize }

fn swap_y(t: ref<write,Table>, i: usize, j: usize) -> bool {
    let s = array_span(t@rows);
    if (i < len(s) && j < len(s)) {
        let a = element(s, i);
        let b = element(s, j);
        swap(a@y, b@y);
        true
    } else {
        false
    }
}

export(c) fn t(k: usize) -> u64 {
    match try_heap_array<P>(usize(3)) {
        None => { u64(7777) },
        Some(h) => {
            loan_write(h) { |w| seed(array_span(w)) };
            let tab = Table { rows: h, used: usize(3) };
            let ok = loan_write(tab) { |w| swap_y(w, usize(0), k) };
            let first = loan_read(tab) { |r|
                let e = element(array_span(r@rows), usize(0));
                read(e@y)
            };
            let Table { rows, used } = tab;
            release_heap(rows);
            if (ok) { u64(first) } else { add(u64(first), u64(500)) }
        },
    }
}
''', [(0,10,1,1),(2,30,1,1),(3,510,1,1)], H)
case('b20_two_spans_copy_field', 'span parameter', 'var', 'copy one field across spans', P + SUMY + '''
fn copy_y(to: span<write,P>, from: span<read,P>) -> usize {
    loop (i = usize(0)) {
        if (i < len(to) && i < len(from)) {
            let d = element(to, i);
            let s = element(from, i);
            store(d@y, read(s@y));
            continue(i + usize(1));
        } else {
            return i;
        }
    }
}
''' + arr('''
    let b = Array<P,2>{
        P { x: i32(0), y: u32(1), on: true },
        P { x: i32(0), y: u32(2), on: true }
    };
    let n = loan_write(a) { |w|
        loan_read(b) { |r| copy_y(array_span(w), array_span(r)) }
    };
    let sum = loan_read(a) { |r| sum_y(array_span(r)) };
    let high = mul(u64(n), u64(1000));
    add(high, sum)'''), [(0,2073,0,0)])
assert len(B)==20
