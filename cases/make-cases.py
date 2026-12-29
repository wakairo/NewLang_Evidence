from pathlib import Path
from textwrap import dedent
import json

directory=Path('evidence/cases')
oracle={}
def case(name, source, accept, expected, trace=None):
    filename=directory/'owners'/f'{name}.nl'
    filename.write_text('\n'.join(x.rstrip() for x in dedent(source).strip().splitlines())+'\n')
    oracle['owners/'+name]={'language':'accept' if accept else 'reject','expected':expected}
    if trace is not None:
        oracle['owners/'+name]['trace']=trace

ALTERNATIVES = '''
struct Bin { content: HeapArray<u8>, stamp: u8 }
sum Shipment { Old(Bin), New(HeapArray<u8>), Missing, Plain(u8), }
fn route(owned: HeapArray<u8>, limited: bool, no_payload: bool) -> Shipment {
    if (no_payload) {
        release_heap(owned);
        return Shipment::Plain(u8(39));
    } else { unit };
    match try_heap_array<u8>(usize(2)) {
        None => { Shipment::Old(Bin { content: owned, stamp: u8(77) }) },
        Some(fresh) => {
            if (limited) { release_heap(owned); Shipment::New(fresh) }
            else { release_heap(fresh); Shipment::Old(Bin { content: owned, stamp: u8(91) }) }
        },
    }
}
fn through(a: HeapArray<u8>, limited: bool, no_payload: bool) -> Shipment { route(a, limited, no_payload) }
fn check_owner(limited: bool, no_payload: bool) -> unit {
    match try_heap_array<u8>(usize(6)) {
        None => { unit },
        Some(old) => {
            loan_write(old) { |w|
                let s = array_span(w);
                if (usize(0) < len(s)) { store(element(s, usize(0)), u8(53)) }
                else { unit }
            };
            let seen = through(old, limited, no_payload);
            match seen {
                Old(bin) => {
                    let Bin { content, stamp } = bin;
                    loan_read(content) { |q|
                        let s = array_span(q);
                        let n = len(s);
                        assert(n == usize(6));
                        if (usize(0) < n) { let v = read(element(s, usize(0))); assert(v == u8(53)); }
                        else { unit }
                    };
                    assert(!no_payload);
                    if (limited) { assert(stamp == u8(77)) } else { assert(stamp == u8(77) || stamp == u8(91)) };
                    release_heap(content)
                },
                New(content) => {
                    loan_read(content) { |q|
                        let s = array_span(q);
                        let n = len(s);
                        assert(n == usize(2));
                        if (usize(0) < n) { let v = read(element(s, usize(0))); assert(v == u8(0)); }
                        else { unit }
                    };
                    assert(limited && !no_payload);
                    release_heap(content)
                },
                Missing => { assert(false) },
                Plain(tag) => { assert(no_payload && tag == u8(39)) },
            }
        },
    }
}
'''
case('mixed-origins',ALTERNATIVES+'''
fn main() -> unit { check_owner(false, false); check_owner(true, false); check_owner(true, true) }
''',True,'旧領域6/53、新領域2/0、plain 39。試行2失敗時も元ownerを取り出す',
     {'0':'A1 A2 F2 F1 A3 A4 F3 F4 A5 F5',
      '1':'N1 A2 A3 F2 F3 A4 F4',
      '2':'A1 N2 F1 A3 A4 F3 F4 A5 F5',
      '3':'A1 A2 F2 F1 N3 A4 F4',
      '4':'A1 A2 F2 F1 A3 N4 F3 A5 F5',
      '5':'A1 A2 F2 F1 A3 A4 F3 F4 N5'})

LENGTH='''
sum Parcel { Ready(HeapArray<u8>), Empty, }
fn route(original: HeapArray<u8>) -> Parcel {
    match try_heap_array<u8>(usize(2)) {
        None => { release_heap(original); Parcel::Empty },
        Some(new_space) => {
            @OWNER@
        },
    }
}
fn forward(original: HeapArray<u8>) -> Parcel { route(original) }
fn main() -> unit {
    match try_heap_array<u8>(usize(7)) {
        None => { unit },
        Some(x) => {
            let before = loan_read(x) { |q| len(array_span(q)) };
            match forward(x) {
                Ready(r) => {
                    loan_read(r) { |q|
                        let s = array_span(q);
                        if (usize(5) < @BOUND@) {
                            let v = read(element(s, usize(5)));
                            assert(v == u8(0))
                        } else { unit }
                    };
                    release_heap(r)
                },
                Empty => { unit },
            }
        },
    }
}
'''
same='release_heap(new_space); Parcel::Ready(original)'
short='release_heap(original); Parcel::Ready(new_space)'
case('same-owner-old-length',LENGTH.replace('@OWNER@',same).replace('@BOUND@','before'),True,
     '実体で同じownerと確認して旧長7の添字5を使う',
     {'0':'A1 A2 F2 F1','1':'N1','2':'A1 N2 F1'})
case('new-owner-old-length',LENGTH.replace('@OWNER@',short).replace('@BOUND@','before'),False,
     '短い新領域2の添字5に旧長を使えない')
case('new-owner-current-length',LENGTH.replace('@OWNER@',short).replace('@BOUND@','len(s)'),True,
     '現在長2のガードを使い添字5には到達しない。解放は一度',
     {'0':'A1 A2 F1 F2','1':'N1','2':'A1 N2 F1'})
