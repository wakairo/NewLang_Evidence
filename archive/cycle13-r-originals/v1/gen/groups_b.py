from lib import *
B=[]
def b(id,name,contract,src,body,mark=None,raw=False): B.append(dict(id=id,name=name,contract=contract,src=d(src),main=(body if raw else main(body)),mark=mark))
bs=lambda t:arr('u8',t.encode())
ASSERT="本体の assert は、いつも真の不変条件を §8.4・§34.1 の手段で明示したもの。くり返しの不変条件の推論は §34.9 の下限の外"

# B01
def pu(i,t,ok,v): return f"    let s{i} = {bs(t)};\n    let o{i} = u32(77);\n    let r{i} = loan_read(s{i}) {{ |r| loan_write(o{i}) {{ |w| parse_u32(array_span(r), w) }} }};\n"+(is_true if ok else is_false)(f"r{i}")+f"    let v{i} = loan_read(o{i}) {{ |r| read(r) }};\n    assert(v{i} == u32({v}));\n"
b("B01","parse_u32","bool parse_u32(const char *s, size_t n, uint32_t *out); 空、数字以外、2^32以上は false で *out を変えない",'''
fn parse_u32(s: span<read,u8>, out: ref<write,u32>) -> bool {
    let n = len(s);
    if (n == usize(0)) {
        return false;
    } else {
    };
    loop (i = usize(0), acc = u32(0)) {
        if (i < n) {
            let c = read(element(s, i));
            if (c >= u8(48) && c <= u8(57)) {
                let digit = c - u8(48);
                let wide = u64(acc) * u64(10);
                let next = wide + u64(digit);
                if (next <= u64(4294967295)) {
                    continue(i + usize(1), u32(next));
                } else {
                    return false;
                }
            } else {
                return false;
            }
        } else {
            store(out, acc);
            return true;
        }
    }
}
''',pu(0,"4294967295",True,4294967295)+pu(1,"4294967296",False,77)+pu(2,"",False,77)+pu(3,"12a",False,77)+pu(4,"007",True,7))

# B02
def tr(i,t,v): return f"    let s{i} = {bs(t)};\n    let n{i} = loan_read(s{i}) {{ |r| trimmed_len(array_span(r)) }};\n    assert(n{i} == usize({v}));\n"
b("B02","trimmed_len","size_t trimmed_len(const char *s, size_t n); 後ろの空白・タブ・改行を除いた長さを返す",'''
fn is_blank(c: u8) -> bool {
    c == u8(32) || c == u8(9) || c == u8(10) || c == u8(13)
}

fn trimmed_len(s: span<read,u8>) -> usize {
    let n = len(s);
    loop (end = n) {
        if (end > usize(0)) {
            let last = end - usize(1);
            assert(last < n);
            if (is_blank(read(element(s, last)))) {
                continue(last);
            } else {
                return end;
            }
        } else {
            return usize(0);
        }
    }
}
''',tr(0,"ab c \t\r\n",4)+tr(1,"   ",0)+tr(2,"",0)+tr(3,"x",1),ASSERT)

# B03
def fm(i,v,cap,n,res): return f"    let b{i} = {arr('u8',[35]*cap)};\n    let n{i} = loan_write(b{i}) {{ |w| u32_to_dec(array_span(w), u32({v})) }};\n    assert(n{i} == usize({n}));\n"+expect_elems(f'b{i}','u8',res.encode())
b("B03","u32_to_dec","size_t u32_to_dec(char *buf, size_t cap, uint32_t v); 十進の桁を先頭から書き桁数を返す。入らなければ何も書かず0",'''
fn digit_count(v: u32) -> usize {
    loop (k = usize(1), rest = v) {
        if (rest >= u32(10)) {
            assert(k < usize(10));
            continue(k + usize(1), rest / u32(10));
        } else {
            break k;
        }
    }
}

fn u32_to_dec(buf: span<write,u8>, v: u32) -> usize {
    let cap = len(buf);
    let width = digit_count(v);
    if (width <= cap) {
        loop (pos = width, rest = v) {
            if (pos > usize(0)) {
                let at = pos - usize(1);
                assert(at < cap);
                let digit = u8(rest % u32(10));
                store(element(buf, at), u8(48) + digit);
                continue(at, rest / u32(10));
            } else {
                break width;
            }
        }
    } else {
        usize(0)
    }
}
''',fm(0,0,2,1,"0#")+fm(1,4294967295,10,10,"4294967295")+fm(2,100,2,0,"##")+fm(3,905,4,3,"905#"),ASSERT)

