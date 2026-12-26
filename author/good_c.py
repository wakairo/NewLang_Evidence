# 正しい例：Cを呼ぶ形、2つを合わせた物。
from lib import G
INC='#include <stdbool.h>\n#include <stddef.h>\n#include <stdint.h>\n'
tys=[('i8','int8_t','(int8_t)(v - 1)'),('i16','int16_t','(int16_t)(v / 2)'),('i32','int32_t','-v'),('i64','int64_t','v + 1'),
('u8','uint8_t','(uint8_t)(255 - v)'),('u16','uint16_t','(uint16_t)(v / 3)'),('u32','uint32_t','~v'),('u64','uint64_t','v >> 1'),
('m8','uint8_t','(uint8_t)(v + 1)'),('m16','uint16_t','(uint16_t)(v + 1)'),('m32','uint32_t','v + 1u'),('m64','uint64_t','v + 1u'),
('usize','size_t','v + 3u'),('bool','bool','!v'),('byte','uint8_t','(uint8_t)(v ^ 0xF0)')]
H=INC+''.join(f'{c} x_{p}({c} v);\n' for p,c,_ in tys)+'void x_note(int32_t v);\nint32_t x_noted(void);\n'
C='static int32_t noted;\n'+''.join(f'{c} x_{p}({c} v) {{ return {e}; }}\n' for p,c,e in tys)+'void x_note(int32_t v) { noted = v; }\nint32_t x_noted(void) { return noted; }\n'
dec=''.join(f'unchecked extern(c) fn x_{p}(v: {p}) -> {p};\n' for p,_,_ in tys)+'unchecked extern(c) fn x_note(v: i32) -> unit;\nunchecked extern(c) fn x_noted() -> i32;\n'
G('C01','数の値渡しと結果。全部の型。unitの結果と引数0個',{
'a':dec+''.join(f'export(c) fn go_{p}(v: {p}) -> {p} {{ x_{p}(v) }}\n' for p,_,_ in tys)+'export(c) fn go_note(v: i32) -> i32 {\n    x_note(v);\n    x_noted()\n}\n',
'b':dec+''.join(f'fn mid_{p}(v: {p}) -> {p} {{\n    let r = x_{p}(v);\n    return r;\n}}\nexport(c) fn go_{p}(v: {p}) -> {p} {{\n    let r = mid_{p}(v);\n    r\n}}\n' for p,_,_ in tys)+'export(c) fn go_note(v: i32) -> i32 {\n    let u = x_note(v);\n    let r = x_noted();\n    return r;\n}\n',
},'''
T(go_i8(-127),-128); T(go_i16(-9),-4); T(go_i32(-7),7); T(go_i64(INT64_C(-5000000000)),INT64_C(-4999999999));
T(go_u8(5),250); T(go_u16(65535),21845); T(go_u32(0),4294967295u); T(go_u64(UINT64_MAX),INT64_MAX);
T(go_m8(255),0); T(go_m16(65535),0); T(go_m32(4294967295u),0); T(go_m64(UINT64_MAX),0);
T(go_usize(4),7); T(go_bool(true),false); T(go_bool(false),true); T(go_byte(0x0F),255);
T(go_note(-12),-12);
''',H,C)

