# 正しい例：失敗した後の持ち主。期待は手で書いた。
from lib import G
SUM='''fn sum8(s: span<read,u8>) -> u32 {
    loop (i = usize(0), acc = u32(0)) {
        if (i < len(s)) {
            let x = u32(read(element(s, i)));
            if (acc < u32(4000000000)) { continue(i + usize(1), acc + x); } else { return acc; }
        } else { return acc; }
    }
}
'''
FILL='''fn fill(s: span<write,u8>, k: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) { store(element(s, i), k); continue(i + usize(1)); } else { return unit; }
    }
}
'''
SIZE='''fn size_of(d: HeapArray<u8>) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    release_heap(d);
    n
}
'''
TAG='''fn tag(n: usize) -> usize {
    if (n < usize(1000)) { n + usize(1000) } else { n }
}
'''
# ---- H01 いつも消費する
EAT='''fn eat(d: HeapArray<u8>) -> u32 {
    let t = loan_read(d) { |r| sum8(array_span(r)) };
    release_heap(d);
    t
}
'''
def go1(body): return '''export(c) fn go(n: usize, k: u8) -> u32 {
    match try_heap_array<u8>(n) {
        None => { u32(4294967295) },
        Some(d) => {
            loan_write(d) { |w| fill(array_span(w), k) };
            '''+body+'''
        },
    }
}
'''
G('H01','いつも消費する：直接・間の関数・早いreturn・Option・直和・積',{
'a':SUM+FILL+EAT+go1('eat(d)'),
'b':SUM+FILL+EAT+'fn mid(d: HeapArray<u8>) -> u32 {\n    let e = d;\n    eat(e)\n}\n'+go1('mid(d)'),
'c':SUM+FILL+EAT+go1('return eat(d);'),
'd':SUM+FILL+'''fn eat_opt(o: Option<HeapArray<u8>>) -> u32 {
    match o {
        None => { u32(0) },
        Some(d) => {
            let t = loan_read(d) { |r| sum8(array_span(r)) };
            release_heap(d);
            t
        },
    }
}
'''+go1('eat_opt(Option<HeapArray<u8>>::Some(d))'),
'e':SUM+FILL+EAT+'''sum Job { Idle, Work(HeapArray<u8>), }
fn eat_job(j: Job) -> u32 {
    match j {
        Work(d) => { eat(d) },
        Idle => { u32(0) },
    }
}
'''+go1('let j = Job::Work(d);\n            eat_job(j)'),
'f':SUM+FILL+'''struct Pack { data: HeapArray<u8>, seq: u16 }
fn eat_pack(p: Pack) -> u32 {
    let Pack { data, seq } = p;
    let t = loan_read(data) { |r| sum8(array_span(r)) };
    release_heap(data);
    t
}
'''+go1('eat_pack(Pack { data: d, seq: u16(3) })'),
},'''
T(go(5,7),35); C(1,1);
T(go(300,255),76500); C(1,1);
T(go(0,7),0); C(0,0);
F(1); T(go(5,7),4294967295u); C(0,0);
''')
# ---- H02-05 成功した時だけ消費する
SUMT='sum Sent { Done(usize), Refused(HeapArray<u8>), }\n'
SEND='''fn send(d: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) {
        let n = loan_read(d) { |r| len(array_span(r)) };
        release_heap(d);
        Sent::Done(n)
    } else {
        Sent::Refused(d)
    }
}
'''
SETTLE='''fn settle(d: HeapArray<u8>, ready: bool) -> usize {
    match send(d, ready) {
        Done(n) => { n },
        Refused(h) => { tag(size_of(h)) },
    }
}
'''
GO2='''export(c) fn go(n: usize, ready: bool) -> usize {
    match try_heap_array<u8>(n) {
        None => { usize(7777) },
        Some(d) => { settle(d, ready) },
    }
}
'''
D2='''
T(go(5,true),5); C(1,1);
T(go(5,false),1005); C(1,1);
F(1); T(go(5,true),7777); C(0,0);
T(go(0,false),1000); C(0,0);
T(go(0,true),0); C(0,0);
'''
P2=SIZE+TAG+SUMT
G('H02','成功した時だけ消費する：普通の終わりと早いreturn',{
'a':P2+SEND+SETTLE+GO2,
'b':P2+'''fn send(d: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) { } else { return Sent::Refused(d); };
    let n = loan_read(d) { |r| len(array_span(r)) };
    release_heap(d);
    Sent::Done(n)
}
'''+SETTLE+GO2,
'c':P2+'''fn send(d: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) {
        let n = size_of(d);
        return Sent::Done(n);
    } else {
        return Sent::Refused(d);
    }
}
'''+SETTLE+GO2,
'd':P2+SEND+'''fn settle(d: HeapArray<u8>, ready: bool) -> usize {
    let back = match send(d, ready) {
        Done(n) => { return n; },
        Refused(h) => { h },
    };
    tag(size_of(back))
}
'''+GO2,
},D2)
G('H03','成功した時だけ消費する：その場の分解と、変数の経由',{
'a':P2+SEND+SETTLE+GO2,
'b':P2+SEND+'''fn settle(d: HeapArray<u8>, ready: bool) -> usize {
    let res = send(d, ready);
    match res {
        Done(n) => { n },
        Refused(h) => { tag(size_of(h)) },
    }
}
'''+GO2,
'c':P2+SEND+'''fn settle(d: HeapArray<u8>, ready: bool) -> usize {
    let first = send(d, ready);
    let second = first;
    let out = match second {
        Refused(h) => {
            let again = h;
            tag(size_of(again))
        },
        Done(n) => { n },
    };
    out
}
'''+GO2,
},D2)
G('H04','成功した時だけ消費する：直接と、間の関数',{
'a':P2+SEND+SETTLE+GO2,
'b':P2+SEND+'''fn relay(d: HeapArray<u8>, ready: bool) -> Sent {
    send(d, ready)
}
'''+SETTLE.replace('send(','relay(')+GO2,
'c':P2+SEND+'''fn relay(d: HeapArray<u8>, ready: bool) -> Sent {
    match send(d, ready) {
        Done(n) => { Sent::Done(n) },
        Refused(h) => { Sent::Refused(h) },
    }
}
'''+SETTLE.replace('send(','relay(')+GO2,
'd':P2+SEND+'''fn finish(s: Sent) -> usize {
    match s {
        Done(n) => { n },
        Refused(h) => { tag(size_of(h)) },
    }
}
fn settle(d: HeapArray<u8>, ready: bool) -> usize {
    finish(send(d, ready))
}
'''+GO2,
},D2)
G('H05','成功した時だけ消費する：Option・利用者の直和・積を運ぶ直和',{
'a':P2+SEND+SETTLE+GO2,
'b':SIZE+TAG+'''fn send(d: HeapArray<u8>, ready: bool) -> Option<HeapArray<u8>> {
    if (ready) {
        release_heap(d);
        Option<HeapArray<u8>>::None
    } else {
        Option<HeapArray<u8>>::Some(d)
    }
}
fn settle(d: HeapArray<u8>, ready: bool) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    match send(d, ready) {
        None => { n },
        Some(h) => { tag(size_of(h)) },
    }
}
'''+GO2,
'c':SIZE+TAG+'''struct Unsent { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Unsent), }
fn send(d: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) {
        Sent::Done(size_of(d))
    } else {
        Sent::Refused(Unsent { data: d, code: i32(11) })
    }
}
fn settle(d: HeapArray<u8>, ready: bool) -> usize {
    match send(d, ready) {
        Done(n) => { n },
        Refused(u) => {
            let Unsent { data, code } = u;
            let m = size_of(data);
            if (code == i32(11)) { tag(m) } else { usize(5) }
        },
    }
}
'''+GO2,
'd':SIZE+TAG+'''struct Unsent { data: HeapArray<u8>, code: i32 }
fn send(d: HeapArray<u8>, ready: bool) -> Option<Unsent> {
    if (ready) {
        release_heap(d);
        return Option<Unsent>::None;
    } else { };
    Option<Unsent>::Some(Unsent { code: i32(11), data: d })
}
fn settle(d: HeapArray<u8>, ready: bool) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    match send(d, ready) {
        None => { n },
        Some(u) => {
            let Unsent { data: back, code } = u;
            tag(size_of(back))
        },
    }
}
'''+GO2,
},D2)
# ---- H06 新しい資源を返す
G('H06','新しい資源を返す：Option・直和・積・間の関数・早いreturn',{
'a':SUM+FILL+EAT+'''fn make(n: usize, k: u8) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(n) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            loan_write(d) { |w| fill(array_span(w), k) };
            Option<HeapArray<u8>>::Some(d)
        },
    }
}
export(c) fn go(n: usize, k: u8) -> u32 {
    match make(n, k) {
        None => { u32(4294967295) },
        Some(d) => { eat(d) },
    }
}
''',
'b':SUM+FILL+EAT+'''sum Made { Got(HeapArray<u8>), Short(u32), }
fn make(n: usize, k: u8) -> Made {
    match try_heap_array<u8>(n) {
        None => { Made::Short(u32(4294967295)) },
        Some(d) => {
            loan_write(d) { |w| fill(array_span(w), k) };
            Made::Got(d)
        },
    }
}
export(c) fn go(n: usize, k: u8) -> u32 {
    match make(n, k) {
        Got(d) => { eat(d) },
        Short(code) => { code },
    }
}
''',
'c':SUM+FILL+EAT+'''struct Buf { data: HeapArray<u8>, used: usize }
fn make(n: usize, k: u8) -> Option<Buf> {
    let d = match try_heap_array<u8>(n) {
        None => { return Option<Buf>::None; },
        Some(got) => { got },
    };
    loan_write(d) { |w| fill(array_span(w), k) };
    Option<Buf>::Some(Buf { data: d, used: n })
}
fn relay(n: usize, k: u8) -> Option<Buf> {
    let b = make(n, k);
    b
}
export(c) fn go(n: usize, k: u8) -> u32 {
    match relay(n, k) {
        None => { u32(4294967295) },
        Some(b) => {
            let Buf { data, used } = b;
            eat(data)
        },
    }
}
''',
'd':SUM+FILL+EAT+'''sum Made { Short, Got(HeapArray<u8>), }
fn make(n: usize, k: u8) -> Made {
    let d = match try_heap_array<u8>(n) {
        None => { return Made::Short; },
        Some(got) => { got },
    };
    loan_write(d) { |w| fill(array_span(w), k) };
    return Made::Got(d);
}
export(c) fn go(n: usize, k: u8) -> u32 {
    let m = make(n, k);
    let d = match m {
        Short => { return u32(4294967295); },
        Got(x) => { x },
    };
    eat(d)
}
''',
},'''
T(go(5,7),35); C(1,1);
T(go(0,9),0); C(0,0);
F(1); T(go(5,7),4294967295u); C(0,0);
''')
# ---- H07 2つ目の確保が失敗
PAIR='struct Pair { a: HeapArray<u8>, b: HeapArray<u16> }\n'
END7='''fn weigh(p: Pair) -> usize {
    let Pair { a, b } = p;
    let x = loan_read(a) { |r| len(array_span(r)) };
    let y = loan_read(b) { |r| len(array_span(r)) };
    release_heap(b);
    release_heap(a);
    if (x < usize(1000)) {
        if (y < usize(1000)) {
            let k = x * usize(1000);
            k + y
        } else { usize(1) }
    } else { usize(2) }
}
'''
GO7='''export(c) fn go(n: usize, m: usize) -> usize {
    match make(n, m) {
        None => { usize(7777777) },
        Some(p) => { weigh(p) },
    }
}
'''
G('H07','2つ目の確保が失敗した時に1つ目を片づける：入れ子・早いreturn・直和',{
'a':PAIR+END7+'''fn make(n: usize, m: usize) -> Option<Pair> {
    match try_heap_array<u8>(n) {
        None => { Option<Pair>::None },
        Some(a) => {
            match try_heap_array<u16>(m) {
                None => {
                    release_heap(a);
                    Option<Pair>::None
                },
                Some(b) => { Option<Pair>::Some(Pair { a: a, b: b }) },
            }
        },
    }
}
'''+GO7,
'b':PAIR+END7+'''fn make(n: usize, m: usize) -> Option<Pair> {
    let a = match try_heap_array<u8>(n) {
        None => { return Option<Pair>::None; },
        Some(x) => { x },
    };
    let b = match try_heap_array<u16>(m) {
        None => {
            release_heap(a);
            return Option<Pair>::None;
        },
        Some(x) => { x },
    };
    Option<Pair>::Some(Pair { a: a, b: b })
}
'''+GO7,
'c':PAIR+END7+'''sum Made { Neither, Both(Pair), }
fn add(a: HeapArray<u8>, m: usize) -> Made {
    match try_heap_array<u16>(m) {
        Some(b) => { return Made::Both(Pair { b: b, a: a }); },
        None => { release_heap(a); },
    };
    Made::Neither
}
fn make(n: usize, m: usize) -> Made {
    match try_heap_array<u8>(n) {
        None => { Made::Neither },
        Some(a) => { add(a, m) },
    }
}
export(c) fn go(n: usize, m: usize) -> usize {
    match make(n, m) {
        Neither => { usize(7777777) },
        Both(p) => { weigh(p) },
    }
}
''',
},'''
T(go(3,4),3004); C(2,2);
F(1); T(go(3,4),7777777); C(0,0);
F(2); T(go(3,4),7777777); C(1,1);
T(go(0,4),4); C(1,1);
T(go(3,SIZE_MAX),7777777); C(1,1);
''')
# ---- H08 借りるだけ
BUF='struct Buf { data: HeapArray<u8>, used: usize }\n'
G('H08','借りるだけ：spanの仮引数・積のref・間の関数。呼んだ側の持ち主が残る',{
'a':SUM+FILL+'''export(c) fn go(n: usize, k: u8) -> u32 {
    match try_heap_array<u8>(n) {
        None => { u32(4294967295) },
        Some(d) => {
            loan_write(d) { |w| fill(array_span(w), k) };
            let t = loan_read(d) { |r| sum8(array_span(r)) };
            release_heap(d);
            t
        },
    }
}
''',
'b':SUM+FILL+BUF+'''fn paint(b: ref<write,Buf>, k: u8) -> unit { fill(array_span(b@data), k) }
fn total(b: ref<read,Buf>) -> u32 { sum8(array_span(b@data)) }
export(c) fn go(n: usize, k: u8) -> u32 {
    match try_heap_array<u8>(n) {
        None => { u32(4294967295) },
        Some(d) => {
            let b = Buf { data: d, used: usize(0) };
            loan_write(b) { |w| paint(w, k) };
            let t = loan_read(b) { |r| total(r) };
            let Buf { data, used } = b;
            release_heap(data);
            t
        },
    }
}
''',
'c':SUM+FILL+'''fn both(s: span<write,u8>, k: u8) -> u32 {
    fill(s, k);
    sum8(s)
}
fn mid(s: span<write,u8>, k: u8) -> u32 { both(s, k) }
export(c) fn go(n: usize, k: u8) -> u32 {
    let o = try_heap_array<u8>(n);
    let d = match o {
        None => { return u32(4294967295); },
        Some(x) => { x },
    };
    let t = loan_write(d) { |w| mid(array_span(w), k) };
    release_heap(d);
    return t;
}
''',
},'''
T(go(5,7),35); C(1,1);
T(go(0,7),0); C(0,0);
F(1); T(go(5,7),4294967295u); C(0,0);
''')
# ---- H09 合流
def j9(body): return SIZE+TAG+'sum Slot { Low(HeapArray<u8>), High(HeapArray<u8>), Gone, }\n'+'''fn close_slot(s: Slot) -> usize {
    match s {
        Low(d) => { size_of(d) },
        High(d) => { tag(size_of(d)) },
        Gone => { usize(7) },
    }
}
'''+body+'''export(c) fn go(n: usize, how: u8) -> usize {
    match try_heap_array<u8>(n) {
        None => { usize(7777) },
        Some(d) => { close_slot(route(d, how)) },
    }
}
'''
G('H09','合流：ifの結果・matchの結果・変数・早いreturnが、通った辺の持ち主を1つ運ぶ',{
'a':j9('''fn route(d: HeapArray<u8>, how: u8) -> Slot {
    if (how == u8(0)) { Slot::Low(d) } else {
        if (how == u8(1)) { Slot::High(d) } else {
            release_heap(d);
            Slot::Gone
        }
    }
}
'''),
'b':j9('''fn route(d: HeapArray<u8>, how: u8) -> Slot {
    let s = if (how == u8(0)) { Slot::Low(d) } else {
        if (how == u8(1)) { Slot::High(d) } else {
            release_heap(d);
            Slot::Gone
        }
    };
    let t = s;
    t
}
'''),
'c':j9('''fn route(d: HeapArray<u8>, how: u8) -> Slot {
    if (how == u8(0)) { return Slot::Low(d); } else { };
    if (how == u8(1)) { return Slot::High(d); } else { };
    release_heap(d);
    return Slot::Gone;
}
'''),
'd':j9('''sum Way { ToLow, ToHigh, Drop, }
fn way(how: u8) -> Way {
    if (how == u8(0)) { Way::ToLow } else {
        if (how == u8(1)) { Way::ToHigh } else { Way::Drop }
    }
}
fn route(d: HeapArray<u8>, how: u8) -> Slot {
    let s = match way(how) {
        ToLow => { Slot::Low(d) },
        ToHigh => { Slot::High(d) },
        Drop => {
            release_heap(d);
            Slot::Gone
        },
    };
    s
}
'''),
},'''
T(go(5,0),5); C(1,1);
T(go(5,1),1005); C(1,1);
T(go(5,2),7); C(1,1);
F(1); T(go(5,1),7777); C(0,0);
''')
# ---- H10 やり直し
SEND10='''sum Sent { Done(usize), Refused(HeapArray<u8>), }
fn send(d: HeapArray<u8>, turn: u8, need: u8) -> Sent {
    if (turn >= need) {
        let n = size_of(d);
        Sent::Done(n)
    } else { Sent::Refused(d) }
}
'''
GO10='''export(c) fn go(n: usize, need: u8) -> usize {
    match try_heap_array<u8>(n) {
        None => { usize(7777) },
        Some(d) => { twice(d, need) },
    }
}
'''
G('H10','失敗で戻った持ち主で、もう一度試す：入れ子・変数・Option',{
'a':SIZE+TAG+SEND10+'''fn twice(d: HeapArray<u8>, need: u8) -> usize {
    match send(d, u8(1), need) {
        Done(n) => { n },
        Refused(back) => {
            match send(back, u8(2), need) {
                Done(n) => { tag(n) },
                Refused(last) => {
                    release_heap(last);
                    usize(9)
                },
            }
        },
    }
}
'''+GO10,
'b':SIZE+TAG+SEND10+'''fn twice(d: HeapArray<u8>, need: u8) -> usize {
    let back = match send(d, u8(1), need) {
        Done(n) => { return n; },
        Refused(h) => { h },
    };
    let last = match send(back, u8(2), need) {
        Done(n) => { return tag(n); },
        Refused(h) => { h },
    };
    release_heap(last);
    usize(9)
}
'''+GO10,
'c':SIZE+TAG+'''fn send(d: HeapArray<u8>, turn: u8, need: u8) -> Option<HeapArray<u8>> {
    if (turn >= need) {
        release_heap(d);
        Option<HeapArray<u8>>::None
    } else { Option<HeapArray<u8>>::Some(d) }
}
fn twice(d: HeapArray<u8>, need: u8) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    let back = match send(d, u8(1), need) {
        None => { return n; },
        Some(h) => { h },
    };
    match send(back, u8(2), need) {
        None => { tag(n) },
        Some(last) => {
            release_heap(last);
            usize(9)
        },
    }
}
'''+GO10,
},'''
T(go(5,1),5); C(1,1);
T(go(5,2),1005); C(1,1);
T(go(5,3),9); C(1,1);
F(1); T(go(5,2),7777); C(0,0);
''')
# ---- H11 要素型の違う持ち主
G('H11','variantごとに要素型の違う持ち主。payloadの無いvariantも消費する',{
'a':'''sum Any { Bytes(HeapArray<u8>), Words(HeapArray<u32>), Nothing, }
fn open_any(n: usize, wide: bool) -> Any {
    if (wide) {
        match try_heap_array<u32>(n) {
            None => { Any::Nothing },
            Some(w) => { Any::Words(w) },
        }
    } else {
        match try_heap_array<u8>(n) {
            None => { Any::Nothing },
            Some(b) => { Any::Bytes(b) },
        }
    }
}
fn close_any(a: Any) -> usize {
    match a {
        Bytes(b) => {
            let n = loan_read(b) { |r| len(array_span(r)) };
            release_heap(b);
            n
        },
        Words(w) => {
            let n = loan_read(w) { |r| len(array_span(r)) };
            release_heap(w);
            if (n < usize(1000)) { n * usize(4) } else { usize(1) }
        },
        Nothing => { usize(7777) },
    }
}
export(c) fn go(n: usize, wide: bool) -> usize {
    let idle = Any::Nothing;
    let z = close_any(idle);
    if (z == usize(7777)) { close_any(open_any(n, wide)) } else { usize(3) }
}
''',
'b':'''sum Any { Bytes(HeapArray<u8>), Words(HeapArray<u32>), Nothing, }
fn open_any(n: usize, wide: bool) -> Any {
    if (wide) {
        let w = match try_heap_array<u32>(n) {
            None => { return Any::Nothing; },
            Some(x) => { x },
        };
        return Any::Words(w);
    } else { };
    let b = match try_heap_array<u8>(n) {
        None => { return Any::Nothing; },
        Some(x) => { x },
    };
    Any::Bytes(b)
}
export(c) fn go(n: usize, wide: bool) -> usize {
    let idle = Any::Nothing;
    match idle {
        Nothing => { },
        Bytes(b) => { release_heap(b); },
        Words(w) => { release_heap(w); },
    };
    let a = open_any(n, wide);
    match a {
        Nothing => { usize(7777) },
        Bytes(b) => {
            let n1 = loan_read(b) { |r| len(array_span(r)) };
            release_heap(b);
            n1
        },
        Words(w) => {
            let n4 = loan_read(w) { |r| len(array_span(r)) };
            release_heap(w);
            if (n4 < usize(1000)) { n4 * usize(4) } else { usize(1) }
        },
    }
}
''',
},'''
T(go(5,false),5); C(1,1);
T(go(5,true),20); C(1,1);
F(1); T(go(5,true),7777); C(0,0);
F(1); T(go(5,false),7777); C(0,0);
''')
# ---- H12 持ち主2つの積を、片方だけ取り替えて返す
G('H12','持ち主2つの積を直和で返し、名前を変えて受け、作り直す',{
'a':SIZE+'''struct Two { left: HeapArray<u8>, right: HeapArray<u8> }
sum Swapped { Yes(Two), No(Two), }
fn flip(t: Two, go_on: bool) -> Swapped {
    if (go_on) {
        let Two { left: a, right: b } = t;
        Swapped::Yes(Two { left: b, right: a })
    } else { Swapped::No(t) }
}
fn score(t: Two) -> usize {
    let Two { left, right } = t;
    let a = size_of(left);
    let b = size_of(right);
    if (a < usize(100)) {
        if (b < usize(100)) {
            let k = a * usize(100);
            k + b
        } else { usize(1) }
    } else { usize(2) }
}
export(c) fn go(n: usize, m: usize, flag: bool) -> usize {
    match try_heap_array<u8>(n) {
        None => { usize(77777) },
        Some(a) => {
            match try_heap_array<u8>(m) {
                None => {
                    release_heap(a);
                    usize(88888)
                },
                Some(b) => {
                    match flip(Two { left: a, right: b }, flag) {
                        Yes(t) => { score(t) },
                        No(t) => { score(t) },
                    }
                },
            }
        },
    }
}
''',
'b':SIZE+'''struct Two { left: HeapArray<u8>, right: HeapArray<u8> }
sum Swapped { Yes(Two), No(Two), }
fn flip(t: Two, go_on: bool) -> Swapped {
    if (go_on) { } else { return Swapped::No(t); };
    let Two { right, left } = t;
    let u = Two { right: left, left: right };
    return Swapped::Yes(u);
}
export(c) fn go(n: usize, m: usize, flag: bool) -> usize {
    let a = match try_heap_array<u8>(n) {
        None => { return usize(77777); },
        Some(x) => { x },
    };
    let b = match try_heap_array<u8>(m) {
        None => {
            release_heap(a);
            return usize(88888);
        },
        Some(x) => { x },
    };
    let s = flip(Two { left: a, right: b }, flag);
    let t = match s {
        Yes(u) => { u },
        No(u) => { u },
    };
    let Two { left, right } = t;
    let p = size_of(left);
    let q = size_of(right);
    if (p < usize(100)) {
        if (q < usize(100)) {
            let k = p * usize(100);
            k + q
        } else { usize(1) }
    } else { usize(2) }
}
''',
},'''
T(go(3,4,false),304); C(2,2);
T(go(3,4,true),403); C(2,2);
F(1); T(go(3,4,true),77777); C(0,0);
F(2); T(go(3,4,true),88888); C(1,1);
''')
# ---- H13 移転は長さと要素の事実を保つ
def g13(mid): return '''sum Box { Empty, Full(HeapArray<u8>), }
export(c) fn go(k: u8) -> u8 {
    match try_heap_array<u8>(usize(4)) {
        None => { u8(255) },
        Some(b) => {
            loan_write(b) { |w|
                let s = array_span(w);
                store(element(s, usize(3)), k);
            };
'''+mid+'''        },
    }
}
'''
RD='''let v = loan_read(c) { |r|
                let s = array_span(r);
                read(element(s, usize(3)))
            };
            release_heap(c);
            v
'''
G('H13','移転の後も長さの事実が残る（§26.26a「事実」）：変数・Option・直和',{
'a':g13('            let c = b;\n            '+RD),
'b':g13('            let o = Option<HeapArray<u8>>::Some(b);\n            let c = match o {\n                None => { return u8(254); },\n                Some(x) => { x },\n            };\n            '+RD),
'c':g13('            let o = Box::Full(b);\n            let c = match o {\n                Empty => { return u8(254); },\n                Full(x) => { x },\n            };\n            '+RD),
},'''
T(go(9),9); C(1,1);
F(1); T(go(9),255); C(0,0);
''')
