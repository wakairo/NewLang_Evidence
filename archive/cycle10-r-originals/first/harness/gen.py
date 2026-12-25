import json,os
S={}
SUM='''fn total(s: span<read,m32>) -> m32 {
    loop (i = usize(0), acc = m32(0)) {
        if (i < len(s)) {
            let e = element(s, i);
            let x = read(e);
            continue(i + usize(1), acc + x);
        } else {
            break acc;
        }
    }
}
'''
AT='''fn at4(a: Array<u8,4>, i: usize) -> u8 {
    loan_read(a) { |r|
        let s = array_span(r);
        if (i < len(s)) {
            let e = element(s, i);
            read(e)
        } else {
            u8(255)
        }
    }
}
'''
M4='let a = Array<m32,4>{m32(3), m32(5), m32(7), m32(4294967295)};'
def main(b): return 'fn main() -> unit {\n'+'\n'.join('    '+l if l else l for l in b.strip('\n').split('\n'))+'\n    unit\n}\n'
def case(i,title,src,exp,rule,vals,pair=''): S[i]=dict(title=title,expect=exp,rule=rule,values=vals,compare_with=pair,src=src)
# ---------------- A
case('A01','read・範囲1つ・全体・直接・最後まで',main(M4+'''
let r = loan_read(a) { |ra|
    let s = array_span(ra);
    loop (i = usize(0), acc = m32(0)) {
        if (i < len(s)) {
            let e = element(s, i);
            let x = read(e);
            continue(i + usize(1), acc + x);
        } else {
            break acc;
        }
    }
};
assert(r == m32(14));'''),'accept','25.9, 34.1','r=14 (3+5+7-1 mod 2^32)','A02,A03')
case('A02','A01を関数1つに出す',SUM+main(M4+'''
let r = loan_read(a) { |ra|
    let s = array_span(ra);
    total(s)
};
assert(r == m32(14));'''),'accept','25.11(追加文)','r=14','A01,A03,A04')
case('A03','A02の間に関数を1つ挟む',SUM+'''fn relay(s: span<read,m32>) -> m32 {
    total(s)
}
'''+main(M4+'''
let r = loan_read(a) { |ra|
    let s = array_span(ra);
    relay(s)
};
assert(r == m32(14));'''),'accept','25.11(追加文)','r=14','A02')
case('A04','A02にsubspanで切って渡す',SUM+main(M4+'''
let r = loan_read(a) { |ra|
    let s = array_span(ra);
    let t = subspan(s, usize(1), usize(2));
    total(t)
};
assert(r == m32(12));'''),'accept','25.7, 25.11(追加文)','r=12 (5+7)','A02')
case('A05','read・途中でreturn／最後まで','''fn find(s: span<read,u8>, key: u8) -> usize {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let e = element(s, i);
            let x = read(e);
            if (x == key) {
                return i;
            } else {
                continue(i + usize(1));
            }
        } else {
            break len(s);
        }
    }
}
'''+main('''let a = Array<u8,4>{u8(4), u8(9), u8(6), u8(9)};
let hit = loan_read(a) { |r|
    let s = array_span(r);
    find(s, u8(9))
};
let miss = loan_read(a) { |r|
    let s = array_span(r);
    find(s, u8(7))
};
assert(hit == usize(1));
assert(miss == usize(4));'''),'accept','25.11(追加文), 27.9','hit=1, miss=4','A02')
case('A06','write・範囲1つ・subspan・外側は不変','''fn fill(d: span<write,u8>, v: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(d)) {
            let e = element(d, i);
            store(e, v);
            continue(i + usize(1));
        } else {
            break unit;
        }
    }
}
'''+AT+main('''let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};
loan_write(a) { |w|
    let s = array_span(w);
    let t = subspan(s, usize(1), usize(2));
    fill(t, u8(9))
};
let v0 = at4(a, usize(0));
let v1 = at4(a, usize(1));
let v2 = at4(a, usize(2));
let v3 = at4(a, usize(3));
assert(v0 == u8(1));
assert(v1 == u8(9));
assert(v2 == u8(9));
assert(v3 == u8(4));'''),'accept','25.7, 25.11(追加文), 17.4','a=[1,9,9,4]','A04')
COPY='''fn copy_forward(d: span<write,u8>, s: span<read,u8>) -> usize {
    loop (i = usize(0)) {
        if (i < len(d)) {
            if (i < len(s)) {
                let from = element(s, i);
                let x = read(from);
                let to = element(d, i);
                store(to, x);
                continue(i + usize(1));
            } else {
                break i;
            }
        } else {
            break i;
        }
    }
}
'''
def chk(name,vals): return ''.join(f'\nlet {name}{k} = at4({name}, usize({k}));' for k in range(4))+''.join(f'\nassert({name}{k} == u8({v}));' for k,v in enumerate(vals))
case('A07','独立した範囲2つ・長さは関数の中で確認',COPY+AT+main('''let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};
let b = Array<u8,3>{u8(7), u8(8), u8(9)};
let n = loan_write(a) { |w|
    loan_read(b) { |r|
        let d = array_span(w);
        let s = array_span(r);
        copy_forward(d, s)
    }
};
assert(n == usize(3));'''+chk('a',[7,8,9,4])),'accept','25.11(追加文)','n=3, a=[7,8,9,4]','A08,A09')
def same(t0,t1,n,vals): return COPY+AT+main(f'''let a = Array<u8,4>{{u8(1), u8(2), u8(3), u8(4)}};
let n = loan_write(a) {{ |w|
    let whole = array_span(w);
    let d = subspan(whole, usize({t0[0]}), usize({t0[1]}));
    let s = subspan(whole, usize({t1[0]}), usize({t1[1]}));
    copy_forward(d, s)
}};
assert(n == usize({n}));'''+chk('a',vals))
case('A08','同じ配列の隣り合う範囲2つ',same((0,2),(2,2),2,[3,4,3,4]),'accept','25.7, 25.8, 25.11(追加文)','n=2, a=[3,4,3,4]','A07,A09')
case('A09','同じ配列の重なる範囲2つ',same((1,3),(0,3),3,[1,1,1,1]),'accept','25.7, 25.8, 25.11(追加文)','n=3, a=[1,1,1,1] (前から1要素ずつなので先頭が伝わる)','A07,A08')
def alias(again): return f'''fn pick(w: span<write,usize>, r: span<read,usize>, table: span<read,u8>) -> u8 {{
    if (usize(0) < len(w)) {{
        if (usize(0) < len(r)) {{
            let from = element(r, usize(0));
            let k = read(from);
            if (k < len(table)) {{
                let to = element(w, usize(0));
                store(to, usize(9));
{again}            }} else {{
                u8(253)
            }}
        }} else {{
            u8(254)
        }}
    }} else {{
        u8(255)
    }}
}}
'''+main('''let index = Array<usize,2>{usize(1), usize(2)};
let table = Array<u8,4>{u8(10), u8(20), u8(30), u8(40)};
let v = loan_write(index) { |iw|
    loan_read(table) { |tr|
        let w = array_span(iw);
        let t = array_span(tr);
        pick(w, w, t)
    }
};
assert(v == u8(20));''')
case('A10','重なる範囲へ書いた後、書く前の確認を読み直した値に使う',alias('''                let again = read(from);
                let e = element(table, again);
                read(e)
'''),'reject','25.11(追加文: 書いた後は前の事実を使えない), 25.6 (again < len(table) が未証明)','拒否位置: element(table, again)','A11')
case('A11','A10で、すでに読んだ値そのものを使う',alias('''                let e = element(table, k);
                read(e)
'''),'accept','25.11(追加文: 読んだ値は変わらない), 25.8','v=20','A10')
case('A12','呼ぶ側だけで確かめた添字を関数の中で使う','''fn peek(s: span<read,u8>, i: usize) -> u8 {
    let e = element(s, i);
    read(e)
}
'''+main('''let a = Array<u8,4>{u8(4), u8(9), u8(6), u8(8)};
let i = usize(2);
let v = loan_read(a) { |r|
    let s = array_span(r);
    if (i < len(s)) {
        peek(s, i)
    } else {
        u8(255)
    }
};
assert(v == u8(6));'''),'reject','25.11(追加文: 本体は実引数の長さを仮定しない), 25.6','拒否位置: peek の element(s, i)','A13')
case('A13','A12の確認を関数の中へ移す','''fn peek(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) {
        let e = element(s, i);
        read(e)
    } else {
        u8(255)
    }
}
'''+main('''let a = Array<u8,4>{u8(4), u8(9), u8(6), u8(8)};
let v = loan_read(a) { |r|
    let s = array_span(r);
    peek(s, usize(2))
};
let out = loan_read(a) { |r|
    let s = array_span(r);
    peek(s, usize(4))
};
assert(v == u8(6));
assert(out == u8(255));'''),'accept','25.11(追加文), 25.6','v=6, out=255','A12')
case('A14','長さ0: 空の配列／終端のsubspan',SUM+main('''let none = Array<m32,0>{};
let a = Array<m32,3>{m32(3), m32(5), m32(7)};
let x = loan_read(none) { |r|
    let s = array_span(r);
    total(s)
};
let y = loan_read(a) { |r|
    let s = array_span(r);
    let t = subspan(s, usize(3), usize(0));
    total(t)
};
assert(x == m32(0));
assert(y == m32(0));'''),'accept','25.4, 25.7, 25.11(追加文)','x=0, y=0','A02,A04')
case('A15','Noneと長さ0のSomeの区別','''fn kind(o: Option<span<read,u8>>) -> u8 {
    match o {
        None => { u8(0) },
        Some(s) => {
            if (usize(0) < len(s)) {
                let e = element(s, usize(0));
                read(e)
            } else {
                u8(1)
            }
        },
    }
}
'''+main('''let a = Array<u8,2>{u8(42), u8(43)};
let absent = kind(Option<span<read,u8>>::None);
let empty = loan_read(a) { |r|
    let s = array_span(r);
    let t = subspan(s, usize(2), usize(0));
    kind(Option<span<read,u8>>::Some(t))
};
let full = loan_read(a) { |r|
    let s = array_span(r);
    kind(Option<span<read,u8>>::Some(s))
};
assert(absent == u8(0));
assert(empty == u8(1));
assert(full == u8(42));'''),'accept','25.11(追加文), 26.3, 26.12','absent=0, empty=1, full=42','A14')
case('A16','貸出が終わった後に範囲を渡す',SUM+main(M4+'''
let s = loan_read(a) { |ra|
    array_span(ra)
};
let r = total(s);
assert(r == m32(14));'''),'reject','13.8 (loan normal-result), 25.11','拒否位置: loan_read の本体の結果 array_span(ra)','A02')
# ---------------- B
RD='''loan_read(a) { |r|
    let s = array_span(r);
    let e = element(s, k);
    read(e)
}'''
def ind(t,n): return '\n'.join(' '*n+l for l in t.split('\n'))
def G(cond,body,other): return f'if ({cond}) {{\n{ind(body,4)}\n}} else {{\n    u8({other})\n}}'
ARR='let a = Array<u8,8>{u8(10), u8(11), u8(12), u8(13), u8(14), u8(15), u8(16), u8(17)};'
def fn(body,extra=''): return f'fn pick(a: Array<u8,8>, {extra}off: usize, i: usize) -> u8 {{\n{ind(body,4)}\n}}\n'
CALLS=[(3,2,15),(3,4,17),(3,5,254),(8,0,254),(9,0,255)]
def bm(calls):
    o=ARR
    for n,c in enumerate(calls): o+=f"\nlet v{n} = pick(a, {', '.join(x if isinstance(x,str) else f'usize({x})' for x in c[:-1])});"
    for n,c in enumerate(calls): o+=f'\nassert(v{n} == u8({c[-1]}));'
    return main(o)