XD='unchecked extern(c) fn x_div(a: i32, b: i32, q: ref<write,i32>, r: ref<write,i32>) -> bool;\n'
PUT='''fn put(out: ref<write,Array<i32,2>>, q: i32, r: i32) -> unit {
    let s = array_span(out);
    store(element(s, usize(0)), q);
    store(element(s, usize(1)), r);
}
'''
SIG='export(c) fn go(a: i32, b: i32, nonnull out: ref<write,Array<i32,2>>) -> bool {\n'
G('C02','refで渡した所の値。Cが書かなければ前の値',{
'a':XD+PUT+SIG+'''    let q = i32(-1);
    let r = i32(-2);
    let ok = loan_write(q) { |qw| loan_write(r) { |rw| x_div(a, b, qw, rw) } };
    put(out, q, r);
    ok
}
''',
'b':XD+PUT+'''fn mid(a: i32, b: i32, q: ref<write,i32>, r: ref<write,i32>) -> bool { x_div(a, b, q, r) }
'''+SIG+'''    let q = i32(-1);
    let r = i32(-2);
    let ok = loan_write(q) { |qw| loan_write(r) { |rw| mid(a, b, qw, rw) } };
    put(out, q, r);
    return ok;
}
''',
'c':XD+PUT+'struct Qr { q: i32, r: i32 }\n'+SIG+'''    let p = Qr { q: i32(-1), r: i32(-2) };
    let ok = loan_write(p@q) { |qw| loan_write(p@r) { |rw| x_div(a, b, qw, rw) } };
    let Qr { q, r } = p;
    put(out, q, r);
    ok
}
''',
'd':XD+PUT+SIG+'''    let t = Array<i32,2>{i32(-1), i32(-2)};
    let ok = loan_write(t) { |w|
        let s = array_span(w);
        let qw = element(s, usize(0));
        x_div(a, b, qw, element(s, usize(1)))
    };
    let q = loan_read(t) { |r| read(element(array_span(r), usize(0))) };
    let r = loan_read(t) { |v| read(element(array_span(v), usize(1))) };
    put(out, q, r);
    ok
}
''',
},'''
int32_t o[2] = {9,9};
T(go(17,5,o),true); T(o[0],3); T(o[1],2);
T(go(17,0,o),false); T(o[0],-1); T(o[1],-2);
''',INC+'bool x_div(int32_t a, int32_t b, int32_t *q, int32_t *r);\n',
'bool x_div(int32_t a, int32_t b, int32_t *q, int32_t *r) { if (b == 0) return false; *q = a / b; *r = a % b; return true; }\n')

XC='unchecked extern(c) fn x_clear(s: span<write,u8>) -> unit;\nunchecked extern(c) fn x_sum(s: span<read,u8>) -> u32;\n'
HC=INC+'void x_clear(uint8_t *s, size_t n);\nuint32_t x_sum(const uint8_t *s, size_t n);\n'
CC='void x_clear(uint8_t *s, size_t n) { for (size_t i = 0; i < n; i++) s[i] = 0; }\nuint32_t x_sum(const uint8_t *s, size_t n) { uint32_t t = 0; for (size_t i = 0; i < n; i++) t += s[i]; return t; }\n'
G('C03','渡していない所と、readで渡した所の値の事実が残る（割る数に使う）',{
'a':XC+'''export(c) fn go(top: u8) -> u8 {
    let a = Array<u8,2>{u8(1), u8(1)};
    let b = Array<u8,3>{u8(9), u8(9), u8(9)};
    loan_write(a) { |aw|
        let s = array_span(aw);
        store(element(s, usize(0)), u8(5));
        loan_write(b) { |bw| x_clear(array_span(bw)) };
        top / read(element(s, usize(0)))
    }
}
''',
'b':XC+'''export(c) fn go(top: u8) -> u8 {
    let a = Array<u8,2>{u8(1), u8(1)};
    loan_write(a) { |aw|
        let s = array_span(aw);
        store(element(s, usize(0)), u8(5));
        x_sum(s);
        top / read(element(s, usize(0)))
    }
}
''',
'c':XC+'''export(c) fn go(top: u8) -> u8 {
    let a = Array<u8,2>{u8(5), u8(1)};
    loan_write(a) { |aw|
        let s = array_span(aw);
        let d = read(element(s, usize(0)));
        x_clear(s);
        if (d > u8(0)) { top / d } else { u8(77) }
    }
}
''',
'd':XC+'''fn wipe(s: span<write,u8>) -> unit { x_clear(s) }
export(c) fn go(top: u8) -> u8 {
    let d = u8(5);
    let b = Array<u8,3>{u8(9), u8(9), u8(9)};
    loan_write(b) { |bw| wipe(array_span(bw)) };
    top / d
}
''',
},'''
T(go(100),20); T(go(4),0);
''',HC,CC)

