# 悪い例。@@ は悪い操作の行、@~ はその誤りを指してよい別の行（合流や出口）。期待は手で書いた。
from lib import B, BH
def M(call): return 'fn main() -> unit {\n    let r = '+call+';\n}\n'
def MH(call,n='5'): return 'fn main() -> unit {\n    match try_heap_array<u8>(usize('+n+')) {\n        None => { },\n        Some(b) => {\n            let r = '+call+';\n        },\n    }\n}\n'
SENT='sum Sent { Done(usize), Refused(HeapArray<u8>), }\n'
SEND=SENT+'''fn send(d: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) {
        let n = loan_read(d) { |r| len(array_span(r)) };
        release_heap(d);
        Sent::Done(n)
    } else { Sent::Refused(d) }
}
'''
SENDO='''fn send(d: HeapArray<u8>, ready: bool) -> Option<HeapArray<u8>> {
    if (ready) {
        release_heap(d);
        Option<HeapArray<u8>>::None
    } else { Option<HeapArray<u8>>::Some(d) }
}
'''
UNS='''struct Unsent { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Unsent), }
fn send(d: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) {
        release_heap(d);
        Sent::Done(usize(1))
    } else { Sent::Refused(Unsent { data: d, code: i32(11) }) }
}
'''
MB=MH('bad(b, false)')
# ---------------- 持ち主
B('BH01','失敗の腕で、戻った持ち主を片づけない',{
'a':(SEND+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match send(d, ready) {
        Done(n) => { true },
        Refused(h) => { @~
            false
        }, @@
    }
}
''',MB),
'b':(SENDO+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match send(d, ready) {
        None => { true },
        Some(h) => { @~
            false
        }, @@
    }
}
''',MB),
'c':(SEND+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let s = send(d, ready);
    match s {
        Done(n) => { true },
        Refused(h) => { @~
            return false; @@
        },
    }
}
''',MB),
'd':(UNS+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match send(d, ready) {
        Done(n) => { true },
        Refused(u) => { @~
            let Unsent { data, code } = u; @~
            false
        }, @@
    }
}
''',MB)})
B('BH02','持ち主のpayloadを _ で捨てる',{
'a':(SEND+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match send(d, ready) {
        Done(_) => { true },
        Refused(_) => { false }, @@
    }
}
''',MB),
'b':(SENDO+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let s = send(d, ready);
    match s {
        None => { true },
        Some(_) => { false }, @@
    }
}
''',MB),
'c':(UNS+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match send(d, ready) {
        Done(_) => { true },
        Refused(_) => { false }, @@
    }
}
''',MB)})
B('BH03','結果の直和そのものを捨てる',{
'a':(SEND+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    send(d, ready); @@
    true
}
''',MB),
'b':(SENDO+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    send(d, ready); @@
    true
}
''',MB),
'c':(SEND+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let s = send(d, ready); @~
    true
} @@
''',MB),
'd':(SENDO+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let s = send(d, ready); @~
    return true; @@
}
''',MB)})
B('BH04','空のvariantと分かっている直和を捨てる',{
'a':(SENT+'''fn bad(x: u8) -> u8 {
    let s = Sent::Done(usize(1)); @~
    x
} @@
''',M('bad(u8(1))')),
'b':('''fn bad(x: u8) -> u8 {
    let s = Option<HeapArray<u8>>::None; @~
    x
} @@
''',M('bad(u8(1))')),
'c':('''fn bad(x: u8) -> u8 {
    Option<HeapArray<u8>>::None; @@
    x
}
''',M('bad(u8(1))'))})
B('BH05','渡した後の持ち主を解放する（二重解放）',{
'a':(SEND+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match send(d, ready) {
        Done(n) => {
            release_heap(d); @@
            true
        },
        Refused(h) => {
            release_heap(h);
            false
        },
    }
}
''',MB),
'b':(SENDO+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match send(d, ready) {
        None => {
            release_heap(d); @@
            true
        },
        Some(h) => {
            release_heap(h);
            false
        },
    }
}
''',MB),
'c':(SEND+'''fn relay(d: HeapArray<u8>, ready: bool) -> Sent { send(d, ready) }
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let s = relay(d, ready);
    let ok = match s {
        Done(n) => { true },
        Refused(h) => {
            release_heap(h);
            false
        },
    };
    release_heap(d); @@
    ok
}
''',MB)})
B('BH06','直和へ入れた後に、元の名前を使う',{
'a':(SENT+'''fn bad(d: HeapArray<u8>, ready: bool) -> usize {
    let s = Sent::Refused(d);
    let n = loan_read(d) { |r| len(array_span(r)) }; @@
    match s {
        Done(m) => { m },
        Refused(h) => {
            release_heap(h);
            n
        },
    }
}
''',MB),
'b':('''fn bad(d: HeapArray<u8>, ready: bool) -> usize {
    let s = Option<HeapArray<u8>>::Some(d);
    let n = loan_read(d) { |r| len(array_span(r)) }; @@
    match s {
        None => { n },
        Some(h) => {
            release_heap(h);
            n
        },
    }
}
''',MB)})
B('BH07','同じ持ち主を2か所へ入れる',{
'a':('''sum Both { Left(HeapArray<u8>), Right(HeapArray<u8>), }
fn shut(b: Both) -> unit {
    match b {
        Left(x) => { release_heap(x); },
        Right(x) => { release_heap(x); },
    }
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let p = Both::Left(d);
    let q = Both::Right(d); @@
    shut(p);
    shut(q);
    true
}
''',MB),
'b':('''struct Two { left: HeapArray<u8>, right: HeapArray<u8> }
fn wrap(d: HeapArray<u8>) -> Option<Two> {
    Option<Two>::Some(Two { left: d, right: d }) @@
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match wrap(d) {
        None => { false },
        Some(t) => {
            let Two { left, right } = t;
            release_heap(left);
            release_heap(right);
            true
        },
    }
}
''',MB)})
B('BH08','同じ直和を2回分解する',{
'a':(SEND+'''fn end(s: Sent) -> bool {
    match s {
        Done(n) => { true },
        Refused(h) => {
            release_heap(h);
            false
        },
    }
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let s = send(d, ready);
    let a = end(s);
    let b = end(s); @@
    a
}
''',MB),
'b':(SENDO+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let s = send(d, ready);
    let a = match s {
        None => { true },
        Some(h) => {
            release_heap(h);
            false
        },
    };
    match s { @@
        None => { a },
        Some(h) => {
            release_heap(h);
            a
        },
    }
}
''',MB)})
B('BH09','片方の辺だけで消費して合流する',{
'a':(SENT+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let s = Sent::Refused(d);
    if (ready) { @@
        match s { @~
            Done(n) => { },
            Refused(h) => { release_heap(h); },
        };
    } else { };
    true
} @~
''',MB),
'b':(SEND+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    if (ready) { @@
        match send(d, ready) { @~
            Done(n) => { },
            Refused(h) => { release_heap(h); },
        };
    } else { };
    true
} @~
''',MB),
'c':('''sum Way { Go, Stop, }
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let w = if (ready) { Way::Go } else { Way::Stop };
    let o = Option<HeapArray<u8>>::Some(d);
    match w { @@
        Go => {
            match o { @~
                None => { },
                Some(h) => { release_heap(h); },
            };
        },
        Stop => { },
    };
    true
} @~
''',MB)})
B('BH10','早いreturnの辺で、残った持ち主を忘れる',{
'a':('''struct Pair { a: HeapArray<u8>, b: HeapArray<u8> }
fn make(a: HeapArray<u8>, m: usize) -> Option<Pair> {
    let b = match try_heap_array<u8>(m) {
        None => { return Option<Pair>::None; }, @@
        Some(x) => { x },
    };
    Option<Pair>::Some(Pair { a: a, b: b })
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match make(d, usize(3)) {
        None => { false },
        Some(p) => {
            let Pair { a, b } = p;
            release_heap(a);
            release_heap(b);
            true
        },
    }
}
''',MB),
'b':('''sum Made { Neither, Both(Pair), }
struct Pair { a: HeapArray<u8>, b: HeapArray<u8> }
fn make(a: HeapArray<u8>, m: usize) -> Made {
    match try_heap_array<u8>(m) { @~
        None => { Made::Neither }, @@
        Some(b) => { Made::Both(Pair { a: a, b: b }) },
    }
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match make(d, usize(3)) {
        Neither => { false },
        Both(p) => {
            let Pair { a, b } = p;
            release_heap(a);
            release_heap(b);
            true
        },
    }
}
''',MB),
'c':(SEND+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match try_heap_array<u8>(usize(3)) {
        None => {
            release_heap(d);
            false
        },
        Some(e) => {
            let back = match send(d, ready) {
                Done(n) => { return true; }, @@
                Refused(h) => { h },
            };
            release_heap(back);
            release_heap(e);
            false
        },
    }
}
''',MB)})
B('BH11','2つの持ち主の片方だけ解放する',{
'a':('''struct Two { left: HeapArray<u8>, right: HeapArray<u8> }
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match try_heap_array<u8>(usize(2)) {
        None => {
            release_heap(d);
            false
        },
        Some(e) => {
            let o = Option<Two>::Some(Two { left: d, right: e });
            match o {
                None => { false },
                Some(t) => {
                    let Two { left, right } = t; @~
                    release_heap(left);
                    true
                }, @@
            }
        },
    }
}
''',MB),
'b':('''struct Two { left: HeapArray<u8>, right: HeapArray<u8> }
sum Kept { Pairs(Two), Zero, }
fn shut(k: Kept) -> unit {
    match k {
        Zero => { },
        Pairs(t) => {
            let Two { left, right } = t; @~
            release_heap(right);
        }, @@
    }
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match try_heap_array<u8>(usize(2)) {
        None => {
            release_heap(d);
            false
        },
        Some(e) => {
            shut(Kept::Pairs(Two { left: d, right: e }));
            true
        },
    }
}
''',MB)})
B('BH12','貸している間に解放する・移す',{
'a':(SENT+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let s = loan_read(d) { |r|
        Sent::Refused(d) @@
    };
    match s {
        Done(n) => { true },
        Refused(h) => {
            release_heap(h);
            false
        },
    }
}
''',MB),
'b':('''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let s = loan_read(d) { |r|
        Option<HeapArray<u8>>::Some(d) @@
    };
    match s {
        None => { true },
        Some(h) => {
            release_heap(h);
            false
        },
    }
}
''',MB)})
B('BH13','新しい資源の「無い」側で、持ち主を使う',{
'a':('''fn make(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn bad(n: usize) -> bool {
    match make(n) {
        None => {
            release_heap(b); @@
            false
        },
        Some(b) => {
            release_heap(b);
            true
        },
    }
}
''',M('bad(usize(3))')),
'b':('''sum Made { Short(usize), Got(HeapArray<u8>), }
fn make(n: usize) -> Made {
    match try_heap_array<u8>(n) {
        None => { Made::Short(n) },
        Some(b) => { Made::Got(b) },
    }
}
fn bad(n: usize) -> bool {
    match make(n) {
        Short(b) => {
            release_heap(b); @@
            false
        },
        Got(b) => {
            release_heap(b);
            true
        },
    }
}
''',M('bad(usize(3))'))})
B('BH14','腕が足りない',{
'a':(SEND+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match send(d, ready) { @@
        Done(n) => { true },
    }
}
''',MB),
'b':(SENDO+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match send(d, ready) { @@
        None => { true },
    }
}
''',MB)})
B('BH15','要素型の違う持ち主を入れる',{
'a':('''sum Any { Words(HeapArray<u16>), Nothing, }
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let a = Any::Words(d); @@
    match a {
        Nothing => { false },
        Words(w) => {
            release_heap(w);
            true
        },
    }
}
''',MB),
'b':('''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let a = Option<HeapArray<u16>>::Some(d); @@
    match a {
        None => { false },
        Some(w) => {
            release_heap(w);
            true
        },
    }
}
''',MB)})
B('BH16','合流の後、片方の辺でだけ成り立つ長さを使う',{
'a':('''fn bad(small: bool) -> u8 {
    let o = if (small) { try_heap_array<u8>(usize(2)) } else { try_heap_array<u8>(usize(4)) };
    match o {
        None => { u8(0) },
        Some(b) => {
            let v = loan_read(b) { |r|
                let s = array_span(r);
                read(element(s, usize(3))) @@
            };
            release_heap(b);
            v
        },
    }
}
''',M('bad(true)')),
'b':('''sum Box { Empty, Full(HeapArray<u8>), }
fn open_box(n: usize) -> Box {
    match try_heap_array<u8>(n) {
        None => { Box::Empty },
        Some(b) => { Box::Full(b) },
    }
}
fn bad(small: bool) -> u8 {
    let o = if (small) { open_box(usize(2)) } else { open_box(usize(4)) };
    match o {
        Empty => { u8(0) },
        Full(b) => {
            let v = loan_read(b) { |r|
                let s = array_span(r);
                read(element(s, usize(3))) @@
            };
            release_heap(b);
            v
        },
    }
}
''',M('bad(true)'))})
B('BH17','繰返しの中で、外の持ち主を渡す',{
'a':(SEND+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    loop (i = u8(0)) {
        if (i < u8(3)) {
            match send(d, ready) { @~
                Done(n) => { return true; },
                Refused(h) => { release_heap(h); },
            };
            continue(i + u8(1)); @@
        } else { return false; } @~
    }
}
''',MB),
'b':(SENDO+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    loop (i = u8(0)) {
        if (i < u8(3)) {
            match send(d, ready) { @~
                None => { return true; },
                Some(h) => { release_heap(h); },
            };
            continue(i + u8(1)); @@
        } else { return false; } @~
    }
}
''',MB)})
B('BH18','借りた範囲を、直和で外へ出す',{
'a':('''sum Out { View(span<read,u8>), Zero, } @@
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    release_heap(d);
    true
}
''',MB),
'b':('''fn view(s: span<read,u8>) -> Option<span<read,u8>> { @@
    Option<span<read,u8>>::Some(s) @~
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    release_heap(d);
    true
}
''',MB)})
B('BH19','借りるだけの関数の中で、持ち主を解放する',{
'a':('''struct Buf { data: HeapArray<u8>, used: usize }
fn close_it(b: ref<write,Buf>) -> unit {
    release_heap(b@data) @@
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let b = Buf { data: d, used: usize(0) };
    loan_write(b) { |w| close_it(w) };
    let Buf { data, used } = b;
    release_heap(data);
    true
}
''',MB),
'b':('''fn close_it(s: span<write,u8>) -> unit {
    release_heap(s) @@
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    loan_write(d) { |w| close_it(array_span(w)) };
    release_heap(d);
    true
}
''',MB)})
B('BH20','この版で選ばない位置（貸出し・loopの引数）に、持ち主を運ぶ直和を使う',{
'a':(SENT+'''fn bad(d: HeapArray<u8>, ready: bool) -> usize {
    let s = Sent::Refused(d);
    let n = loan_read(s) { |r| @@
        match r { @~
            Done(m) => { read(m) },
            Refused(h) => { len(array_span(h)) }, @~
        }
    };
    match s {
        Done(m) => { m },
        Refused(h) => {
            release_heap(h);
            n
        },
    }
}
''',MB),
'b':('''fn bad(d: HeapArray<u8>, ready: bool) -> usize {
    let s = Option<HeapArray<u8>>::Some(d);
    let n = loan_read(s) { |r| @@
        match r { @~
            None => { usize(0) },
            Some(h) => { len(array_span(h)) }, @~
        }
    };
    match s {
        None => { n },
        Some(h) => {
            release_heap(h);
            n
        },
    }
}
''',MB),
'c':('''fn bad(d: HeapArray<u8>, ready: bool) -> usize {
    loop (s = Option<HeapArray<u8>>::Some(d), i = u8(0)) { @@
        if (i < u8(3)) { continue(s, i + u8(1)); } else { @~
            match s {
                None => { },
                Some(h) => { release_heap(h); },
            };
            return usize(1);
        }
    }
}
''',MB)})