# B04
def lb(x,v): return f"    let p{x} = loan_read(t) {{ |r| lower_bound(array_span(r), u32({x})) }};\n    assert(p{x} == usize({v}));\n"
b("B04","lower_bound","size_t lower_bound(const uint32_t *a, size_t n, uint32_t x); 昇順の a で x 以上の最初の位置。無ければ n",'''
fn lower_bound(a: span<read,u32>, x: u32) -> usize {
    let n = len(a);
    loop (lo = usize(0), hi = n) {
        if (lo < hi) {
            let gap = hi - lo;
            let half = gap / usize(2);
            let mid = lo + half;
            assert(mid < n);
            if (read(element(a, mid)) < x) {
                continue(mid + usize(1), hi);
            } else {
                continue(lo, mid);
            }
        } else {
            break lo;
        }
    }
}
''',f"    let t = {arr('u32',[2,4,4,9,12])};\n"+lb(1,0)+lb(4,1)+lb(5,3)+lb(12,4)+lb(13,5)+f"    let e = {arr('u32',[])};\n    let q = loan_read(e) {{ |r| lower_bound(array_span(r), u32(3)) }};\n    assert(q == usize(0));\n",
 "lo + (hi - lo) / 2 は数学上 hi を超えず、正しい。ただし変数どうしの関係の推論が要り、§34.7 の解析の下限の外と判断されうる")

# B05
def cm(i,x,y,v): return f"    let x{i} = {bs(x)};\n    let y{i} = {bs(y)};\n    let c{i} = loan_read(x{i}) {{ |p| loan_read(y{i}) {{ |q| compare_bytes(array_span(p), array_span(q)) }} }};\n    assert(c{i} == i32({v}));\n"
b("B05","compare_bytes","int compare_bytes(const void *a, size_t na, const void *b, size_t nb); 符号なしの辞書順で -1/0/1。先頭が同じなら短い方が小さい",'''
fn compare_bytes(a: span<read,u8>, b: span<read,u8>) -> i32 {
    let na = len(a);
    let nb = len(b);
    loop (i = usize(0)) {
        if (i < na && i < nb) {
            let x = read(element(a, i));
            let y = read(element(b, i));
            if (x < y) {
                return i32(-1);
            } else {
            };
            if (x > y) {
                return i32(1);
            } else {
            };
            continue(i + usize(1));
        } else {
            break unit;
        }
    };
    if (na < nb) {
        i32(-1)
    } else {
        if (na > nb) { i32(1) } else { i32(0) }
    }
}
''',cm(0,"abc","abd",-1)+cm(1,"abc","ab",1)+cm(2,"","",0)+cm(3,"b","abc",1)+cm(4,"","a",-1))