def vs(calls): return ', '.join(f"pick({','.join(map(str,c[:-1]))})={c[-1]}" for c in calls)
room='let room = usize(8) - off;\n'
use='let k = off + i;\n'+RD
direct=G('off <= usize(8)',room+G('i < room',use,254),255)
case('B01','直接',fn(direct)+bm(CALLS),'accept','5.2, 25.6, 34.7',vs(CALLS),'B06')
ST='struct Window { start: usize, room: usize }\n'
w='let space = usize(8) - off;\nlet w = Window { start: off, room: space };\nlet start = w@start;\nlet room = w@room;\n'
use2='let k = start + i;\n'+RD
case('B02','structに入れて出す',ST+fn(G('off <= usize(8)',w+G('i < room',use2,254),255))+bm(CALLS),'accept','16.4, 17.1, 5.2, 25.6',vs(CALLS),'B01,B07')
def opt(inner): return 'let space = usize(8) - off;\nlet o = Option<usize>::Some(space);\nmatch o {\n    Some(room) => {\n'+ind(inner,8)+'\n    },\n    None => { u8(253) },\n}'
case('B03','Option<usize>のSomeに入れてmatchで出す',fn(G('off <= usize(8)',opt(G('i < room',use,254)),255))+bm(CALLS),'accept','26.3, 26.12, 5.2, 25.6',vs(CALLS),'B01,B08')
j='let room = if (c) { usize(8) - off } else { usize(0) };\n'
C2=[('true',3,2,15),('true',3,5,254),('false',3,0,254),('true',8,0,254),('true',9,0,255)]
case('B04','ifの片腕が0・確認は外側',fn(G('off <= usize(8)',j+G('i < room',use,254),255),'c: bool, ')+bm(C2),'accept','27.3, 27.4, 5.2, 25.6',vs(C2),'B01,B05,B09')
j2='let room = if (off <= usize(8)) { usize(8) - off } else { usize(0) };\n'
C3=CALLS[:-1]+[(9,0,254)]
case('B05','ifの片腕が0・条件そのものがoffの確認',fn(j2+G('i < room',use,254))+bm(C3),'accept','27.3, 27.4, 5.2, 25.6',vs(C3),'B04')
case('B06','B01から off <= 8 を落とす',fn(room+G('i < room',use,254))+bm(CALLS[:4]),'reject','5.2 (8 - off が負になりうる)','拒否位置: usize(8) - off','B01')
case('B07','B02から i < room を落とす',ST+fn(G('off <= usize(8)',w.replace('let room = w@room;\n','')+use2,255))+bm([CALLS[0]]),'reject','5.2 (start + i が表現範囲を越えうる), 25.6 (k < 8 が未証明)','拒否位置: start + i か element(s, k)','B02')
case('B08','B03から i < room を落とす',fn(G('off <= usize(8)',opt(use).replace('Some(room)','Some(_)'),255))+bm([CALLS[0]]),'reject','5.2, 25.6','拒否位置: off + i か element(s, k)','B03')
case('B09','B04から i < room を落とす',fn(G('off <= usize(8)',j+use,255),'c: bool, ')+bm([C2[0]]),'reject','5.2, 25.6','拒否位置: off + i か element(s, k)','B04')
# ---------------- C
def span1(arr,mode,body,name='s'): return f'loan_{mode}({arr}) {{ |r|\n    let {name} = array_span(r);\n    {body}\n}}'
wiki=[ord(c) for c in 'Wikipedia']
import zlib
ad=zlib.adler32(b'Wikipedia'); ad2=zlib.adler32(b'\xff\xff',0xfff0fff0)
def arr(t,v): return f"Array<{t},{len(v)}>{{{', '.join(f'{t}({x})' for x in v)}}}"
case('C01','zlib adler32','''fn adler32(adler: u32, buf: Option<span<read,u8>>) -> u32 {
    match buf {
        None => { u32(1) },
        Some(s) => {
            let low = adler % u32(65536);
            let high = adler / u32(65536);
            loop (i = usize(0), a = low, b = high) {
                let a0 = a % u32(65521);
                let b0 = b % u32(65521);
                if (i < len(s)) {
                    let e = element(s, i);
                    let x = read(e);
                    let a1 = a0 + u32(x);
                    let a2 = a1 % u32(65521);
                    let b1 = b0 + a2;
                    let b2 = b1 % u32(65521);
                    continue(i + usize(1), a2, b2);
                } else {
                    let top = b0 * u32(65536);
                    break top + a0;
                }
            }
        },
    }
}
'''+main(f'''let text = {arr('u8',wiki)};
let ff = Array<u8,2>{{u8(255), u8(255)}};
let first = adler32(u32(0), Option<span<read,u8>>::None);
let whole = loan_read(text) {{ |r|
    let s = array_span(r);
    adler32(u32(1), Option<span<read,u8>>::Some(s))
}};
let split = loan_read(text) {{ |r|
    let s = array_span(r);
    let x = subspan(s, usize(0), usize(4));
    let y = subspan(s, usize(4), usize(5));
    let part = adler32(u32(1), Option<span<read,u8>>::Some(x));
    adler32(part, Option<span<read,u8>>::Some(y))
}};
let same = loan_read(text) {{ |r|
    let s = array_span(r);
    let z = subspan(s, usize(9), usize(0));
    adler32(u32({ad}), Option<span<read,u8>>::Some(z))
}};
let edge = loan_read(ff) {{ |r|
    let s = array_span(r);
    adler32(u32({0xfff0fff0}), Option<span<read,u8>>::Some(s))
}};
assert(first == u32(1));
assert(whole == u32({ad}));
assert(split == u32({ad}));
assert(same == u32({ad}));
assert(edge == u32({ad2}));'''),'accept','25.11(追加文), 5.2, 5.4, 26.12',f'first=1, whole=split=same={ad}, edge={ad2}')
S['C01']['c_contract']='uLong adler32(uLong adler, const Bytef *buf, uInt len): buf==NULLなら初期値1を返す。非NULLで長さ0なら渡したadlerをBASEで正規化した値を返す。'
case('C02','C標準 memcmp','''fn compare(a: span<read,u8>, b: span<read,u8>, n: usize) -> Option<i32> {
    loop (i = usize(0)) {
        if (i < n) {
            if (i < len(a) && i < len(b)) {
                let ea = element(a, i);
                let eb = element(b, i);
                let x = read(ea);
                let y = read(eb);
                if (x == y) {
                    continue(i + usize(1));
                } else {
                    let order = if (x < y) { i32(-1) } else { i32(1) };
                    return Option<i32>::Some(order);
                }
            } else {
                return Option<i32>::None;
            }
        } else {
            break Option<i32>::Some(i32(0));
        }
    }
}
fn code(o: Option<i32>) -> i32 {
    match o {
        Some(v) => { v },
        None => { i32(99) },
    }
}
fn run(p: Array<u8,3>, q: Array<u8,3>, n: usize) -> i32 {
    loan_read(p) { |rp|
        loan_read(q) { |rq|
            let a = array_span(rp);
            let b = array_span(rq);
            code(compare(a, b, n))
        }
    }
}
'''+main('''let p = Array<u8,3>{u8(1), u8(2), u8(200)};
let q = Array<u8,3>{u8(1), u8(2), u8(3)};
let more = run(p, q, usize(3));
let less = run(q, p, usize(3));
let prefix = run(p, q, usize(2));
let zero = run(p, q, usize(0));
let short = run(p, p, usize(4));
assert(more == i32(1));
assert(less == i32(-1));
assert(prefix == i32(0));
assert(zero == i32(0));
assert(short == i32(99));'''),'accept','25.11(追加文), 7.4, 27.9','more=1, less=-1, prefix=0, zero=0, short=99(None)')
S['C02']['c_contract']='int memcmp(const void *a, const void *b, size_t n): NULLは受けない(C17では長さ0でも不可)。長さ0なら0。範囲がnより短いのは契約違反で、この版はNoneを返す。'
case('C03','libsodium sodium_increment','''fn increment(n: span<write,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(n)) {
            let e = element(n, i);
            let x = read(e);
            if (x < u8(255)) {
                store(e, x + u8(1));
                return unit;
            } else {
                store(e, u8(0));
                continue(i + usize(1));
            }
        } else {
            break unit;
        }
    }
}
'''+AT+main('''let a = Array<u8,4>{u8(255), u8(255), u8(7), u8(1)};
let b = Array<u8,4>{u8(255), u8(255), u8(255), u8(255)};
loan_write(a) { |w|
    let s = array_span(w);
    let z = subspan(s, usize(0), usize(0));
    increment(z);
    increment(s)
};
loan_write(b) { |w|
    let s = array_span(w);
    increment(s)
};'''+chk('a',[0,0,8,1])+chk('b',[0]*4)),'accept','25.11(追加文), 17.4, 27.9','a=[0,0,8,1], b=[0,0,0,0]')
S['C03']['c_contract']='void sodium_increment(unsigned char *n, size_t nlen): 結果なし。NULLの扱いは書かれておらず、長さ0では読み書きしない。全桁255なら0へ戻る。'
case('C04','Linux hex2bin','''fn digit(c: u8) -> Option<u8> {
    if (c >= u8(48) && c <= u8(57)) {
        Option<u8>::Some(c - u8(48))
    } else {
        if (c >= u8(65) && c <= u8(70)) {
            Option<u8>::Some(c - u8(55))
        } else {
            if (c >= u8(97) && c <= u8(102)) {
                Option<u8>::Some(c - u8(87))
            } else {
                Option<u8>::None
            }
        }
    }
}
fn hex2bin(dst: span<write,u8>, src: span<read,u8>) -> i32 {
    loop (i = usize(0), j = usize(0)) {
        if (i < len(dst)) {
            if (j < len(src)) {
                let j1 = j + usize(1);
                if (j1 < len(src)) {
                    let eh = element(src, j);
                    let chi = read(eh);
                    let hi = match digit(chi) {
                        Some(v) => { v },
                        None => { return i32(-22); },
                    };
                    let el = element(src, j1);
                    let clo = read(el);
                    let lo = match digit(clo) {
                        Some(v) => { v },
                        None => { return i32(-22); },
                    };
                    let top = u32(hi) * u32(16);
                    let both = top + u32(lo);
                    if (both <= u32(255)) {
                        let to = element(dst, i);
                        store(to, u8(both));
                        continue(i + usize(1), j1 + usize(1));
                    } else {
                        return i32(-22);
                    }
                } else {
                    return i32(-22);
                }
            } else {
                return i32(-22);
            }
        } else {
            break i32(0);
        }
    }
}
'''+AT+main(f'''let a = Array<u8,4>{{u8(1), u8(2), u8(3), u8(4)}};
let good = {arr('u8',[ord(c) for c in '09aFfE'])};
let bad = {arr('u8',[ord(c) for c in '7f4g00'])};
let zero = loan_write(a) {{ |w|
    loan_read(bad) {{ |r|
        let whole = array_span(w);
        let d = subspan(whole, usize(0), usize(0));
        let s = array_span(r);
        hex2bin(d, s)
    }}
}};
let ok = loan_write(a) {{ |w|
    loan_read(good) {{ |r|
        let whole = array_span(w);
        let d = subspan(whole, usize(0), usize(3));
        let s = array_span(r);
        hex2bin(d, s)
    }}
}};
let b = a;
let ng = loan_write(b) {{ |w|
    loan_read(bad) {{ |r|
        let whole = array_span(w);
        let d = subspan(whole, usize(0), usize(3));
        let s = array_span(r);
        hex2bin(d, s)
    }}
}};
assert(zero == i32(0));
assert(ok == i32(0));
assert(ng == i32(-22));'''+chk('a',[9,175,254,4])+chk('b',[127,175,254,4])),'accept','25.11(追加文), 5.2, 5.6, 26.31','zero=0, ok=0, a=[9,175,254,4], ng=-22, b=[127,175,254,4] (誤りより前の1byteは書かれている)')
S['C04']['c_contract']='int hex2bin(u8 *dst, const char *src, size_t count): NULLは受けない。長さ0なら0。16進でない文字で-EINVAL(-22)、それまでに書いたbyteは残る。srcが2*countより短いのは契約違反で、この版は-22。'
case('C05','Opus celt_maxabs16','''fn maxabs(x: span<read,i16>) -> i32 {
    loop (i = usize(0), hi = i16(0), lo = i16(0)) {
        if (i < len(x)) {
            let e = element(x, i);
            let v = read(e);
            let top = if (v > hi) { v } else { hi };
            let bottom = if (v < lo) { v } else { lo };
            continue(i + usize(1), top, bottom);
        } else {
            let up = i32(hi);
            let down = i32(0) - i32(lo);
            let best = if (up > down) { up } else { down };
            break best;
        }
    }
}
'''+main('''let a = Array<i16,4>{i16(5), i16(-32768), i16(32767), i16(0)};
let all = loan_read(a) { |r|
    let s = array_span(r);
    maxabs(s)
};
let one = loan_read(a) { |r|
    let s = array_span(r);
    let t = subspan(s, usize(2), usize(2));
    maxabs(t)
};
let none = loan_read(a) { |r|
    let s = array_span(r);
    let t = subspan(s, usize(4), usize(0));
    maxabs(t)
};
assert(all == i32(32768));
assert(one == i32(32767));
assert(none == i32(0));'''),'accept','25.11(追加文), 5.2, 5.6','all=32768, one=32767, none=0')
S['C05']['c_contract']='opus_val32 celt_maxabs16(const opus_val16 *x, int len) (固定小数点版): 長さ0なら0。NULLの扱いは書かれておらず、長さ0では読まない。'
case('C06','Linux iov_length','''struct Segment { base: m64, count: m64 }
fn iov_length(v: span<read,Segment>) -> m64 {
    loop (i = usize(0), acc = m64(0)) {
        if (i < len(v)) {
            let e = element(v, i);
            let g = read(e);
            let c = g@count;
            continue(i + usize(1), acc + c);
        } else {
            break acc;
        }
    }
}
'''+main('''let v = Array<Segment,3>{Segment { base: m64(4096), count: m64(10) }, Segment { base: m64(0), count: m64(0) }, Segment { base: m64(8192), count: m64(32) }};
let u = Array<Segment,2>{Segment { base: m64(1), count: m64(18446744073709551615) }, Segment { base: m64(2), count: m64(3) }};
let all = loan_read(v) { |r|
    let s = array_span(r);
    iov_length(s)
};
let none = loan_read(v) { |r|
    let s = array_span(r);
    let t = subspan(s, usize(0), usize(0));
    iov_length(t)
};
let wrap = loan_read(u) { |r|
    let s = array_span(r);
    iov_length(s)
};
assert(all == m64(42));
assert(none == m64(0));
assert(wrap == m64(2));'''),'accept','25.11(追加文: 数値だけの積), 5.3, 16.4, 25.2b','all=42, none=0, wrap=2')
S['C06']['c_contract']='size_t iov_length(const struct iovec *iov, unsigned long nr_segs): 長さ0なら0。NULLの扱いは書かれておらず、長さ0では読まない。合計のあふれは検査せず2^64で回る。iov_baseは住所の代わりに数で持つ。'
# ---------------- output
D='first/'
for k,v in S.items(): open(f'{D}src/{k}.nl','w').write(v.pop('src'))
json.dump(S,open(D+'expected.json','w'),ensure_ascii=False,indent=1)
open(D+'harness/P0.nl','w').write(main('let x = u8(3);\nassert(x == u8(3));'))
open(D+'harness/P1.nl','w').write('fn id(x: u8) -> u8 {\n    x\n}\n'+main('let x = id(u8(3));\nassert(x == u8(4));'))
print(len(S),sum(v['expect']=='accept' for v in S.values()),ad,ad2)