XO='unchecked extern(c) fn x_desc(s: Option<span<read,u16>>) -> i32;\n'
G('C04','Optionの範囲：無い・長さ0・値あり',{
'a':XO+'export(c) fn go(s: Option<span<read,u16>>) -> i32 { x_desc(s) }\n',
'b':XO+'''export(c) fn go(s: Option<span<read,u16>>) -> i32 {
    match s {
        None => { x_desc(Option<span<read,u16>>::None) },
        Some(t) => { x_desc(Option<span<read,u16>>::Some(t)) },
    }
}
''',
'c':XO+'''fn mid(s: Option<span<read,u16>>) -> i32 {
    let r = x_desc(s);
    return r;
}
export(c) fn go(s: Option<span<read,u16>>) -> i32 { mid(s) }
''',
'd':XO+'''unchecked extern(c) fn x_desc_some(s: span<read,u16>) -> i32;
export(c) fn go(s: Option<span<read,u16>>) -> i32 {
    match s {
        Some(t) => { return x_desc_some(t); },
        None => { },
    };
    x_desc(Option<span<read,u16>>::None)
}
''',
},'''
uint16_t v[3] = {10,20,30};
T(go(NULL,0),-1); T(go(NULL,3),-1); T(go(v,0),-2); T(go(v,3),60); T(go(v+1,1),20);
''',INC+'int32_t x_desc(const uint16_t *s, size_t n);\nint32_t x_desc_some(const uint16_t *s, size_t n);\n',
'''int32_t x_desc(const uint16_t *s, size_t n) { if (!s) return n == 0 ? -1 : -100; if ((uintptr_t)s % _Alignof(uint16_t)) return -101; if (n == 0) return -2; int32_t t = 0; for (size_t i = 0; i < n; i++) t += s[i]; return t; }
int32_t x_desc_some(const uint16_t *s, size_t n) { return s ? x_desc(s, n) : -102; }
''')

XN='unchecked extern(c) fn x_next() -> i32;\nunchecked extern(c) fn x_pair(a: i32, b: i32) -> i32;\n'
G('C05','順番と回数：結果を使わない呼出しも消えず、同じ呼出しは別の値',{
'a':XN+'export(c) fn go() -> i32 {\n    x_next();\n    x_pair(x_next(), x_next())\n}\n',
'b':XN+'export(c) fn go() -> i32 {\n    let unused = x_next();\n    let a = x_next();\n    let b = x_next();\n    x_pair(a, b)\n}\n',
'c':XN+'fn tick() -> i32 { x_next() }\nexport(c) fn go() -> i32 {\n    tick();\n    let a = tick();\n    return x_pair(a, tick());\n}\n',
},'''
T(go(),23); T(go(),56); T(x_next(),7);
''',INC+'int32_t x_next(void);\nint32_t x_pair(int32_t a, int32_t b);\n','static int32_t k;\nint32_t x_next(void) { return ++k; }\nint32_t x_pair(int32_t a, int32_t b) { return a * 10 + b; }\n')

XP='unchecked extern(c) fn x_pick(n: usize) -> usize;\n'
G('C06','Cの結果を、範囲を確かめてから添字に使う',{
'a':XP+'''export(c) fn go(nonnull s: span<read,u8>) -> u8 {
    let i = x_pick(len(s));
    if (i < len(s)) { read(element(s, i)) } else { u8(255) }
}
''',
'b':XP+'''fn at(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(255) }
}
export(c) fn go(nonnull s: span<read,u8>) -> u8 { at(s, x_pick(len(s))) }
''',
'c':XP+'''export(c) fn go(nonnull s: span<read,u8>) -> u8 {
    let n = len(s);
    let i = x_pick(n);
    if (i >= n) { return u8(255); } else { };
    let j = i;
    return read(element(s, j));
}
''',
},'''
uint8_t v[3] = {11,22,33};
x_set(0); T(go(v,3),11); x_set(2); T(go(v,3),33); x_set(3); T(go(v,3),255); x_set(SIZE_MAX); T(go(v,3),255); x_set(0); T(go(v,0),255);
''',INC+'size_t x_pick(size_t n);\nvoid x_set(size_t v);\n','static size_t v0;\nsize_t x_pick(size_t n) { (void)n; return v0; }\nvoid x_set(size_t v) { v0 = v; }\n')

