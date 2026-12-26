import subprocess,re,os
N='/tmp/w/new/b/newlangc'
F={}
# natural forms of item B's change
H='export(c) fn more(nonnull to: span<write,u8>, nonnull post: span<read,u8>, speed: i64) -> usize {\n'
T='    copy_elements(subspan(to, usize(0), n), subspan(post, usize(0), n));\n    n\n}\n'
F['B_shadow']=H+'''    let m = if (len(post) <= len(to)) { len(post) } else { len(to) };
    let n = if (speed > i64(0) && usize(speed) < m) { usize(speed) } else { m };
'''+T
F['B_nested']=H+'''    let m = if (len(post) <= len(to)) { len(post) } else { len(to) };
    let n = if (speed > i64(0)) { let s = usize(speed); if (s < m) { s } else { m } } else { m };
'''+T
F['B_limitfirst']=H+'''    let cap = if (speed > i64(0)) { usize(speed) } else { len(to) };
    let a = if (cap <= len(to)) { cap } else { len(to) };
    let n = if (a <= len(post)) { a } else { len(post) };
'''+T
F['B_helper']='''fn min(a: usize, b: usize) -> usize { if (a < b) { a } else { b } }
'''+H+'''    let m = min(len(post), len(to));
    let n = if (speed > i64(0)) { min(usize(speed), m) } else { m };
'''+T
F['B_u64arg']=H.replace('speed: i64','speed: usize')+'''    let m = if (len(post) <= len(to)) { len(post) } else { len(to) };
    let n = if (speed != usize(0) && speed < m) { speed } else { m };
'''+T
F['B_min2']='''export(c) fn more(nonnull to: span<write,u8>, nonnull post: span<read,u8>) -> usize {
    let n = if (len(post) <= len(to)) { len(post) } else { len(to) };
'''+T
OW='''struct Buf { data: HeapArray<u8>, used: usize }
sum Got { Ok(Buf), Full(Buf), }
'''
EX='''unchecked extern(c) fn c_read(fd: i32, to: span<write,u8>) -> i64;
unchecked extern(c) fn c_write(fd: i32, from: span<read,u8>) -> i64;
extern(c) type Log;
unchecked extern(c) fn log_put(l: ref<write,Log>, t: span<read,u8>) -> i32;
'''
# owner returned directly from inside a loop vs from a helper / after the loop
F['loop_ret_in']=EX+'''fn fill(h: HeapArray<u8>, fd: i32) -> Option<HeapArray<u8>> {
    let r = loop (i = i32(0)) {
        if (i < i32(3)) {
            let n = loan_write(h) { |r| c_read(fd, array_span(r)) };
            if (n > i64(0)) { return Option<HeapArray<u8>>::Some(h); } else { unit };
            continue(i + i32(1));
        } else { break unit; }
    };
    release_heap(h);
    Option<HeapArray<u8>>::None
}
'''
F['loop_ret_flag']=EX+'''fn fill(h: HeapArray<u8>, fd: i32) -> Option<HeapArray<u8>> {
    let ok = loop (i = i32(0)) {
        if (i < i32(3)) {
            let n = loan_write(h) { |r| c_read(fd, array_span(r)) };
            if (n > i64(0)) { break true; } else { unit };
            continue(i + i32(1));
        } else { break false; }
    };
    if (ok) { Option<HeapArray<u8>>::Some(h) } else { release_heap(h); Option<HeapArray<u8>>::None }
}
'''
F['loop_ret_plainsum']='''sum Pos { At(usize), Missing, }
fn find(s: span<read,u8>, c: u8) -> Pos {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == c) { return Pos::At(i); } else { unit };
            continue(i + usize(1));
        } else { break unit; }
    };
    Pos::Missing
}
'''
F['loop_brk_plainsum']='''sum Pos { At(usize), Missing, }
fn find(s: span<read,u8>, c: u8) -> Pos {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == c) { break Pos::At(i); } else { unit };
            continue(i + usize(1));
        } else { break Pos::Missing; }
    }
}
'''
# ordinary C-calling functions
F['write_all']=EX+'''export(c) fn write_all(fd: i32, nonnull s: span<read,u8>) -> i32 {
    loop (p = usize(0)) {
        if (p < len(s)) {
            let left = len(s) - p;
            let n = c_write(fd, subspan(s, p, left));
            if (n <= i64(0)) { break i32(-1); } else { unit };
            let k = usize(n);
            if (k > left) { break i32(-2); } else { unit };
            continue(p + k);
        } else { break i32(0); }
    }
}
'''
F['read_full']=EX+'''export(c) fn read_full(fd: i32, nonnull s: span<write,u8>) -> usize {
    loop (p = usize(0)) {
        if (p < len(s)) {
            let left = len(s) - p;
            let n = c_read(fd, subspan(s, p, left));
            if (n <= i64(0)) { break p; } else { unit };
            let k = usize(n);
            if (k > left) { break p; } else { unit };
            continue(p + k);
        } else { break p; }
    }
}
'''
F['copy_fd']=EX+'''export(c) fn copy_fd(from: i32, to: i32) -> i32 {
    match try_heap_array<u8>(usize(4096)) { None => { i32(-1) }, Some(b) => {
        let r = loop (t = i32(0)) {
            if (t >= i32(100000)) { break i32(-3); } else { unit };
            let n = loan_write(b) { |r| c_read(from, array_span(r)) };
            if (n == i64(0)) { break i32(0); } else { unit };
            if (n < i64(0) || n > i64(4096)) { break i32(-2); } else { unit };
            let k = usize(n);
            let w = loan_read(b) { |r| c_write(to, subspan(array_span(r), usize(0), k)) };
            if (w != n) { break i32(-4); } else { unit };
            continue(t + i32(1));
        };
        release_heap(b);
        r
    }, }
}
'''
F['log_escaped']=EX+'''export(c) fn log_escaped(nonnull l: ref<write,Log>, nonnull s: span<read,u8>) -> i32 {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let c = read(element(s, i));
            let one = Array<u8,2>{u8(92), c};
            let r = loan_read(one) { |q| let t = array_span(q); if (c == u8(10)) { log_put(l, t) } else { log_put(l, subspan(t, usize(1), usize(1))) } };
            if (r < i32(0)) { break r; } else { unit };
            continue(i + usize(1));
        } else { break i32(0); }
    }
}
'''
F['read_struct_len']=EX+'''export(c) fn read_msg(fd: i32, nonnull out: span<write,u8>) -> i64 {
    let head = Array<u8,2>{u8(0), u8(0)};
    let n = loan_write(head) { |r| c_read(fd, array_span(r)) };
    if (n != i64(2)) { return i64(-1); } else { unit };
    let hi = loan_read(head) { |r| usize(read(element(array_span(r), usize(0)))) };
    let lo = loan_read(head) { |r| usize(read(element(array_span(r), usize(1)))) };
    let size = hi * usize(256) + lo;
    if (size > len(out)) { return i64(-2); } else { unit };
    c_read(fd, subspan(out, usize(0), size))
}
'''
F['dup']='''export(c) fn cmp(nonnull s: span<read,u8>) -> u32 {
    match dup(s) { None => { u32(0) }, Some(h) => { let n = loan_read(h) { |r| len(array_span(r)) }; release_heap(h); if (n > usize(0)) { u32(1) } else { u32(2) } }, }
}
fn dup(s: span<read,u8>) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(s)) { None => { Option<HeapArray<u8>>::None }, Some(h) => {
        loan_write(h) { |r| copy_elements(array_span(r), s); };
        Option<HeapArray<u8>>::Some(h) }, }
}
'''
F['grow_push']=OW+'''fn push(b: Buf, c: u8) -> Got {
    let Buf { data, used } = b;
    let cap = loan_read(data) { |r| len(array_span(r)) };
    if (used < cap) {
        loan_write(data) { |r| store(element(array_span(r), used), c); };
        return Got::Ok(Buf { data: data, used: used + usize(1) });
    } else { unit };
    if (cap > usize(1000000)) { return Got::Full(Buf { data: data, used: used }); } else { unit };
    let want = cap + cap + usize(8);
    match try_heap_array<u8>(want) {
        None => { Got::Full(Buf { data: data, used: used }) },
        Some(n) => {
            loan_write(n) { |w| loan_read(data) { |r| copy_elements(subspan(array_span(w), usize(0), cap), array_span(r)); }; };
            loan_write(n) { |w| store(element(array_span(w), cap), c); };
            release_heap(data);
            Got::Ok(Buf { data: n, used: cap + usize(1) })
        },
    }
}
export(c) fn go(nonnull s: span<read,u8>) -> usize {
    match try_heap_array<u8>(usize(1)) { None => { usize(0) }, Some(h) => {
        match push(Buf { data: h, used: usize(0) }, u8(1)) {
            Full(b) => { let Buf { data, used } = b; release_heap(data); usize(99) },
            Ok(b) => { match push(b, u8(2)) {
                Full(c) => { let Buf { data, used } = c; release_heap(data); usize(98) },
                Ok(c) => { let Buf { data, used } = c; let v = loan_read(data) { |r| len(array_span(r)) }; release_heap(data); v + used },
            } },
        }
    }, }
}
'''
F['push_loop']=F['grow_push'].split('export(c)')[0]+'''export(c) fn all(nonnull s: span<read,u8>) -> usize {
    match try_heap_array<u8>(usize(1)) { None => { usize(0) }, Some(h) => {
        let r = loop (i = usize(0), b = Buf { data: h, used: usize(0) }) {
            if (i < len(s)) {
                match push(b, read(element(s, i))) {
                    Full(c) => { break c; },
                    Ok(c) => { continue(i + usize(1), c); },
                }
            } else { break b; }
        };
        let Buf { data, used } = r; release_heap(data); used
    }, }
}
'''
if __name__=='__main__':
    for n,s in F.items():
        open(n+'.nl','w').write(s)
        o=[]
        for b in('old','new'):
            r=subprocess.run([f'/tmp/w/{b}/b/newlangc','--check',n+'.nl'],capture_output=True,text=True)
            o.append('ok' if r.returncode==0 else re.sub(r'^\S*?:','',r.stderr.strip().split('\n')[0])[:170])
        print(f'{n:18} old={o[0][:45] if o[0]!="ok" else "ok"} | new={o[1]}')
