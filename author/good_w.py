# 普通のプログラム：実際にありそうな物。
from lib import G
INC='#include <stdbool.h>\n#include <stddef.h>\n#include <stdint.h>\n'
# W01 設定の1行 "key=value" から値を取り出し、確保した写しにして、Cの登録表に入れる
G('W01','設定の1行を分け、値の写しを確保してCの登録表へ入れる（見つからない時を、長さの値／直和で表す）',(lambda T: {'a':T.replace('#PLACE#','').replace('#FIND#','''fn find(s: span<read,u8>, x: u8) -> usize {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) { return i; } else { continue(i + usize(1)); }
        } else { return len(s); }
    }
}
''').replace('#AT#','''    let at = find(line, u8(61));
'''),
'b':T.replace('#PLACE#','sum Place { At(usize), Missing, }\n').replace('#FIND#','''fn find(s: span<read,u8>, x: u8) -> Place {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) { return Place::At(i); } else { continue(i + usize(1)); }
        } else { return Place::Missing; }
    }
}
''').replace('#AT#','''    let at = match find(line, u8(61)) {
        Missing => { return i32(-1); },
        At(i) => { i },
    };
''')})('''extern(c, struct cfg_table) type Table;
unchecked extern(c) fn cfg_put(t: ref<write,Table>, key: span<read,u8>, value: span<read,u8>) -> i32;

struct Copy { data: HeapArray<u8>, used: usize }
sum Copied { Ready(Copy), NoMemory, }
#PLACE#
#FIND#
fn upper(c: u8) -> u8 {
    if (c >= u8(97)) {
        if (c <= u8(122)) { c - u8(32) } else { c }
    } else { c }
}

fn copy_upper(from: span<read,u8>) -> Copied {
    let d = match try_heap_array<u8>(len(from)) {
        None => { return Copied::NoMemory; },
        Some(x) => { x },
    };
    let used = loan_write(d) { |w|
        let to = array_span(w);
        loop (i = usize(0)) {
            if (i < len(from) && i < len(to)) {
                let c = read(element(from, i));
                if (c == u8(32)) { break i; } else { };
                store(element(to, i), upper(c));
                continue(i + usize(1));
            } else { break i; }
        }
    };
    Copied::Ready(Copy { data: d, used: used })
}

fn put_copy(t: ref<write,Table>, key: span<read,u8>, c: Copy) -> i32 {
    let used = c@used;
    let code = loan_read(c) { |r|
        let s = array_span(r@data);
        if (used <= len(s)) { cfg_put(t, key, subspan(s, usize(0), used)) } else { i32(-9) }
    };
    let Copy { data, used: gone } = c;
    release_heap(data);
    code
}

export(c) fn cfg_line(nonnull t: ref<write,Table>, nonnull cstr line: span<read,u8>) -> i32 {
#AT#    if (at < len(line)) { } else { return i32(-1); };
    if (at == usize(0)) { return i32(-2); } else { };
    let rest = len(line) - at;
    let key = subspan(line, usize(0), at);
    let tail = subspan(line, at, rest);
    if (usize(0) < len(tail)) {
        let m = len(tail) - usize(1);
        match copy_upper(subspan(tail, usize(1), m)) {
            NoMemory => { i32(-3) },
            Ready(c) => { put_copy(t, key, c) },
        }
    } else { i32(-4) }
}
'''),'''
struct cfg_table t = {0};
T(cfg_line(&t,"mode=fast car"),1); C(1,1); S(t.key,"mode"); S(t.val,"FAST");
T(cfg_line(&t,"x="),2); C(0,0); S(t.key,"x"); S(t.val,"");
T(cfg_line(&t,"nothing"),-1); C(0,0); T(cfg_line(&t,"=v"),-2); C(0,0);
F(1); T(cfg_line(&t,"a=b"),-3); C(0,0); T(t.n,2);
T(cfg_line(&t,"k=toolongvalue"),-7); C(1,1);
''',INC+'struct cfg_table { char key[8]; char val[8]; int32_t n; };\nint32_t cfg_put(struct cfg_table *t, const uint8_t *key, size_t kn, const uint8_t *val, size_t vn);\n',
'''int32_t cfg_put(struct cfg_table *t, const uint8_t *key, size_t kn, const uint8_t *val, size_t vn) {
  if (kn > 7 || vn > 7) return -7;
  for (size_t i = 0; i < kn; i++) t->key[i] = (char)key[i];
  t->key[kn] = 0;
  for (size_t i = 0; i < vn; i++) t->val[i] = (char)val[i];
  t->val[vn] = 0;
  return ++t->n;
}
''')
# W02 フレームを組み立て、Cの送信口へ。混んでいれば持ち主を戻してやり直す
G('W02','フレームを作って送る。混んでいたら同じ物を2回までやり直す',{'a':'''extern(c) type port_t;
unchecked extern(c) fn port_write(p: ref<write,port_t>, bytes: span<read,u8>) -> i32;

struct Frame { bytes: HeapArray<u8>, tries: u8 }
sum Built { Frame_ok(Frame), Too_long, No_memory, }
sum Sent { Done, Busy(Frame), Broken(i32), }

fn checksum(s: span<read,u8>) -> u8 {
    loop (i = usize(0), acc = u16(0)) {
        if (acc >= u16(256)) { return u8(0); } else { };
        if (i < len(s)) {
            let t = acc + u16(read(element(s, i)));
            continue(i + usize(1), t % u16(256));
        } else { return u8(acc); }
    }
}

fn build(body: span<read,u8>) -> Built {
    let n = len(body);
    if (n > usize(200)) { return Built::Too_long; } else { };
    let total = n + usize(2);
    match try_heap_array<u8>(total) {
        None => { Built::No_memory },
        Some(d) => {
            let ok = loan_write(d) { |w|
                let s = array_span(w);
                let last = n + usize(1);
                if (last < len(s)) {
                    store(element(s, usize(0)), u8(n));
                    let room = len(s) - usize(1);
                    if (n <= room) { copy_elements(subspan(s, usize(1), n), body); } else { };
                    store(element(s, last), checksum(body));
                    true
                } else { false }
            };
            Built::Frame_ok(Frame { bytes: d, tries: u8(0) })
        },
    }
}

fn send(p: ref<write,port_t>, f: Frame) -> Sent {
    let code = loan_read(f@bytes) { |r| port_write(p, array_span(r)) };
    let Frame { bytes, tries } = f;
    if (code == i32(1)) {
        if (tries < u8(2)) { return Sent::Busy(Frame { bytes: bytes, tries: tries + u8(1) }); } else { };
    } else { };
    release_heap(bytes);
    if (code == i32(0)) { Sent::Done } else { Sent::Broken(code) }
}

fn drop_frame(f: Frame) -> unit {
    let Frame { bytes, tries } = f;
    release_heap(bytes);
}

export(c) fn port_send(nonnull p: ref<write,port_t>, nonnull body: span<read,u8>) -> i32 {
    let f0 = match build(body) {
        Too_long => { return i32(-1); },
        No_memory => { return i32(-2); },
        Frame_ok(f) => { f },
    };
    let f1 = match send(p, f0) {
        Done => { return i32(10); },
        Broken(e) => { return e; },
        Busy(f) => { f },
    };
    match send(p, f1) {
        Done => { i32(11) },
        Broken(e) => { e },
        Busy(f) => {
            drop_frame(f);
            i32(-3)
        },
    }
}
'''},'''
uint8_t b[201] = {1,2,3};
port_t p = {0};
T(port_send(&p,b,3),10); C(1,1); T(p.n,5); T(p.last[0],3); T(p.last[1],1); T(p.last[3],3); T(p.last[4],6);
p.busy = 1; T(port_send(&p,b,3),11); C(1,1);
p.busy = 2; T(port_send(&p,b,3),-3); C(1,1);
p.dead = 1; T(port_send(&p,b,3),42); C(1,1); p.dead = 0;
T(port_send(&p,b,0),10); C(1,1); T(p.n,2); T(p.last[0],0); T(p.last[1],0);
T(port_send(&p,b,201),-1); C(0,0);
F(1); T(port_send(&p,b,3),-2); C(0,0);
''',INC+'typedef struct { int busy; int dead; size_t n; uint8_t last[8]; } port_t;\nint32_t port_write(port_t *p, const uint8_t *s, size_t n);\n',
'''int32_t port_write(port_t *p, const uint8_t *s, size_t n) {
  if (p->dead) return 42;
  if (p->busy > 0) { p->busy--; return 1; }
  p->n = n;
  for (size_t i = 0; i < n && i < 8; i++) p->last[i] = s[i];
  return 0;
}
''')
# W03 伸びるバッファ
G('W03','伸びるバッファ：伸ばせなければ元のバッファをそのまま返す',{'a':'''struct Buf { data: HeapArray<u32>, used: usize }
sum Pushed { Stored(Buf), Full(Buf), }

fn capacity(b: ref<read,Buf>) -> usize { len(array_span(b@data)) }

fn put(b: ref<write,Buf>, x: u32) -> bool {
    let s = array_span(b@data);
    let at = read(b@used);
    if (at < len(s)) {
        store(element(s, at), x);
        store(b@used, at + usize(1));
        true
    } else { false }
}

fn grow(b: Buf) -> Pushed {
    let cap = loan_read(b) { |r| capacity(r) };
    if (cap > usize(1000)) { return Pushed::Full(b); } else { };
    let double = cap * usize(2);
    let bigger = double + usize(1);
    match try_heap_array<u32>(bigger) {
        None => { Pushed::Full(b) },
        Some(fresh) => {
            let Buf { data, used } = b;
            loan_write(fresh) { |w|
                let to = array_span(w);
                loan_read(data) { |r|
                    let from = array_span(r);
                    if (len(from) <= len(to)) { copy_elements(subspan(to, usize(0), len(from)), from); } else { };
                };
            };
            release_heap(data);
            Pushed::Stored(Buf { data: fresh, used: used })
        },
    }
}

fn push(b: Buf, x: u32) -> Pushed {
    let room = loan_write(b) { |w| put(w, x) };
    if (room) { return Pushed::Stored(b); } else { };
    match grow(b) {
        Full(old) => { Pushed::Full(old) },
        Stored(g) => {
            let ok = loan_write(g) { |w| put(w, x) };
            if (ok) { Pushed::Stored(g) } else { Pushed::Full(g) }
        },
    }
}

fn total(b: Buf) -> u32 {
    let used = b@used;
    let t = loan_read(b) { |r|
        let s = array_span(r@data);
        loop (i = usize(0), acc = u32(0)) {
            if (i < used && i < len(s)) {
                let x = read(element(s, i));
                if (acc < u32(1000000000) && x < u32(1000000000)) { continue(i + usize(1), acc + x); } else { break acc; }
            } else { break acc; }
        }
    };
    let Buf { data, used: n } = b;
    release_heap(data);
    t
}

export(c) fn push_three(a: u32, b: u32, c: u32) -> u64 {
    let start = match try_heap_array<u32>(usize(1)) {
        None => { return u64(0); },
        Some(d) => { Buf { data: d, used: usize(0) } },
    };
    let one = match push(start, a) {
        Stored(x) => { x },
        Full(x) => { return u64(total(x)) + u64(1000000); },
    };
    let two = match push(one, b) {
        Stored(x) => { x },
        Full(x) => { return u64(total(x)) + u64(2000000); },
    };
    match push(two, c) {
        Stored(x) => { u64(total(x)) },
        Full(x) => { u64(total(x)) + u64(3000000) },
    }
}
'''},'''
T(push_three(5,60,700),765); C(2,2);
F(1); T(push_three(5,60,700),0); C(0,0);
F(2); T(push_three(5,60,700),2000005); C(1,1);
''')
# W04 並べ替えて中央値
G('W04','標本を写して並べ替え、中央値と範囲をCの記録口へ渡す',{'a':'''unchecked extern(c, log_stats) fn report(median: i32, low: i32, high: i32) -> bool;

sum Work { Ready(HeapArray<i32>), Nothing, }

fn copy_in(from: span<read,i32>) -> Work {
    match try_heap_array<i32>(len(from)) {
        None => { Work::Nothing },
        Some(d) => {
            let same = loan_write(d) { |w|
                let to = array_span(w);
                if (len(to) == len(from)) {
                    copy_elements(to, from);
                    true
                } else { false }
            };
            if (same) { Work::Ready(d) } else {
                release_heap(d);
                Work::Nothing
            }
        },
    }
}

fn sink_down(s: span<write,i32>, start: usize) -> unit {
    loop (i = start) {
        if (i > usize(0) && i < len(s)) {
            let j = i - usize(1);
            let a = read(element(s, j));
            let b = read(element(s, i));
            if (b < a) {
                store(element(s, j), b);
                store(element(s, i), a);
                continue(j);
            } else { return unit; }
        } else { return unit; }
    }
}

fn sort(s: span<write,i32>) -> unit {
    loop (i = usize(1)) {
        if (i < len(s)) {
            sink_down(s, i);
            continue(i + usize(1));
        } else { return unit; }
    }
}

export(c) fn sample_stats(nonnull v: span<read,i32>) -> i32 {
    if (len(v) == usize(0)) { return i32(-1); } else { };
    let d = match copy_in(v) {
        Nothing => { return i32(-2); },
        Ready(x) => { x },
    };
    loan_write(d) { |w| sort(array_span(w)) };
    let ok = loan_read(d) { |r|
        let s = array_span(r);
        let n = len(s);
        if (n > usize(0)) {
            let mid = n / usize(2);
            let last = n - usize(1);
            if (mid < n) { report(read(element(s, mid)), read(element(s, usize(0))), read(element(s, last))) } else { false }
        } else { false }
    };
    release_heap(d);
    if (ok) { i32(0) } else { i32(-3) }
}
'''},'''
int32_t v[5] = {9,-4,7,0,3};
T(sample_stats(v,5),0); C(1,1); T(st[0],3); T(st[1],-4); T(st[2],9); T(v[0],9);
T(sample_stats(v,1),0); C(1,1); T(st[0],9);
T(sample_stats(v,0),-1); C(0,0);
F(1); T(sample_stats(v,5),-2); C(0,0);
''',INC+'extern int32_t st[3];\nbool log_stats(int32_t m, int32_t lo, int32_t hi);\n','int32_t st[3];\nbool log_stats(int32_t m, int32_t lo, int32_t hi) { st[0] = m; st[1] = lo; st[2] = hi; return true; }\n')
# W05 ランレングス圧縮
G('W05','ランレングス圧縮：長さを数え、ちょうどの大きさを確保し、書いて、Cの出力口へ',{'a':'''extern(c, struct sink) type Sink;
unchecked extern(c) fn sink_write(s: ref<write,Sink>, bytes: span<read,u8>) -> usize;

fn run_at(s: span<read,u8>, at: usize) -> u8 {
    if (at < len(s)) {
        let c = read(element(s, at));
        loop (i = at, n = u8(0)) {
            if (i < len(s) && n < u8(255)) {
                if (read(element(s, i)) == c) { continue(i + usize(1), n + u8(1)); } else { return n; }
            } else { return n; }
        }
    } else { u8(0) }
}

fn runs(s: span<read,u8>) -> usize {
    loop (i = usize(0), k = usize(0)) {
        if (i < len(s) && k < len(s)) {
            let n = usize(run_at(s, i));
            let room = len(s) - i;
            if (n > room) { return usize(0); } else { };
            if (n == usize(0)) { return usize(0); } else { };
            continue(i + n, k + usize(1));
        } else { return k; }
    }
}

fn encode(s: span<read,u8>, out: span<write,u8>) -> bool {
    loop (i = usize(0), k = usize(0)) {
        if (i < len(s)) {
            let c = read(element(s, i));
            let n = run_at(s, i);
            let step = usize(n);
            if (k > len(out)) { return false; } else { };
            let left = len(out) - k;
            if (left < usize(2)) { return false; } else { };
            store(element(out, k), n);
            store(element(out, k + usize(1)), c);
            let room = len(s) - i;
            if (step > room) { return false; } else { };
            if (step == usize(0)) { return false; } else { };
            continue(i + step, k + usize(2));
        } else { return true; }
    }
}

fn pack(s: span<read,u8>) -> Option<HeapArray<u8>> {
    let k = runs(s);
    if (k > usize(1000)) { return Option<HeapArray<u8>>::None; } else { };
    match try_heap_array<u8>(k * usize(2)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            let ok = loan_write(d) { |w| encode(s, array_span(w)) };
            if (ok) { return Option<HeapArray<u8>>::Some(d); } else { };
            release_heap(d);
            Option<HeapArray<u8>>::None
        },
    }
}

export(c) fn rle_write(nonnull to: ref<write,Sink>, nonnull s: span<read,u8>) -> i32 {
    match pack(s) {
        None => { i32(-1) },
        Some(d) => {
            let sent = loan_read(d) { |r|
                let b = array_span(r);
                sink_write(to, b) == len(b)
            };
            release_heap(d);
            if (sent) { i32(0) } else { i32(-2) }
        },
    }
}
'''},'''
struct sink k = {.cap = 8};
uint8_t v[7] = {5,5,5,9,7,7,7};
T(rle_write(&k,v,7),0); C(1,1); T(k.n,6); T(k.b[0],3); T(k.b[1],5); T(k.b[2],1); T(k.b[3],9); T(k.b[4],3); T(k.b[5],7);
k.cap = 3; T(rle_write(&k,v,7),-2); C(1,1); k.cap = 8;
T(rle_write(&k,v,0),0); C(0,0); T(k.n,0);
F(1); T(rle_write(&k,v,7),-1); C(0,0);
''',INC+'struct sink { size_t cap; size_t n; uint8_t b[8]; };\nsize_t sink_write(struct sink *s, const uint8_t *p, size_t n);\n',
'size_t sink_write(struct sink *s, const uint8_t *p, size_t n) { size_t k = n < s->cap ? n : s->cap; for (size_t i = 0; i < k; i++) s->b[i] = p[i]; s->n = k; return k; }\n')
# W06 Cの読取り口から、決まった長さの記録を読む
G('W06','Cの読取り口から見出しと本体を読む。途中で失敗したら片づけて理由を返す',{'a':'''extern(c, struct src) type Source;
unchecked extern(c, src_read) fn fetch(s: ref<write,Source>, into: span<write,byte>) -> usize;

struct Record { body: HeapArray<byte>, kind: u8 }
sum Loaded { Got(Record), End, Short(usize), Too_big(usize), No_memory(usize), }

fn load(s: ref<write,Source>, limit: usize) -> Loaded {
    let head = Array<byte,2>{byte(u8(0)), byte(u8(0))};
    let got = loan_write(head) { |w| fetch(s, array_span(w)) };
    if (got == usize(0)) { return Loaded::End; } else { };
    if (got != usize(2)) { return Loaded::Short(got); } else { };
    let kind = loan_read(head) { |r| u8(read(element(array_span(r), usize(0)))) };
    let size = loan_read(head) { |r| usize(u8(read(element(array_span(r), usize(1))))) };
    if (size > limit) { return Loaded::Too_big(size); } else { };
    let body = match try_heap_array<byte>(size) {
        None => { return Loaded::No_memory(size); },
        Some(b) => { b },
    };
    let n = loan_write(body) { |w| fetch(s, array_span(w)) };
    if (n != size) {
        release_heap(body);
        return Loaded::Short(n);
    } else { };
    Loaded::Got(Record { body: body, kind: kind })
}

fn weigh(r: Record) -> u32 {
    let kind = r@kind;
    let t = loan_read(r) { |q|
        let s = array_span(q@body);
        loop (i = usize(0), acc = u32(0)) {
            if (i < len(s) && acc < u32(1000000)) { continue(i + usize(1), acc + u32(u8(read(element(s, i))))); } else { break acc; }
        }
    };
    let Record { body, kind: k } = r;
    release_heap(body);
    if (t < u32(2000000)) { t * u32(kind) } else { u32(0) }
}

export(c) fn read_record(nonnull s: ref<write,Source>, limit: usize, nonnull weight: ref<write,u32>) -> i32 {
    match load(s, limit) {
        Got(r) => {
            store(weight, weigh(r));
            i32(0)
        },
        End => { i32(1) },
        Short(n) => { i32(-1) },
        Too_big(n) => { i32(-2) },
        No_memory(n) => { i32(-3) },
    }
}
'''},'''
const uint8_t d[9] = {3,2,10,20, 1,0, 7,4,1};
struct src s = {d,9,0}; uint32_t w = 5;
T(read_record(&s,10,&w),0); C(1,1); T(w,90);
T(read_record(&s,10,&w),0); C(0,0); T(w,0); w = 5;
T(read_record(&s,10,&w),-1); C(1,1); T(w,5);
T(read_record(&s,10,&w),1); C(0,0);
s.at = 0; T(read_record(&s,1,&w),-2); C(0,0);
s.at = 0; F(1); T(read_record(&s,10,&w),-3); C(0,0);
s.at = 8; T(read_record(&s,10,&w),-1); C(0,0);
''',INC+'struct src { const uint8_t *p; size_t n; size_t at; };\nsize_t src_read(struct src *s, uint8_t *to, size_t n);\n',
'size_t src_read(struct src *s, uint8_t *to, size_t n) { size_t k = 0; while (k < n && s->at < s->n) to[k++] = s->p[s->at++]; return k; }\n')