HB=INC+'''struct x_box { int32_t v; int32_t calls; };
typedef struct x_box x_box_t;
int32_t x_box_add(struct x_box *b, int32_t v);
int32_t x_box_get(const struct x_box *b);
void store(struct x_box *b, int32_t v);
int32_t x_same(const struct x_box *a, const struct x_box *b);
int32_t x_into(struct x_box *a, const struct x_box *b);
'''
CB='''int32_t x_box_add(struct x_box *b, int32_t v) { b->v += v; b->calls++; return b->v; }
int32_t x_box_get(const struct x_box *b) { return b->v * 10 + b->calls; }
void store(struct x_box *b, int32_t v) { b->v = v; }
int32_t x_same(const struct x_box *a, const struct x_box *b) { return a == b ? 1 : 2; }
int32_t x_into(struct x_box *a, const struct x_box *b) { a->v += b->v; return a->v; }
'''
BX='extern(c, struct x_box) type Box;\nunchecked extern(c, x_box_add) fn add(b: ref<write,Box>, v: i32) -> i32;\nunchecked extern(c, x_box_get) fn look(b: ref<read,Box>) -> i32;\nunchecked extern(c, store) fn c_store(b: ref<write,Box>, v: i32) -> unit;\n'
G('C07','中を見ないCの型と、別の綴り。組込みの名前と同じCの名前、二重の宣言、弱化',{
'a':BX+'''export(c) fn go(nonnull b: ref<write,Box>, v: i32) -> i32 {
    c_store(b, i32(4));
    add(b, v);
    add(b, v);
    look(b)
}
''',
'b':BX+'''fn twice(b: ref<write,Box>, v: i32) -> unit {
    add(b, v);
    add(b, v);
}
fn see(b: ref<read,Box>) -> i32 { look(b) }
export(c) fn go(nonnull b: ref<write,Box>, v: i32) -> i32 {
    c_store(b, i32(4));
    twice(b, v);
    return see(b);
}
''',
'c':BX.replace('struct x_box) type','x_box_t) type')+'''unchecked extern(c, x_box_add) fn plus(target: ref<write,Box>, amount: i32) -> i32;
export(c) fn go(nonnull b: ref<write,Box>, v: i32) -> i32 {
    c_store(b, i32(4));
    let p = add(b, v);
    let q = plus(b, v);
    let r = look(b);
    r
}
''',
'd':'extern(c) type x_box_t;\n'+BX.split('\n',1)[1].replace('Box','x_box_t')+'''export(c) fn go(nonnull b: ref<write,x_box_t>, v: i32) -> i32 {
    let scratch = i32(4);
    loan_write(scratch) { |w| store(w, read(w)) };
    c_store(b, scratch);
    add(b, v);
    add(b, v);
    look(b)
}
''',
},'''
struct x_box b = {100, 0};
T(go(&b,3),102); T(b.v,10); T(go(&b,-2),4);
''',HB,CB)

XS='unchecked extern(c) fn x_rot(a: ref<write,Array<u8,4>>) -> unit;\nunchecked extern(c) fn x_rotn(a: span<write,u8>) -> unit;\n'
def c08(call): return XS+'''export(c) fn go(nonnull out: ref<write,Array<u8,4>>) -> unit {
    let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};
    '''+call+'''
    let s = array_span(out);
    loan_read(a) { |r| copy_elements(s, array_span(r)) };
}
'''
G('C08','固定Arrayのrefと、同じ範囲のspan',{
'a':c08('loan_write(a) { |w| x_rot(w) };'),
'b':c08('loan_write(a) { |w| x_rotn(array_span(w)) };'),
'c':c08('loan_write(a) { |w| mid(w) };')+'fn mid(a: ref<write,Array<u8,4>>) -> unit { x_rot(a) }\n',
},'''
uint8_t o[5] = {0,0,0,0,99};
go(o); T(o[0],2); T(o[1],3); T(o[2],4); T(o[3],1); T(o[4],99);
''',INC+'void x_rot(uint8_t *a);\nvoid x_rotn(uint8_t *a, size_t n);\n','void x_rotn(uint8_t *a, size_t n) { if (n == 0) return; uint8_t f = a[0]; for (size_t i = 1; i < n; i++) a[i - 1] = a[i]; a[n - 1] = f; }\nvoid x_rot(uint8_t *a) { x_rotn(a, 4); }\n')

XG='unchecked extern(c) fn x_neg(s: span<write,i16>) -> usize;\n'
SIG='export(c) fn go(nonnull s: span<write,i16>, at: usize, n: usize) -> usize {\n'
G('C09','部分範囲を渡す：範囲の外の値は変わらない',{
'a':XG+SIG+'''    if (at <= len(s)) {
        let room = len(s) - at;
        if (n <= room) { x_neg(subspan(s, at, n)) } else { usize(100) }
    } else { usize(200) }
}
''',
'b':XG+'''fn part(s: span<write,i16>, at: usize, n: usize) -> usize {
    if (at > len(s)) { return usize(200); } else { };
    let room = len(s) - at;
    if (n > room) { return usize(100); } else { };
    let p = subspan(s, at, n);
    return x_neg(p);
}
'''+SIG+'''    let r = part(s, at, n);
    r
}
''',
},'''
int16_t v[4] = {1,2,3,4};
T(go(v,4,1,2),2); T(v[0],1); T(v[1],-2); T(v[2],-3); T(v[3],4);
T(go(v,4,4,0),0); T(go(v,4,3,2),100); T(go(v,4,5,0),200); T(v[3],4);
''',INC+'size_t x_neg(int16_t *s, size_t n);\n','size_t x_neg(int16_t *s, size_t n) { for (size_t i = 0; i < n; i++) s[i] = (int16_t)-s[i]; return n; }\n')