# B06
def rl(i,src,cap,n,res): return f"    let s{i} = {bs(src)};\n    let d{i} = {arr('u8',[0]*cap)};\n    let e{i} = loan_write(d{i}) {{ |w| loan_read(s{i}) {{ |r| rle_encode(array_span(w), array_span(r)) }} }};\n    let n{i} = match e{i} {{\n        None => {{ usize(99) }},\n        Some(k) => {{ k }},\n    }};\n    assert(n{i} == usize({n}));\n"+expect_elems(f"d{i}",'u8',res)
b("B06","rle_encode","ssize_t rle_encode(uint8_t *dst, size_t cap, const uint8_t *src, size_t n); (回数,値) の組を書き、書いたバイト数を返す。回数は255まで。入らなければ失敗",'''
fn put_pair(dst: span<write,u8>, at: usize, run: u8, v: u8) -> Option<usize> {
    let cap = len(dst);
    if (at < cap) {
        let second = at + usize(1);
        if (second < cap) {
            store(element(dst, at), run);
            store(element(dst, second), v);
            Option<usize>::Some(second + usize(1))
        } else {
            Option<usize>::None
        }
    } else {
        Option<usize>::None
    }
}

fn rle_encode(dst: span<write,u8>, src: span<read,u8>) -> Option<usize> {
    let n = len(src);
    loop (i = usize(0), out = usize(0), run = u8(0), prev = u8(0)) {
        if (i < n) {
            let c = read(element(src, i));
            if (run == u8(0)) {
                continue(i + usize(1), out, u8(1), c);
            } else {
                if (c == prev && run < u8(255)) {
                    continue(i + usize(1), out, run + u8(1), prev);
                } else {
                    match put_pair(dst, out, run, prev) {
                        None => { return Option<usize>::None; },
                        Some(next) => { continue(i + usize(1), next, u8(1), c); },
                    }
                }
            }
        } else {
            if (run == u8(0)) {
                return Option<usize>::Some(out);
            } else {
                return put_pair(dst, out, run, prev);
            }
        }
    }
}
''',rl(0,"aaabcc",6,6,[3,97,1,98,2,99])+rl(1,"",1,0,[0])+rl(2,"ab",3,99,[1,97,0]))

# B07
import zlib
def ad(i,t): return f"    let s{i} = {bs(t)};\n    let h{i} = loan_read(s{i}) {{ |r| adler32(array_span(r)) }};\n    assert(h{i} == u32({zlib.adler32(t.encode())}));\n"
b("B07","adler32","uint32_t adler32(const uint8_t *s, size_t n); RFC 1950 の Adler-32。初期値1",'''
fn adler32(s: span<read,u8>) -> u32 {
    loop (i = usize(0), a = u32(1), b = u32(0)) {
        assert(a < u32(65521) && b < u32(65521));
        if (i < len(s)) {
            let x = read(element(s, i));
            let sum = a + u32(x);
            let a2 = sum % u32(65521);
            let sum2 = b + a2;
            continue(i + usize(1), a2, sum2 % u32(65521));
        } else {
            let high = b * u32(65536);
            break high + a;
        }
    }
}
''',ad(0,"Wikipedia")+ad(1,"")+ad(2,"a"),ASSERT)

# B08
b("B08","insert_sorted","size_t insert_sorted(int32_t *a, size_t used, size_t cap, int32_t x); 昇順の a[0..used) に x を入れ、新しい個数を返す。満杯なら何もせず used",'''
fn insert_sorted(a: span<write,i32>, used: usize, x: i32) -> usize {
    let cap = len(a);
    if (used < cap) {
        let pos = loop (j = used) {
            if (j > usize(0)) {
                let p = j - usize(1);
                assert(p < cap && j < cap);
                let v = read(element(a, p));
                if (v > x) {
                    store(element(a, j), v);
                    continue(p);
                } else {
                    break j;
                }
            } else {
                break j;
            }
        };
        assert(pos < cap);
        store(element(a, pos), x);
        used + usize(1)
    } else {
        used
    }
}
''',f"    let a = {arr('i32',[-3,4,9,0,0])};\n    let n = loan_write(a) {{ |w| insert_sorted(array_span(w), usize(3), i32(5)) }};\n    assert(n == usize(4));\n    let m = loan_write(a) {{ |w| insert_sorted(array_span(w), n, i32(-7)) }};\n    assert(m == usize(5));\n    let k = loan_write(a) {{ |w| insert_sorted(array_span(w), m, i32(1)) }};\n    assert(k == usize(5));\n"+expect_elems('a','i32',[-7,-3,4,5,9]),ASSERT)