case('discard-known-ownerless-variant','''
    sum Parcel { Ready(HeapArray<u8>), Empty, }
    fn empty() -> Parcel { Parcel::Empty }
    fn forward() -> Parcel { empty() }
    fn main() -> unit { let received = forward(); unit }
''',False,'所有者なしvariantが既知でも型はnon-Discardable')
case('wildcard-owner','''
    sum Parcel { Ready(HeapArray<u8>), Empty, }
    fn allocate() -> Parcel {
        match try_heap_array<u8>(usize(2)) {
            None => { Parcel::Empty },
            Some(data) => { Parcel::Ready(data) },
        }
    }
    fn forward() -> Parcel { allocate() }
    fn main() -> unit {
        match forward() { Ready(_) => { unit }, Empty => { unit }, }
    }
''',False,'owner payloadはwildcardで捨てられない')

EXCHANGE='''
struct Pocket { contents: HeapArray<u8>, tag: u8 }
struct Pair { chosen: Pocket, neighbor: Pocket }
sum Took { Displaced(HeapArray<u8>), Unchanged, }
fn replace_small(dst: ref<write,Pocket>) -> Took {
    match try_heap_array<u8>(usize(2)) {
        None => { Took::Unchanged },
        Some(fresh) => { Took::Displaced(replace(dst@contents, fresh)) },
    }
}
fn via(dst: ref<write,Pocket>, tag_target: ref<write,Pocket>) -> Took {
    store(tag_target@tag, u8(109));
    replace_small(dst)
}
fn handle(r: Took) -> bool {
    match r {
        Displaced(prior) => {
            let n = loan_read(prior) { |p| len(array_span(p)) };
            assert(n == usize(7));
            release_heap(prior);
            true
        },
        Unchanged => { false },
    }
}
'''
PAIR='''
fn work(pair: ref<write,Pair>) -> unit {
    let chosen = pair@chosen;
    let neighbor = pair@neighbor;
    let left_before = len(array_span(chosen@contents));
    let sibling = array_span(neighbor@contents);
    let result = via(chosen, @ACTUAL@);
    let changed = handle(result);
    let n = len(array_span(chosen@contents));
    if (changed) { assert(n == usize(2)) } else { assert(n == usize(7)) };
    assert(len(sibling) == usize(3));
    let mark = read(neighbor@tag);
    assert(mark == u8(109))
}
fn main() -> unit {
    match try_heap_array<u8>(usize(7)) {
        None => { unit },
        Some(a) => {
            match try_heap_array<u8>(usize(3)) {
                None => { release_heap(a) },
                Some(b) => {
                    let p = Pair {
                        chosen: Pocket { contents: a, tag: u8(17) },
                        neighbor: Pocket { contents: b, tag: u8(23) }
                    };
                    loan_write(p) { |r| work(r) };
                    let Pair { chosen, neighbor } = p;
                    let Pocket { contents: x, tag: ax } = chosen;
                    let Pocket { contents: y, tag: by } = neighbor;
                    release_heap(x);
                    release_heap(y)
                },
            }
        },
    }
}
'''
case('exchange-disjoint',EXCHANGE+PAIR.replace('@ACTUAL@','neighbor'),True,
     '実入替えは選んだfield、別実引数のtagのChangeと別領域のspanを保持。OOMは元長7',
     {'0':'A1 A2 A3 F1 F3 F2','1':'N1','2':'A1 N2 F1','3':'A1 A2 N3 F1 F2'})

SAME='''
fn work(dst: ref<write,Pocket>) -> unit {
    @BEFORE@
    let r = via(dst, dst);
    let changed = handle(r);
    @AFTER@
    let tag = read(dst@tag);
    assert(tag == u8(109))
}
fn main() -> unit {
    match try_heap_array<u8>(usize(7)) {
        None => { unit },
        Some(a) => {
            let p = Pocket { contents: a, tag: u8(17) };
            loan_write(p) { |w| work(w) };
            let Pocket { contents, tag } = p;
            release_heap(contents)
        },
    }
}
'''
case('same-actual-fallback',EXCHANGE+SAME.replace('@BEFORE@','').replace('@AFTER@',''),
     True,'二つの仮引数が同じroot。実体でtag更新とcontentsのExchangeを照合',
     {'0':'A1 A2 F1 F2','1':'N1','2':'A1 N2 F1'})
case('same-actual-live-element',EXCHANGE+SAME.replace('@BEFORE@','''
    let prior = array_span(dst@contents);
    if (usize(0) < len(prior)) {
        let element_ref = element(prior, usize(0));
''').replace('@AFTER@','''
        let still = read(element_ref);
    } else { unit };
'''),False,'同じ実引数の交換前から生きる要素refがあり拒否')
case('stale-field-length',EXCHANGE+SAME.replace('@BEFORE@',
     'let old = len(array_span(dst@contents));').replace('@AFTER@','''
    if (changed && usize(5) < old) {
        let refreshed = array_span(dst@contents);
        let v = read(element(refreshed, usize(5)));
    } else { unit };
'''),False,'新しいfieldを得ても旧長を使った添字5は拒否')
(directory/'oracle.json').write_text(json.dumps(oracle,indent=2,ensure_ascii=False)+'\n')