XM='unchecked extern(c) fn x_move(dst: span<write,u8>, src: span<read,u8>) -> unit;\n'
SIG='export(c) fn go(nonnull s: span<write,u8>, i: usize, j: usize, n: usize) -> bool {\n'
GU='''    if (i > len(s)) { return false; } else { };
    if (j > len(s)) { return false; } else { };
    let ri = len(s) - i;
    let rj = len(s) - j;
    if (n > ri) { return false; } else { };
    if (n > rj) { return false; } else { };
'''
G('C10','重なりは始める前に停止。端が接する・長さ0は動く',{
'a':XM+SIG+GU+'    x_move(subspan(s, i, n), subspan(s, j, n));\n    true\n}\n',
'b':XM+SIG+GU+'    let d = subspan(s, i, n);\n    let e = subspan(s, j, n);\n    x_move(d, e);\n    return true;\n}\n',
'c':XM+'fn mid(d: span<write,u8>, e: span<read,u8>) -> unit { x_move(d, e) }\n'+SIG+GU+'    mid(subspan(s, i, n), subspan(s, j, n));\n    true\n}\n',
},'''
uint8_t v[6] = {1,2,3,4,5,6};
T(go(v,6,0,2,3),true); T(v[2],4); T(v[3],4);
''' .replace('go(v,6,0,2,3)','go(v,6,0,3,3)').replace('T(v[2],4); T(v[3],4);','T(v[0],4); T(v[2],6); T(v[3],4);')+'''
T(go(v,6,1,1,0),true); T(go(v,6,5,0,2),false);
TRAP(go(v,6,0,2,3)); TRAP(go(v,6,2,2,1)); TRAP(go(v,6,3,1,3));
T(v[1],5);
''',INC+'void x_move(uint8_t *d, size_t dn, const uint8_t *s, size_t sn);\n','extern void h_mark(void);\nvoid x_move(uint8_t *d, size_t dn, const uint8_t *s, size_t sn) { h_mark(); for (size_t i = 0; i < dn && i < sn; i++) d[i] = s[i]; }\n')

G('C14','長さ0かもしれない同じ範囲を2回渡す：断らず、呼ぶ直前に確かめる',{
'a':XM+'export(c) fn go(nonnull s: span<write,u8>) -> bool {\n    x_move(s, s);\n    true\n}\n',
'b':XM+'export(c) fn go(nonnull s: span<write,u8>) -> bool {\n    let t = s;\n    x_move(s, t);\n    return true;\n}\n',
'c':XM+'fn mid(d: span<write,u8>, e: span<read,u8>) -> unit { x_move(d, e) }\nexport(c) fn go(nonnull s: span<write,u8>) -> bool {\n    mid(s, s);\n    true\n}\n',
},'''
uint8_t v[3] = {1,2,3};
T(go(v,0),true); TRAP(go(v,3)); TRAP(go(v,1)); T(v[0],1);
''',INC+'void x_move(uint8_t *d, size_t dn, const uint8_t *s, size_t sn);\n','extern void h_mark(void);\nvoid x_move(uint8_t *d, size_t dn, const uint8_t *s, size_t sn) { h_mark(); for (size_t i = 0; i < dn && i < sn; i++) d[i] = s[i]; }\n')