# B09
b("B09","ring_put/ring_get","bool ring_put(struct ring *r, uint8_t x); bool ring_get(struct ring *r, uint8_t *out); 満杯の put と空の get は false で状態を変えない",'''
struct Ring { cells: HeapArray<u8>, head: usize, tail: usize, count: usize }

fn step(at: usize, cap: usize) -> usize {
    if (at < cap) {
        let next = at + usize(1);
        if (next == cap) { usize(0) } else { next }
    } else {
        usize(0)
    }
}

fn ring_put(q: ref<write,Ring>, x: u8) -> bool {
    let cells = array_span(q@cells);
    let cap = len(cells);
    let count = read(q@count);
    let tail = read(q@tail);
    if (count < cap && tail < cap) {
        store(element(cells, tail), x);
        store(q@tail, step(tail, cap));
        store(q@count, count + usize(1));
        true
    } else {
        false
    }
}

fn ring_get(q: ref<write,Ring>, out: ref<write,u8>) -> bool {
    let cells = array_span(q@cells);
    let cap = len(cells);
    let count = read(q@count);
    let head = read(q@head);
    if (count > usize(0) && head < cap) {
        store(out, read(element(cells, head)));
        store(q@head, step(head, cap));
        store(q@count, count - usize(1));
        true
    } else {
        false
    }
}

fn ring_end(q: Ring) -> unit {
    let Ring { cells, head, tail, count } = q;
    release_heap(cells)
}
''','''fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => {
            let q = Ring { cells: b, head: usize(0), tail: usize(0), count: usize(0) };
            let out = u8(0);
            let p1 = loan_write(q) { |w| ring_put(w, u8(11)) };
            assert(p1);
            let p2 = loan_write(q) { |w| ring_put(w, u8(22)) };
            assert(p2);
            let p3 = loan_write(q) { |w| ring_put(w, u8(33)) };
            let p3n = if (p3) { u8(1) } else { u8(0) };
            assert(p3n == u8(0));
            let g1 = loan_write(q) { |w| loan_write(out) { |o| ring_get(w, o) } };
            assert(g1);
            let v1 = loan_read(out) { |r| read(r) };
            assert(v1 == u8(11));
            let p4 = loan_write(q) { |w| ring_put(w, u8(44)) };
            assert(p4);
            let g2 = loan_write(q) { |w| loan_write(out) { |o| ring_get(w, o) } };
            assert(g2);
            let v2 = loan_read(out) { |r| read(r) };
            assert(v2 == u8(22));
            let g3 = loan_write(q) { |w| loan_write(out) { |o| ring_get(w, o) } };
            assert(g3);
            let v3 = loan_read(out) { |r| read(r) };
            assert(v3 == u8(44));
            let g4 = loan_write(q) { |w| loan_write(out) { |o| ring_get(w, o) } };
            let g4n = if (g4) { u8(1) } else { u8(0) };
            assert(g4n == u8(0));
            ring_end(q)
        },
    }
}
''',raw=True)