# ---------------- Cを呼ぶ形：事実と権限
CL='unchecked extern(c) fn x_clear(s: span<write,u8>) -> unit;\n'
B('BC01','writeで渡した範囲の、前の値の事実を使う（割る数）',{
'a':(CL+'''fn bad(top: u8) -> u8 {
    let a = Array<u8,2>{u8(5), u8(5)};
    loan_write(a) { |w|
        let s = array_span(w);
        store(element(s, usize(0)), u8(5));
        x_clear(s);
        top / read(element(s, usize(0))) @@
    }
}
''',M('bad(u8(100))')),
'b':(CL+'''fn mid(s: span<write,u8>) -> unit { x_clear(s) }
fn bad(top: u8) -> u8 {
    let a = Array<u8,2>{u8(5), u8(5)};
    loan_write(a) { |w|
        let s = array_span(w);
        store(element(s, usize(0)), u8(5));
        mid(s);
        top / read(element(s, usize(0))) @@
    }
}
''',M('bad(u8(100))')),
'c':(CL+'''fn bad(top: u8) -> u8 {
    let a = Array<u8,2>{u8(5), u8(5)};
    loan_write(a) { |w|
        let s = array_span(w);
        let t = subspan(s, usize(0), usize(1));
        store(element(s, usize(0)), u8(5));
        x_clear(t);
        top / read(element(s, usize(0))) @@
    }
}
''',M('bad(u8(100))')),
'd':(CL+'''fn bad(top: u8) -> u8 {
    let a = Array<u8,2>{u8(5), u8(5)};
    loan_write(a) { |w|
        x_clear(array_span(w));
    };
    let d = loan_read(a) { |r| read(element(array_span(r), usize(0))) };
    top / d @@
}
''',M('bad(u8(100))'))})
B('BC02','refで渡した局所の、前の値の事実を使う',{
'a':('''unchecked extern(c) fn x_set(v: ref<write,i32>) -> unit;
fn bad(top: i32) -> i32 {
    let d = i32(4);
    loan_write(d) { |w| x_set(w) };
    top / d @@
}
''',M('bad(i32(100))')),
'b':('''unchecked extern(c) fn x_set(v: ref<write,i32>) -> unit;
struct Pair { d: i32, e: i32 }
fn bad(top: i32) -> i32 {
    let p = Pair { d: i32(4), e: i32(4) };
    loan_write(p@d) { |w| x_set(w) };
    let d = p@d;
    top / d @@
}
''',M('bad(i32(100))')),
'c':('''unchecked extern(c) fn x_set4(v: ref<write,Array<i32,4>>) -> unit;
fn bad(top: i32) -> i32 {
    let a = Array<i32,4>{i32(4), i32(4), i32(4), i32(4)};
    loan_write(a) { |w| x_set4(w) };
    let d = loan_read(a) { |r| read(element(array_span(r), usize(2))) };
    top / d @@
}
''',M('bad(i32(100))'))})
PK='unchecked extern(c) fn x_pick(n: usize) -> usize;\n'
def ma(c): return 'fn main() -> unit {\n    let a = Array<u8,3>{u8(1), u8(2), u8(3)};\n    let r = loan_write(a) { |w| '+c+' };\n}\n'
MS=ma('bad(array_span(w))')
B('BC03','Cの結果を、確かめずに添字に使う',{
'a':(PK+'''fn bad(s: span<read,u8>) -> u8 {
    read(element(s, x_pick(len(s)))) @@
}
''',MS),
'b':(PK+'''fn bad(s: span<read,u8>) -> u8 {
    let i = x_pick(len(s));
    read(element(s, i)) @@
}
''',MS),
'c':(PK+'''fn choose(n: usize) -> usize { x_pick(n) }
fn bad(s: span<read,u8>) -> u8 {
    let i = choose(len(s));
    return read(element(s, i)); @@
}
''',MS)})
B('BC04','Cの結果の確かめ方が1つずれている',{
'a':(PK+'''fn bad(s: span<read,u8>) -> u8 {
    let i = x_pick(len(s));
    if (i <= len(s)) { read(element(s, i)) } else { u8(0) } @@
}
''',MS),
'b':(PK+'''fn bad(s: span<read,u8>) -> u8 {
    let i = x_pick(len(s));
    if (i > len(s)) { return u8(0); } else { };
    read(element(s, i)) @@
}
''',MS)})
B('BC05','確かめた結果と、使う結果が別の呼出し',{
'a':(PK+'''fn bad(s: span<read,u8>) -> u8 {
    if (x_pick(len(s)) < len(s)) { read(element(s, x_pick(len(s)))) } else { u8(0) } @@
}
''',MS),
'b':(PK+'''fn bad(s: span<read,u8>) -> u8 {
    let i = x_pick(len(s));
    let j = x_pick(len(s));
    if (i < len(s)) { read(element(s, j)) } else { u8(0) } @@
}
''',MS)})
B('BC06','Cが返した個数を、部分範囲の長さに使う',{
'a':('''unchecked extern(c) fn x_read(s: span<write,u8>) -> usize;
unchecked extern(c) fn x_put(s: span<read,u8>) -> unit;
fn bad(s: span<write,u8>) -> unit {
    let n = x_read(s);
    x_put(subspan(s, usize(0), n)) @@
}
''',MS),
'b':('''unchecked extern(c) fn x_read(s: span<write,u8>) -> usize;
unchecked extern(c) fn x_put(s: span<read,u8>) -> unit;
fn take_in(s: span<write,u8>) -> usize { x_read(s) }
fn bad(s: span<write,u8>) -> unit {
    let n = take_in(s);
    let t = subspan(s, usize(0), n); @@
    x_put(t);
}
''',MS)})
B('BC07','Cの結果の算術が、桁あふれしうる',{
'a':('''unchecked extern(c) fn x_level() -> i32;
fn bad(x: i32) -> i32 { x_level() + i32(1) } @@
''',M('bad(i32(1))')),
'b':('''unchecked extern(c) fn x_level() -> i32;
fn bad(x: i32) -> i32 {
    let v = x_level();
    v + i32(1) @@
}
''',M('bad(i32(1))')),
'c':('''unchecked extern(c) fn x_level() -> i32;
fn bad(x: i32) -> u8 {
    let v = x_level();
    u8(v) @@
}
''',M('u16(bad(i32(1)))'))})
SW='unchecked extern(c) fn x_swap(a: ref<write,i32>, b: ref<write,i32>) -> unit;\nunchecked extern(c) fn x_copy(d: span<write,u8>, s: span<read,u8>) -> unit;\n'
B('BC08','重なると分かる2つを渡す',{
'a':(SW+'''fn bad(x: i32) -> i32 {
    let v = x;
    loan_write(v) { |w| x_swap(w, w) }; @@
    v
}
''',M('bad(i32(1))')),
'b':(SW+'''fn bad(x: u8) -> u8 {
    let a = Array<u8,3>{x, x, x};
    loan_write(a) { |w|
        let s = array_span(w);
        x_copy(s, s); @@
    };
    x
}
''',M('bad(u8(1))')),
'd':(SW+'''fn bad(x: u8) -> u8 {
    let a = Array<u8,3>{x, x, x};
    loan_write(a) { |w|
        let s = array_span(w);
        x_copy(subspan(s, usize(0), usize(2)), subspan(s, usize(1), usize(2))); @@
    };
    x
}
''',M('bad(u8(1))')),
'c':('extern(c, struct x_box) type Box;\nunchecked extern(c) fn x_into(a: ref<write,Box>, b: ref<read,Box>) -> i32;\n'+'''fn bad(b: ref<write,Box>) -> i32 {
    x_into(b, b) @@
}
''','fn main() -> unit { unit }\n')})
B('BC09','readで借りた物を、writeの所へ渡す',{
'a':(CL+'''fn bad(s: span<read,u8>) -> unit { x_clear(s) } @@
''',MS),
'b':('''unchecked extern(c) fn x_set(v: ref<write,i32>) -> unit;
fn bad(v: i32) -> unit {
    let d = v;
    loan_read(d) { |r| x_set(r) } @@
}
''',M('bad(i32(1))')),
'c':('''extern(c, struct x_box) type Box;
unchecked extern(c) fn x_reset(b: ref<write,Box>) -> unit;
fn bad(b: ref<read,Box>) -> unit { x_reset(b) } @@
''','fn main() -> unit { unit }\n')})
B('BC10','引数の型・個数が宣言と違う',{
'a':('''unchecked extern(c) fn x_two(a: i32, b: u8) -> i32;
fn bad(a: i32) -> i32 { x_two(a) } @@
''',M('bad(i32(1))')),
'b':('''unchecked extern(c) fn x_two(a: i32, b: u8) -> i32;
fn bad(a: i32) -> i32 { x_two(a, a) } @@
''',M('bad(i32(1))')),
'c':(CL+'''fn bad(v: u16) -> unit {
    let a = Array<u16,2>{v, v};
    loan_write(a) { |w| x_clear(array_span(w)) } @@
}
''',M('bad(u16(1))'))})
B('BC11','持ち主そのものをCへ渡す',{
'a':(CL+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    x_clear(d); @@
    ready
}
''',MB),
'b':(CL+'''fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    loan_write(d) { |w| x_clear(w) }; @@
    release_heap(d);
    ready
}
''',MB)})
TY='extern(c, struct x_box) type Box;\nunchecked extern(c) fn x_get(b: ref<read,Box>) -> i32;\n'
E='fn main() -> unit { unit }\n'
B('BC12','中を見ない型の中を見る・貸す・置き換える',{
'a':(TY+'fn bad(b: ref<read,Box>) -> i32 {\n    let v = read(b); @@\n    i32(0)\n}\n',E),
'b':(TY+'fn bad(a: ref<write,Box>, b: ref<write,Box>) -> i32 {\n    swap(a, b); @@\n    i32(0)\n}\n',E),
'c':(TY+'fn bad(b: ref<read,Box>) -> i32 {\n    read(b@v) @@\n}\n',E),
'd':(TY+'fn bad(b: ref<read,Box>) -> i32 {\n    let p = ptr_from_ref(b); @@\n    i32(0)\n}\n',E)})
B('BC13','中を見ない型を、refの仮引数でない所に使う',{
'a':(TY+'fn bad(b: Box) -> i32 { i32(0) } @@\n',E),
'b':(TY+'fn bad(b: ref<read,Box>) -> Box { b } @@\n',E),
'c':(TY+'struct Holder { b: Box, n: i32 } @@\n',E),
'd':(TY+'fn bad(b: Option<Box>) -> i32 { i32(0) } @@\n',E),
'e':(TY+'unchecked extern(c) fn x_all(b: span<read,Box>) -> i32; @@\n',E)})
B('BC14','名前の違うCの型を取り違える',{
'a':('''extern(c, struct x_box) type Box;
extern(c, struct x_cup) type Cup;
unchecked extern(c) fn x_get(b: ref<read,Box>) -> i32;
fn bad(c: ref<read,Cup>) -> i32 { x_get(c) } @@
''',E),
'b':('''extern(c, struct x_box) type Box;
extern(c, struct x_box) type Same;
fn look(b: ref<read,Box>) -> i32 { i32(1) }
fn bad(c: ref<read,Same>) -> i32 { look(c) } @@
''',E)})
B('BC15','assertの条件に、Cの関数の呼出しを書く',{
'a':(PK+'''fn bad(s: span<read,u8>) -> u8 {
    assert(x_pick(len(s)) < len(s)); @@
    u8(0)
}
''',MS),
'b':('''unchecked extern(c) fn x_ready() -> bool;
fn bad(x: u8) -> u8 {
    assert(x_ready()); @@
    x
}
''',M('bad(u8(1))'))})
B('BC16','unitの結果を値に使う',{
'a':(CL+'''fn bad(s: span<write,u8>) -> u8 {
    x_clear(s) @@
} @~
''',MS),
'b':(CL+'''fn bad(s: span<write,u8>) -> u8 {
    let r = x_clear(s);
    r @@
} @~
''',MS)})

# ---------------- 宣言の形
def D(k,t,lines): B(k,t,{chr(97+i):(l+' @@\n','fn main() -> unit { unit }\n') for i,l in enumerate(lines)})
D('BD01','uncheckedの無い宣言・本体のある宣言・genericの宣言',[
'extern(c) fn x_f(v: i32) -> i32;',
'unchecked extern(c) fn x_f(v: i32) -> i32 { v }',
'unchecked extern(c) fn x_f<T>(v: i32) -> i32;'])
D('BD02','export(c)との併用・nonnullやcstrの印',[
'export(c) unchecked extern(c) fn x_f(v: i32) -> i32;',
'unchecked extern(c) fn x_f(nonnull v: ref<read,i32>) -> i32;',
'unchecked extern(c) fn x_f(cstr v: span<read,u8>) -> i32;'])
D('BD03','表に無い仮引数の型',[
'unchecked extern(c) fn x_f(v: HeapArray<u8>) -> i32;',
'unchecked extern(c) fn x_f(v: Array<u8,4>) -> i32;',
'unchecked extern(c) fn x_f(v: Option<i32>) -> i32;',
'unchecked extern(c) fn x_f(v: ptr<i32>) -> i32;',
'unchecked extern(c) fn x_f(v: Option<ref<read,i32>>) -> i32;'])
D('BD04','表に無い結果の型',[
'unchecked extern(c) fn x_f(v: i32) -> HeapArray<u8>;',
'unchecked extern(c) fn x_f(v: i32) -> Option<HeapArray<u8>>;',
'unchecked extern(c) fn x_f(v: ref<read,i32>) -> ref<read,i32>;',
'unchecked extern(c) fn x_f(v: i32) -> ptr<i32>;'])
D('BD05','積を渡す・積の範囲を渡す',[
'struct P { a: i32 }\nunchecked extern(c) fn x_f(v: ref<read,P>) -> i32;',
'struct P { a: i32 }\nunchecked extern(c) fn x_f(v: span<read,P>) -> i32;'])
D('BD06','Cの側の綴りに使えない名前',[
'unchecked extern(c, main) fn x_f(v: i32) -> i32;',
'unchecked extern(c, nl_f) fn x_f(v: i32) -> i32;',
'unchecked extern(c, while) fn x_f(v: i32) -> i32;',
'unchecked extern(c, constexpr) fn x_f(v: i32) -> i32;',
'unchecked extern(c, typeof) fn x_f(v: i32) -> i32;'])
D('BD07','綴りが、Cの識別子1つでない',[
'unchecked extern(c, struct f) fn x_f(v: i32) -> i32;',
'unchecked extern(c, x_f(1)) fn x_f(v: i32) -> i32;',
'extern(c, unsigned int) type Num;',
'extern(c, struct int) type Num;'])
D('BD08','同じ名前の二度の導入',[
'fn x_f(v: i32) -> i32 { v } @~\nunchecked extern(c) fn x_f(v: i32) -> i32;',
'unchecked extern(c, a_f) fn x_f(v: i32) -> i32; @~\nunchecked extern(c, b_f) fn x_f(v: i32) -> i32;',
'struct Box { a: i32 } @~\nextern(c, struct x_box) type Box;'])
B('BD09','同じunitのexport(c)の名前を、Cの側の綴りにする',{
'a':('export(c) fn go(v: i32) -> i32 { v } @~\nunchecked extern(c, go) fn again(v: i32) -> i32; @@\n',E),
'b':('unchecked extern(c, go) fn again(v: i32) -> i32; @@\nexport(c) fn go(v: i32) -> i32 { again(v) } @~\n',E)})
D('BD10','宣言していない型・typeに付けたunchecked・空の綴り',[
'unchecked extern(c) fn x_f(v: ref<read,Nope>) -> i32;',
'unchecked extern(c) type T;',
'unchecked extern(c, ) fn x_f(v: i32) -> i32;'])

# ---------------- 合わせた物
FL='unchecked extern(c) fn x_fill(s: span<write,u8>, k: u8) -> i32;\n'
B('BM01','Cに貸して失敗したら、持ち主を忘れて返す',{
'a':(FL+'''fn load(d: HeapArray<u8>, k: u8) -> Option<HeapArray<u8>> {
    let code = loan_write(d) { |w| x_fill(array_span(w), k) };
    if (code != i32(0)) { return Option<HeapArray<u8>>::None; } else { }; @@
    Option<HeapArray<u8>>::Some(d)
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match load(d, u8(1)) {
        None => { false },
        Some(h) => {
            release_heap(h);
            true
        },
    }
}
''',MB),
'b':(FL+'''sum Filled { Full(HeapArray<u8>), Bad(i32), }
fn load(d: HeapArray<u8>, k: u8) -> Filled {
    let code = loan_write(d) { |w| x_fill(array_span(w), k) };
    if (code == i32(0)) { Filled::Full(d) } else { Filled::Bad(code) } @@
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match load(d, u8(1)) {
        Bad(c) => { false },
        Full(h) => {
            release_heap(h);
            true
        },
    }
}
''',MB)})
B('BM02','取り出した持ち主を、Cに貸している間に返す・解放する',{
'a':(FL+'''fn bad(d: HeapArray<u8>, ready: bool) -> i32 {
    let o = Option<HeapArray<u8>>::Some(d);
    match o {
        None => { i32(0) },
        Some(b) => {
            loan_write(b) { |w|
                let s = array_span(w);
                release_heap(b); @@
                x_fill(s, u8(1))
            }
        },
    }
}
''',MB),
'b':(FL+'''sum Held { Zero, Bytes(HeapArray<u8>), }
fn bad(d: HeapArray<u8>, ready: bool) -> i32 {
    let o = Held::Bytes(d);
    match o {
        Zero => { i32(0) },
        Bytes(b) => {
            loan_write(b) { |w|
                let s = array_span(w);
                release_heap(b); @@
                x_fill(s, u8(1))
            }
        },
    }
}
''',MB)})
B('BM03','解放した後でCに貸す',{
'a':(FL+'''fn bad(d: HeapArray<u8>, ready: bool) -> i32 {
    match Option<HeapArray<u8>>::Some(d) {
        None => { i32(0) },
        Some(b) => {
            release_heap(b);
            loan_write(b) { |w| x_fill(array_span(w), u8(1)) } @@
        },
    }
}
''',MB),
'b':(FL+'''sum Held { Zero, Bytes(HeapArray<u8>), }
fn drop_it(h: Held) -> unit {
    match h {
        Zero => { },
        Bytes(b) => { release_heap(b); },
    }
}
fn bad(d: HeapArray<u8>, ready: bool) -> i32 {
    drop_it(Held::Bytes(d));
    loan_write(d) { |w| x_fill(array_span(w), u8(1)) } @@
}
''',MB)})
B('BM04','取り出した持ち主に入れた値の事実を、Cに貸した後も使う',{
'a':(FL+'''fn bad(d: HeapArray<u8>, ready: bool) -> u8 {
    match Option<HeapArray<u8>>::Some(d) {
        None => { u8(0) },
        Some(b) => {
            let q = loan_write(b) { |w|
                let s = array_span(w);
                if (usize(0) < len(s)) {
                    store(element(s, usize(0)), u8(4));
                    x_fill(s, u8(0));
                    u8(100) / read(element(s, usize(0))) @@
                } else { u8(1) }
            };
            release_heap(b);
            q
        },
    }
}
''',MB),
'b':(FL+'''sum Held { Zero, Bytes(HeapArray<u8>), }
fn bad(d: HeapArray<u8>, ready: bool) -> u8 {
    let h = Held::Bytes(d);
    match h {
        Zero => { u8(0) },
        Bytes(b) => {
            let q = loan_write(b) { |w|
                let s = array_span(w);
                if (usize(0) < len(s)) {
                    store(element(s, usize(0)), u8(4));
                    x_fill(s, u8(0));
                    u8(100) / read(element(s, usize(0))) @@
                } else { u8(1) }
            };
            release_heap(b);
            q
        },
    }
}
''',MB)})
B('BM05','Cが返した個数を信じて、取り出した持ち主を読む',{
'a':('''unchecked extern(c) fn x_read(s: span<write,u8>) -> usize;
fn bad(d: HeapArray<u8>, ready: bool) -> u8 {
    match Option<HeapArray<u8>>::Some(d) {
        None => { u8(0) },
        Some(b) => {
            let v = loan_write(b) { |w|
                let s = array_span(w);
                let n = x_read(s);
                if (n > usize(0)) { read(element(s, n - usize(1))) } else { u8(0) } @@
            };
            release_heap(b);
            v
        },
    }
}
''',MB),
'b':('''unchecked extern(c) fn x_read(s: span<write,u8>) -> usize;
struct Buf { data: HeapArray<u8>, used: usize }
sum Got { Full(Buf), Zero, }
fn load(d: HeapArray<u8>) -> Got {
    let n = loan_write(d) { |w| x_read(array_span(w)) };
    Got::Full(Buf { data: d, used: n })
}
fn bad(d: HeapArray<u8>, ready: bool) -> u8 {
    match load(d) {
        Zero => { u8(0) },
        Full(b) => {
            let n = b@used;
            let v = loan_read(b) { |r|
                let s = array_span(r@data);
                if (n > usize(0)) { read(element(s, n - usize(1))) } else { u8(0) } @@
            };
            let Buf { data, used } = b;
            release_heap(data);
            v
        },
    }
}
''',MB)})

# ---------------- ヘッダとの食い違い：Cのコンパイルで止まるはず
INC='#include <stdbool.h>\n#include <stddef.h>\n#include <stdint.h>\n'
SP='unchecked extern(c) fn x_f(s: span<read,u8>) -> i32;\nexport(c) fn go(nonnull s: span<read,u8>) -> i32 { x_f(s) }\n'
WP='unchecked extern(c) fn x_f(v: ref<read,i32>) -> i32;\nexport(c) fn go(nonnull v: ref<read,i32>) -> i32 { x_f(v) }\n'
VP='unchecked extern(c) fn x_f(v: i64) -> i32;\nexport(c) fn go(v: i64) -> i32 { x_f(v) }\n'
UP='unchecked extern(c) fn x_f(v: i64) -> unit;\nexport(c) fn go(v: i64) -> unit { x_f(v) }\n'
BH('BX01','引数の個数が違う',{'a':(SP,'int32_t x_f(const uint8_t *s);'),'b':(SP,'int32_t x_f(const uint8_t *s, size_t n, int32_t f);')})
BH('BX02','Cの側でconstでない',{'a':(SP,'int32_t x_f(uint8_t *s, size_t n);'),'b':(WP,'int32_t x_f(int32_t *v);')})
BH('BX03','指す先の型が違う',{'a':(SP,'int32_t x_f(const uint16_t *s, size_t n);'),'b':(WP,'int32_t x_f(const uint32_t *v);'),'c':(WP,'int32_t x_f(const int64_t *v);')})
BH('BX04','値が変わりうる整数の変換（引数）',{'a':(VP,'int32_t x_f(int32_t v);'),'b':(VP,'int32_t x_f(uint64_t v);'),'c':(SP,'int32_t x_f(const uint8_t *s, int32_t n);')})
BH('BX05','値が変わりうる整数の変換（結果）',{'a':(VP,'int64_t x_f(int64_t v);'),'b':(VP,'uint32_t x_f(int64_t v);')})
BH('BX06','unitと宣言した関数が値を返す・逆',{'a':(UP,'int32_t x_f(int64_t v);'),'b':(VP,'void x_f(int64_t v);')})
BH('BX07','仮引数の型を書いていない宣言・宣言が無い',{'a':(VP,'int32_t x_f();'),'b':(VP,'int32_t x_other(int64_t v);')})
BH('BX08','ヘッダを指定しない（作る操作が断る）',{'a':(SP,None),'b':(VP,None)})