BY='extern(c, struct x_box) type Box;\nunchecked extern(c) fn x_same(a: ref<read,Box>, b: ref<read,Box>) -> i32;\nunchecked extern(c) fn x_into(a: ref<write,Box>, b: ref<read,Box>) -> i32;\n'
G('C11','Cの型のrefを2つ：readどうしは同じ物でよい、writeを含むなら停止',{
'a':BY+'export(c) fn same(nonnull a: ref<read,Box>, nonnull b: ref<read,Box>) -> i32 { x_same(a, b) }\nexport(c) fn into(nonnull a: ref<write,Box>, nonnull b: ref<read,Box>) -> i32 { x_into(a, b) }\n',
'b':BY+'''fn m1(a: ref<read,Box>, b: ref<read,Box>) -> i32 { x_same(a, b) }
fn m2(a: ref<write,Box>, b: ref<read,Box>) -> i32 {
    let r = x_into(a, b);
    return r;
}
export(c) fn same(nonnull a: ref<read,Box>, nonnull b: ref<read,Box>) -> i32 { m1(a, b) }
export(c) fn into(nonnull a: ref<write,Box>, nonnull b: ref<read,Box>) -> i32 { m2(a, b) }
''',
},'''
struct x_box p = {5,0}, q = {6,0};
T(same(&p,&p),1); T(same(&p,&q),2); T(into(&p,&q),11); TRAP(into(&p,&p));
''',HB,CB)

XB='unchecked extern(c) fn x_flip(s: span<write,bool>) -> unit;\nunchecked extern(c) fn x_mask(s: span<write,byte>, v: m8) -> unit;\nunchecked extern(c) fn x_add(s: span<write,m32>, v: m32) -> m32;\n'
G('C12','bool・byte・mNの範囲',{
'a':XB+'''export(c) fn go(v: u8, w: m32) -> m32 {
    let f = Array<bool,2>{true, false};
    loan_write(f) { |r| x_flip(array_span(r)) };
    let b = Array<byte,2>{byte(v), byte(u8(1))};
    loan_write(b) { |r| x_mask(array_span(r), m8(15)) };
    let m = Array<m32,2>{w, m32(4294967295)};
    let t = loan_write(m) { |r| x_add(array_span(r), m32(2)) };
    let f1 = loan_read(f) { |r| read(element(array_span(r), usize(1))) };
    let b0 = loan_read(b) { |r| read(element(array_span(r), usize(0))) };
    if (f1) {
        if (u8(b0) == u8(11)) { t } else { t + m32(1) }
    } else { m32(0) }
}
''',
'b':XB+'''fn flags() -> bool {
    let f = Array<bool,2>{true, false};
    loan_write(f) { |r|
        let s = array_span(r);
        x_flip(s);
        read(element(s, usize(1)))
    }
}
fn low(v: u8) -> u8 {
    let b = Array<byte,2>{byte(v), byte(u8(1))};
    let b0 = loan_write(b) { |r|
        let s = array_span(r);
        x_mask(s, m8(15));
        read(element(s, usize(0)))
    };
    return u8(b0);
}
export(c) fn go(v: u8, w: m32) -> m32 {
    let ok = flags();
    let l = low(v);
    let m = Array<m32,2>{w, m32(4294967295)};
    let t = loan_write(m) { |r| x_add(array_span(r), m32(2)) };
    if (ok) {
        if (l == u8(11)) { t } else { t + m32(1) }
    } else { m32(0) }
}
''',
},'''
T(go(0xAB,10),13); T(go(0x10,0),4);
''',INC+'void x_flip(bool *s, size_t n);\nvoid x_mask(uint8_t *s, size_t n, uint8_t v);\nuint32_t x_add(uint32_t *s, size_t n, uint32_t v);\n','void x_flip(bool *s, size_t n) { for (size_t i = 0; i < n; i++) s[i] = !s[i]; }\nvoid x_mask(uint8_t *s, size_t n, uint8_t v) { for (size_t i = 0; i < n; i++) s[i] &= v; }\nuint32_t x_add(uint32_t *s, size_t n, uint32_t v) { uint32_t t = 0; for (size_t i = 0; i < n; i++) { s[i] += v; t += s[i]; } return t; }\n')

XQ='unchecked extern(c) fn x_probe() -> bool;\n'
G('C13','条件の中の呼出し：短絡で届いた時だけ1回',{
'a':XQ+'export(c) fn go(ready: bool) -> bool { ready && x_probe() }\n',
'b':XQ+'export(c) fn go(ready: bool) -> bool {\n    if (ready) { x_probe() } else { false }\n}\n',
'c':XQ+'export(c) fn go(ready: bool) -> bool {\n    if (ready && x_probe()) { return true; } else { return false; }\n}\n',
},'''
T(go(false),false); T(x_count(),0); T(go(true),true); T(x_count(),1); T(go(true),false); T(x_count(),2);
''',INC+'bool x_probe(void);\nint32_t x_count(void);\n','static int32_t c;\nbool x_probe(void) { return c++ % 2 == 0; }\nint32_t x_count(void) { return c; }\n')