# B10
def fd(i,start,s,c): return f"    let f{i} = loan_read(line) {{ |r| next_field(array_span(r), usize({start}), u8(44)) }};\n    let s{i} = f{i}@start;\n    let c{i} = f{i}@count;\n    assert(s{i} == usize({s}));\n    assert(c{i} == usize({c}));\n"
b("B10","next_field / sum_field","struct field next_field(const char *s, size_t n, size_t start, char sep); start から次の sep か終わりまでの位置と長さ。digit_sum はその範囲の数字の和",'''
struct Field { start: usize, count: usize }

fn next_field(s: span<read,u8>, start: usize, sep: u8) -> Field {
    let n = len(s);
    let count = loop (i = start, k = usize(0)) {
        if (i < n) {
            if (read(element(s, i)) == sep) {
                break k;
            } else {
                assert(k < n);
                continue(i + usize(1), k + usize(1));
            }
        } else {
            break k;
        }
    };
    Field { start: start, count: count }
}

fn digit_sum(s: span<read,u8>, f: Field) -> m32 {
    let Field { start, count } = f;
    let n = len(s);
    if (start <= n) {
        let room = n - start;
        if (count <= room) {
            let part = subspan(s, start, count);
            loop (i = usize(0), acc = m32(0)) {
                if (i < len(part)) {
                    let c = read(element(part, i));
                    if (c >= u8(48) && c <= u8(57)) {
                        continue(i + usize(1), acc + m32(c - u8(48)));
                    } else {
                        continue(i + usize(1), acc);
                    }
                } else {
                    break acc;
                }
            }
        } else {
            m32(0)
        }
    } else {
        m32(0)
    }
}
''',f"    let line = {bs('19,,x7')};\n"+fd(0,0,0,2)+fd(1,3,3,0)+fd(2,4,4,2)+fd(3,6,6,0)+"    let t = loan_read(line) { |r| digit_sum(array_span(r), f0) };\n    assert(t == m32(10));\n    let u = loan_read(line) { |r| digit_sum(array_span(r), f2) };\n    assert(u == m32(7));\n",ASSERT)

# B11
def fr(i,a,c,x,y): return f"    let q{i} = reduce(Frac {{ num: u32({a}), den: u32({c}) }});\n    let n{i} = q{i}@num;\n    let d{i} = q{i}@den;\n    assert(n{i} == u32({x}));\n    assert(d{i} == u32({y}));\n"
b("B11","gcd / reduce","struct frac reduce(struct frac f); 分子と分母を最大公約数で割る。両方0ならそのまま",'''
struct Frac { num: u32, den: u32 }

fn gcd(x: u32, y: u32) -> u32 {
    loop (a = x, b = y) {
        if (b == u32(0)) {
            break a;
        } else {
            continue(b, a % b);
        }
    }
}

fn reduce(f: Frac) -> Frac {
    let Frac { num, den } = f;
    let g = gcd(num, den);
    if (g == u32(0)) {
        f
    } else {
        Frac { num: num / g, den: den / g }
    }
}
''',fr(0,84,36,7,3)+fr(1,0,5,0,1)+fr(2,0,0,0,0)+fr(3,4294967295,65535,65537,1))

# B12
b("B12","mix_clip","size_t mix_clip(int16_t *dst, size_t n, const int16_t *src, size_t m); 短い方の長さだけ飽和加算し、飽和した標本の数を返す",'''
fn mix_clip(dst: span<write,i16>, src: span<read,i16>) -> usize {
    let n = len(dst);
    let m = len(src);
    loop (i = usize(0), clipped = usize(0)) {
        if (i < n && i < m) {
            let sum = i32(read(element(dst, i))) + i32(read(element(src, i)));
            if (sum > i32(32767)) {
                store(element(dst, i), i16(32767));
                assert(clipped < n);
                continue(i + usize(1), clipped + usize(1));
            } else {
                if (sum < i32(-32768)) {
                    store(element(dst, i), i16(-32768));
                    assert(clipped < n);
                    continue(i + usize(1), clipped + usize(1));
                } else {
                    store(element(dst, i), i16(sum));
                    continue(i + usize(1), clipped);
                }
            }
        } else {
            break clipped;
        }
    }
}
''',f"    let a = {arr('i16',[30000,-30000,5,32767,1])};\n    let z = {arr('i16',[10000,-2769,-9,0])};\n    let c = loan_write(a) {{ |w| loan_read(z) {{ |r| mix_clip(array_span(w), array_span(r)) }} }};\n    assert(c == usize(2));\n"+expect_elems('a','i16',[32767,-32768,-4,32767,1]),ASSERT)