# ---- 合わせた物
XF='unchecked extern(c) fn x_fill(s: span<write,u8>, k: u8) -> i32;\nunchecked extern(c) fn x_sum(s: span<read,u8>) -> u32;\n'
HF=INC+'int32_t x_fill(uint8_t *s, size_t n, uint8_t k);\nuint32_t x_sum(const uint8_t *s, size_t n);\n'
CF='int32_t x_fill(uint8_t *s, size_t n, uint8_t k) { if (k == 0) return -5; for (size_t i = 0; i < n; i++) s[i] = k; return 0; }\nuint32_t x_sum(const uint8_t *s, size_t n) { uint32_t t = 0; for (size_t i = 0; i < n; i++) t += s[i]; return t; }\n'
CLOSE='''fn close(d: HeapArray<u8>) -> u32 {
    let t = loan_read(d) { |r| x_sum(array_span(r)) };
    release_heap(d);
    t
}
'''.replace('fn close(','fn finish(')
G('M01','取り出した持ち主をCに貸し、戻してから返す',{
'a':XF+CLOSE+'''fn stage(o: Option<HeapArray<u8>>, k: u8) -> Option<HeapArray<u8>> {
    match o {
        None => { Option<HeapArray<u8>>::None },
        Some(b) => {
            loan_write(b) { |w| x_fill(array_span(w), k) };
            Option<HeapArray<u8>>::Some(b)
        },
    }
}
export(c) fn go(n: usize, k: u8) -> u32 {
    match stage(try_heap_array<u8>(n), k) {
        None => { u32(7777) },
        Some(d) => { finish(d) },
    }
}
''',
'b':XF+CLOSE+'''sum Held { Nothing, Bytes(HeapArray<u8>), }
fn open_it(n: usize) -> Held {
    match try_heap_array<u8>(n) {
        None => { Held::Nothing },
        Some(b) => { Held::Bytes(b) },
    }
}
fn stage(h: Held, k: u8) -> Held {
    let b = match h {
        Nothing => { return Held::Nothing; },
        Bytes(x) => { x },
    };
    let code = loan_write(b) { |w| x_fill(array_span(w), k) };
    return Held::Bytes(b);
}
export(c) fn go(n: usize, k: u8) -> u32 {
    let h = open_it(n);
    let g = stage(h, k);
    match g {
        Nothing => { u32(7777) },
        Bytes(d) => { finish(d) },
    }
}
''',
'c':XF+CLOSE+'''struct Buf { data: HeapArray<u8>, code: i32 }
fn stage(o: Option<Buf>, k: u8) -> Option<Buf> {
    match o {
        None => { Option<Buf>::None },
        Some(b) => {
            let code = loan_write(b@data) { |w| x_fill(array_span(w), k) };
            let Buf { data, code: old } = b;
            Option<Buf>::Some(Buf { data: data, code: code })
        },
    }
}
export(c) fn go(n: usize, k: u8) -> u32 {
    let o = match try_heap_array<u8>(n) {
        None => { Option<Buf>::None },
        Some(d) => { Option<Buf>::Some(Buf { data: d, code: i32(1) }) },
    };
    match stage(o, k) {
        None => { u32(7777) },
        Some(b) => {
            let Buf { data, code } = b;
            finish(data)
        },
    }
}
''',
},'''
T(go(5,7),35); C(1,1); T(go(5,0),0); C(1,1); T(go(0,7),0); C(0,0); F(1); T(go(5,7),7777); C(0,0);
''',HF,CF)
G('M02','Cが失敗を返したら、持ち主を失敗の側で返す',{
'a':XF+CLOSE+'''struct Failed { data: HeapArray<u8>, code: i32 }
sum Filled { Ok(HeapArray<u8>), Bad(Failed), }
fn load(d: HeapArray<u8>, k: u8) -> Filled {
    let code = loan_write(d) { |w| x_fill(array_span(w), k) };
    if (code == i32(0)) { Filled::Ok(d) } else { Filled::Bad(Failed { data: d, code: code }) }
}
export(c) fn go(n: usize, k: u8) -> i64 {
    match try_heap_array<u8>(n) {
        None => { i64(-1) },
        Some(d) => {
            match load(d, k) {
                Ok(b) => { i64(finish(b)) },
                Bad(f) => {
                    let Failed { data, code } = f;
                    release_heap(data);
                    i64(code)
                },
            }
        },
    }
}
''',
'b':XF+CLOSE+'''struct Failed { data: HeapArray<u8>, code: i32 }
sum Filled { Ok(HeapArray<u8>), Bad(Failed), }
fn load(d: HeapArray<u8>, k: u8) -> Filled {
    let code = loan_write(d) { |w| x_fill(array_span(w), k) };
    if (code != i32(0)) { return Filled::Bad(Failed { code: code, data: d }); } else { };
    return Filled::Ok(d);
}
export(c) fn go(n: usize, k: u8) -> i64 {
    let d = match try_heap_array<u8>(n) {
        None => { return i64(-1); },
        Some(x) => { x },
    };
    let r = load(d, k);
    let b = match r {
        Ok(x) => { x },
        Bad(f) => {
            let Failed { data: back, code: why } = f;
            release_heap(back);
            return i64(why);
        },
    };
    let t = finish(b);
    i64(t)
}
''',
},'''
T(go(5,7),35); C(1,1); T(go(5,0),-5); C(1,1); F(1); T(go(5,7),-1); C(0,0);
''',HF,CF)
XY='unchecked extern(c) fn x_join(dst: span<write,u8>, a: span<read,u8>, b: Option<span<read,u8>>) -> usize;\nunchecked extern(c) fn x_sum(s: span<read,u8>) -> u32;\n'
G('M03','2つの持ち主をCに同時に貸し、1つを解放し1つを返す',{
'a':XY+CLOSE+'''fn joined(a: HeapArray<u8>, n: usize) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(n) {
        None => {
            release_heap(a);
            Option<HeapArray<u8>>::None
        },
        Some(d) => {
            loan_write(d) { |w| loan_read(a) { |r| x_join(array_span(w), array_span(r), Option<span<read,u8>>::None) } };
            release_heap(a);
            Option<HeapArray<u8>>::Some(d)
        },
    }
}
export(c) fn go(n: usize) -> u32 {
    match try_heap_array<u8>(usize(2)) {
        None => { u32(1111) },
        Some(a) => {
            loan_write(a) { |w| store(element(array_span(w), usize(1)), u8(40)) };
            match joined(a, n) {
                None => { u32(2222) },
                Some(d) => { finish(d) },
            }
        },
    }
}
''',
'b':XY+CLOSE+'''sum Out { Made(HeapArray<u8>), Lost, }
fn lend(d: span<write,u8>, a: span<read,u8>, b: Option<span<read,u8>>) -> usize { x_join(d, a, b) }
fn joined(a: HeapArray<u8>, n: usize) -> Out {
    let d = match try_heap_array<u8>(n) {
        None => {
            release_heap(a);
            return Out::Lost;
        },
        Some(x) => { x },
    };
    let k = loan_read(a) { |r| loan_write(d) { |w| lend(array_span(w), array_span(r), Option<span<read,u8>>::None) } };
    release_heap(a);
    return Out::Made(d);
}
export(c) fn go(n: usize) -> u32 {
    let a = match try_heap_array<u8>(usize(2)) {
        None => { return u32(1111); },
        Some(x) => { x },
    };
    loan_write(a) { |w|
        let s = array_span(w);
        store(element(s, usize(1)), u8(40));
    };
    let o = joined(a, n);
    match o {
        Lost => { u32(2222) },
        Made(d) => { finish(d) },
    }
}
''',
},'''
T(go(2),42); C(2,2); T(go(5),42); C(2,2); T(go(1),1); C(2,2); T(go(0),0); C(1,1);
F(1); T(go(2),1111); C(0,0); F(2); T(go(2),2222); C(1,1);
''',INC+'size_t x_join(uint8_t *d, size_t dn, const uint8_t *a, size_t an, const uint8_t *b, size_t bn);\nuint32_t x_sum(const uint8_t *s, size_t n);\n',
'size_t x_join(uint8_t *d, size_t dn, const uint8_t *a, size_t an, const uint8_t *b, size_t bn) { size_t k = 0; if (b != NULL || bn != 0) return 0; while (k < dn && k < an) { d[k] = (uint8_t)(a[k] + 1); k++; } return k; }\nuint32_t x_sum(const uint8_t *s, size_t n) { uint32_t t = 0; for (size_t i = 0; i < n; i++) t += s[i]; return t; }\n')
