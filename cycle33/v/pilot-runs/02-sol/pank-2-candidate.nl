unchecked extern(c) fn pilot_get(index: u64) -> u64;
unchecked extern(c) fn pilot_control(index: u64) -> unit;
unchecked extern(c) fn pilot_out(kind: u64, a: u64, b: u64, c: u64) -> unit;
unchecked extern(c) fn pilot_alloc_role(role: u64) -> unit;
unchecked extern(c) fn pilot_storage_len() -> u64;
unchecked extern(c) fn pilot_storage_read(index: u64) -> u64;
unchecked extern(c) fn pilot_storage_write(index: u64, octet: u64) -> u64;
unchecked extern(c) fn pilot_storage_commit(index: u64, marker: u64) -> u64;
unchecked extern(c) fn pilot_storage_truncate(end: u64) -> u64;

struct Bounds { lo: u64, hi: u64 }
struct Rec { id: u64, lo: u64, hi: u64, val: u64, gen: u64 }
struct Ledger {
    bounds: HeapArray<Bounds>, vals: HeapArray<u32>, hist: HeapArray<Rec>, batch: HeapArray<Rec>,
    older_bounds: HeapArray<Bounds>, older_vals: HeapArray<u32>, older: u64,
    used: usize, serial: u64, visible: u64, end: u64, loaded: bool
}
struct Result { kind: u64, a: u64, b: u64, c: u64 }
fn mx() -> u64 { u64(18446744073709551615) }
fn universe() -> u64 { u64(4294967296) }
fn hcap() -> usize { usize(230584300921369395) }
fn bcap() -> u64 { u64(576460752303423487) }
fn result(k: u64, a: u64, b: u64, c: u64) -> Result { Result {kind:k,a:a,b:b,c:c} }
fn status(k: u64) -> Result { result(k,u64(0),u64(0),u64(0)) }
fn none_rec() -> Rec { Rec {id:u64(0),lo:u64(0),hi:u64(0),val:u64(0),gen:u64(0)} }
fn at(s: span<read,Rec>, i: usize) -> Rec {
    if (i < len(s)) { read(element(s,i)) } else { none_rec() }
}
fn put(s: span<write,Rec>, i: usize, x: Rec) -> unit {
    if (i < len(s)) { store(element(s,i),x); } else { unit }
}
fn bound(s: span<read,Bounds>, i: usize) -> Bounds {
    if (i < len(s)) { read(element(s,i)) } else { Bounds {lo:u64(0),hi:u64(0)} }
}
fn value(s: span<read,u32>, i: usize) -> u64 {
    if (i < len(s)) { u64(read(element(s,i))) } else { u64(0) }
}
fn row(b: span<write,Bounds>, v: span<write,u32>, i: usize, lo: u64, hi: u64, x: u64) -> unit {
    if (i < len(b) && i < len(v) && x < universe()) {
        store(element(b,i),Bounds {lo:lo,hi:hi});
        if (x <= u64(4294967295)) { store(element(v,i),u32(x)); } else { unit };
    } else { unit }
}
fn max_size() -> usize { usize(18446744073709551615) }
fn inc(i: usize) -> usize { if (i < max_size()) { i + usize(1) } else { i } }
fn add(a: u64, b: u64) -> u64 {
    if (b <= u64(18446744073709551615) - a) { a + b } else { mx() }
}
fn times(a: u64, b: u64) -> u64 {
    if (b == u64(0)) { return u64(0); } else { unit };
    if (a <= u64(18446744073709551615) / b) { a * b } else { mx() }
}
fn free_ledger(l: Ledger) -> unit {
    let Ledger { bounds, vals, hist, batch, older_bounds, older_vals, older, used, serial, visible, end, loaded } = l;
    release_heap(older_bounds); release_heap(older_vals);
    release_heap(bounds); release_heap(vals); release_heap(hist); release_heap(batch);
}
fn empty() -> Option<Ledger> {
    let bounds = match try_heap_array<Bounds>(usize(0)) { None => { return Option<Ledger>::None; }, Some(x) => { x }, };
    let vals = match try_heap_array<u32>(usize(0)) { None => { release_heap(bounds); return Option<Ledger>::None; }, Some(x) => { x }, };
    let hist = match try_heap_array<Rec>(usize(0)) { None => { release_heap(bounds); release_heap(vals); return Option<Ledger>::None; }, Some(x) => { x }, };
    let batch = match try_heap_array<Rec>(usize(0)) { None => { release_heap(bounds); release_heap(vals); release_heap(hist); return Option<Ledger>::None; }, Some(x) => { x }, };
    let older_bounds = match try_heap_array<Bounds>(usize(0)) {None => {release_heap(bounds); release_heap(vals); release_heap(hist); release_heap(batch); return Option<Ledger>::None;}, Some(x) => {x},};
    let older_vals = match try_heap_array<u32>(usize(0)) {None => {release_heap(bounds); release_heap(vals); release_heap(hist); release_heap(batch); release_heap(older_bounds); return Option<Ledger>::None;}, Some(x) => {x},};
    Option<Ledger>::Some(Ledger {older_bounds:older_bounds,older_vals:older_vals,older:u64(0),bounds:bounds,vals:vals,hist:hist,batch:batch,used:usize(0),serial:u64(0),visible:u64(0),end:u64(0),loaded:true})
}
fn clear_older(p: ref<write,Ledger>) -> unit {
    match try_heap_array<Bounds>(usize(0)) { None => { unit }, Some(x) => {release_heap(replace(p@older_bounds,x));}, };
    match try_heap_array<u32>(usize(0)) { None => { unit }, Some(x) => {release_heap(replace(p@older_vals,x));}, };
    store(p@older,u64(0));
}
fn clear_image(p: ref<write,Ledger>) -> unit {
    clear_older(p);
    match try_heap_array<Bounds>(usize(0)) { None => { unit }, Some(x) => {release_heap(replace(p@bounds,x));}, };
    match try_heap_array<u32>(usize(0)) { None => { unit }, Some(x) => {release_heap(replace(p@vals,x));}, };
    store(p@visible,u64(0));
}
fn clear_batch(p: ref<write,Ledger>) -> unit {
    match try_heap_array<Rec>(usize(0)) { None => { unit }, Some(x) => {release_heap(replace(p@batch,x));}, };
    store(p@used,usize(0));
}
fn tables(p: ref<write,Ledger>, n: usize, older: bool) -> bool {
    if (n == usize(0)) { return true; } else { unit };
    if (u64(n) > bcap()) {return false;} else {unit};
    pilot_alloc_role(u64(1));
    let b = match try_heap_array<Bounds>(n) {None => {return false;}, Some(x) => {x},};
    pilot_alloc_role(u64(2));
    let v = match try_heap_array<u32>(n) {None => {release_heap(b); return false;}, Some(x) => {x},};
    if (older) {
        release_heap(replace(p@older_bounds,b)); release_heap(replace(p@older_vals,v));
    } else {
        release_heap(replace(p@bounds,b)); release_heap(replace(p@vals,v));
    };
    true
}
fn history(p: ref<write,Ledger>, n: usize) -> bool {
    if (n == usize(0)) { return true; } else { unit };
    if (n > hcap()) {return false;} else {unit};
    pilot_alloc_role(u64(3));
    match try_heap_array<Rec>(n) {None => {false}, Some(x) => {release_heap(replace(p@hist,x)); true},}
}
fn append(p: ref<write,Ledger>, x: Rec) -> Result {
    let n = read(p@used);
    let cap = {let s = array_span(p@batch); len(s)};
    if (n >= cap) {
        if (n >= usize(230584300921369395)) { return status(u64(7)); } else { unit };
        let m = if (n < usize(4)) {usize(4)} else {
            if (n <= usize(115292150460684697)) {n * usize(2)} else {hcap()}
        };
        let q = match try_heap_array<Rec>(m) {None => {return status(u64(7));}, Some(a) => {a},};
        loan_write(q) { |w| copy_rec(array_span(w),array_span(p@batch),cap,usize(0)); };
        release_heap(replace(p@batch,q));
    } else { unit };
    put(array_span(p@batch),n,x);
    store(p@used,inc(n));
    status(u64(0))
}
fn copy_rec(to: span<write,Rec>, from: span<read,Rec>, n: usize, start: usize) -> unit {
    loop (i = start) {
        if (i >= n) {break unit;} else {unit};
        put(to,i,at(from,i));
        continue(inc(i));
    }
}
fn find(s: span<read,Rec>, n: usize, id: u64) -> Rec {
    loop (i = usize(0)) {
        if (i >= n) { break none_rec(); } else { unit };
        let x = at(s,i);
        if (x@id == id) { break x; } else { unit };
        continue(inc(i));
    }
}
fn range(x: Rec) -> bool { x@lo > universe() || x@hi > universe() || x@val >= universe() }
fn differs(x: Rec, y: Rec) -> bool { x@lo != y@lo || x@hi != y@hi || x@val != y@val }

struct Context { serial: u64, end: u64, count: u64, disk: bool, error: u64 }
struct Review { error: u64, fresh: usize }
fn domain(s: span<read,Rec>, n: usize) -> bool {
    loop (i = usize(0)) {
        if (i >= n) {break true;} else {unit};
        if (range(at(s,i))) {break false;} else {unit};
        continue(inc(i));
    }
}
fn review(s: span<read,Rec>, n: usize, h: span<read,Rec>, ctx: Context, snap: bool) -> Review {
    loop (i = usize(0), fresh = usize(0), invalid = false, conflict = false,
          last = u64(0), last_end = u64(0)) {
        if (i >= n) {
            let total = add(u64(fresh),ctx@count);
            let k = if ({!snap && total > u64(hcap())} || {{snap || fresh != usize(0)} && ctx@serial == mx()}) {u64(4)} else {
                if (invalid) {u64(5)} else {if (conflict) {u64(6)} else {u64(0)}}
            };
            break Review {error:k,fresh:fresh};
        } else { unit };
        let x = at(s,i);
        if (snap) {
            let nonempty = x@lo < x@hi;
            let bad = x@lo > x@hi || {i != usize(0) && x@lo <= last} || {nonempty && x@lo < last_end};
            continue(inc(i),fresh,invalid || bad,false,x@lo,if (nonempty) {x@hi} else {last_end});
        } else { unit };
        let old = if (ctx@disk && x@id != u64(0)) {
            match find_disk(ctx@end,x@id) {
                None => {break Review {error:u64(10),fresh:usize(0)};},
                Some(r) => {r},
            }
        } else {find(h,len(h),x@id)};
        let prev = if (old@id != u64(0)) {old} else {find(s,i,x@id)};
        let new_id = x@id != u64(0) && prev@id == u64(0);
        continue(inc(i),if (new_id) {inc(fresh)} else {fresh},
                 invalid || x@lo > x@hi || x@id == u64(0),
                 conflict || {prev@id != u64(0) && differs(prev,x)},last,last_end);
    }
}
fn extend(to: span<write,Rec>, start: usize, s: span<read,Rec>, n: usize, gen: u64) -> unit {
    loop (i = usize(0), j = start) {
        if (i >= n) {break unit;} else {unit};
        let x = at(s,i);
        let old = find(to,start,x@id);
        let prev = find(s,i,x@id);
        if (old@id == u64(0) && prev@id == u64(0)) {
            put(to,j,Rec {id:x@id,lo:x@lo,hi:x@hi,val:x@val,gen:gen});
            continue(inc(i),inc(j));
        } else {unit};
        continue(inc(i),j);
    }
}
struct Step { stop: u64, paint: u64 }
fn offers(s: span<read,Rec>, start: usize, end: usize, pos: u64, stop: u64, paint: u64) -> Step {
    loop (i = start, edge = stop, color = paint) {
        if (i >= end) {break Step {stop:edge,paint:color};} else {unit};
        let x = at(s,i);
        if (x@lo < x@hi && x@hi > pos) {
            let active = x@lo <= pos;
            let e = if (active) {x@hi} else {x@lo};
            continue(inc(i),if (e < edge) {e} else {edge},if (active) {x@val} else {color});
        } else {unit};
        continue(inc(i),edge,color);
    }
}
fn sweep(b: span<read,Bounds>, v: span<read,u32>, s: span<read,Rec>, start: usize, end: usize,
         dest: span<write,Bounds>, colors: span<write,u32>, snapshot: bool) -> usize {
    loop (pos = u64(0), i = usize(0), n = usize(0), last = mx(), lo = u64(0)) {
        if (pos >= universe()) {break n;} else {unit};
        let br = bound(b,i);
        let sr = at(s,i);
        let l = if (snapshot) {sr@lo} else {br@lo};
        let r = if (snapshot) {sr@hi} else {br@hi};
        let more = if (snapshot) {i < end} else {i < len(b)};
        if (more && {r <= pos || l == r}) {continue(pos,inc(i),n,last,lo);} else {unit};
        let active = more && l <= pos;
        let color = if (active) {if (snapshot) {sr@val} else {value(v,i)}} else {mx()};
        let edge = if (active) {r} else {if (more) {l} else {universe()}};
        let step = if (snapshot) {Step {stop:edge,paint:color}} else {offers(s,start,end,pos,edge,color)};
        if (step@stop <= pos) {break n;} else {unit};
        if (step@paint == mx()) {continue(step@stop,i,n,mx(),pos);} else {unit};
        if (step@paint == last && n > usize(0)) {
            row(dest,colors,n - usize(1),lo,step@stop,last);
            continue(step@stop,i,n,last,lo);
        } else {unit};
        row(dest,colors,n,pos,step@stop,step@paint);
        continue(step@stop,i,inc(n),step@paint,pos);
    }
}
fn painting(base: ref<read,Ledger>, job: ref<write,Ledger>, s: span<read,Rec>, n: usize, snap: bool, start: usize) -> usize {
    if (snap) {
        sweep(array_span(base@bounds),array_span(base@vals),s,usize(0),n,array_span(job@bounds),array_span(job@vals),true)
    } else {
        let h = array_span(job@hist);
        sweep(array_span(base@bounds),array_span(base@vals),h,start,len(h),array_span(job@bounds),array_span(job@vals),false)
    }
}

// A record contains three little-endian u64 header words (generation,
// row count, receipt delta count), then triples and receipt quintuples.
// Only the byte at the exact computed end is interpreted as a marker.
// 173 publishes without retaining; 174 publishes and retains the previous image.
// 175 retires the named historical generation, with both counts zero.
struct Header { gen: u64, rows: u64, receipts: u64, marker: u64, tag: u64, code: u64 }
struct Scan { start: u64, head: Header, older_start: u64, older_head: Header, end: u64, total: u64, error: u64 }
fn getword(off: u64) -> Option<u64> {
    loop (i = u64(0), scale = u64(1), acc = u64(0)) {
        let b = pilot_storage_read(add(off,i));
        if (b > u64(255)) {break Option<u64>::None;} else {unit};
        let next = add(acc,times(scale,b));
        if (i >= u64(7)) {break Option<u64>::Some(next);} else {unit};
        continue(add(i,u64(1)),times(scale,u64(256)),next);
    }
}
fn putword(off: u64, x: u64) -> bool {
    loop (i = u64(0), left = x) {
        if (pilot_storage_write(add(off,i),left % u64(256)) != u64(1)) {break false;} else {unit};
        if (i >= u64(7)) {break true;} else {unit};
        continue(add(i,u64(1)),left / u64(256));
    }
}
fn zero_header(k: u64) -> Header { Header {gen:u64(0),rows:u64(0),receipts:u64(0),marker:u64(0),tag:u64(0),code:k} }
fn receipt_offset(start: u64, n: u64) -> u64 { add(add(start,u64(24)),times(n,u64(24))) }
fn marker_offset(start: u64, n: u64, h: u64) -> u64 { add(receipt_offset(start,n),times(h,u64(40))) }
fn header(off: u64, size: u64) -> Header {
    if (off > size) {return zero_header(u64(1));} else {unit};
    if (size - off < u64(24)) {return zero_header(u64(1));} else {unit};
    let g = match getword(off) {None => {return zero_header(u64(10));}, Some(x) => {x},};
    let n = match getword(add(off,u64(8))) {None => {return zero_header(u64(10));}, Some(x) => {x},};
    let h = match getword(add(off,u64(16))) {None => {return zero_header(u64(10));}, Some(x) => {x},};
    let end = marker_offset(off,n,h);
    if (end >= size) {return zero_header(u64(1));} else {unit};
    let m = pilot_storage_read(end);
    if (m < u64(173) || m > u64(175)) {return zero_header(if (m > u64(255)) {u64(10)} else {u64(1)});} else {unit};
    Header {gen:g,rows:n,receipts:h,marker:end,tag:m,code:u64(0)}
}
fn scan(size: u64) -> Scan {
    loop (off = u64(0), latest = u64(0), prev = zero_header(u64(0)), older_off = u64(0), older_head = zero_header(u64(0)), total = u64(0)) {
        let next = header(off,size);
        if (next@code != u64(0)) {
            break Scan {start:latest,head:prev,older_start:older_off,older_head:older_head,end:off,total:total,error:if (next@code == u64(1)) {u64(0)} else {next@code}};
        } else {unit};
        if (next@tag == u64(175)) {
            continue(add(next@marker,u64(1)),latest,prev,u64(0),zero_header(u64(0)),total);
        } else {unit};
        let keep = next@tag == u64(174);
        continue(add(next@marker,u64(1)),off,next,if (keep) {latest} else {u64(0)},
                 if (keep) {prev} else {zero_header(u64(0))},add(total,next@receipts));
    }
}
fn write_head(off: u64, gen: u64, rows: u64, receipts: u64) -> bool {
    putword(off,gen) && putword(add(off,u64(8)),rows) && putword(add(off,u64(16)),receipts)
}
fn begin_write(off: u64) -> u64 {
    let size = pilot_storage_len();
    if (off > size) {return u64(8);} else {unit};
    if (off < size && pilot_storage_truncate(off) != u64(1)) {return u64(8);} else {unit};
    u64(0)
}
fn finish_write(marker: u64, tag: u64) -> u64 {
    let ack = pilot_storage_commit(marker,tag);
    if (ack == u64(0)) {u64(8)} else {if (ack == u64(2)) {u64(9)} else {u64(0)}}
}
fn write_record(job: ref<read,Ledger>, off: u64, first: usize, keep: bool) -> u64 {
    let b = array_span(job@bounds);
    let v = array_span(job@vals);
    let h = array_span(job@hist);
    if (first > len(h)) {return u64(4);} else {unit};
    let n = u64(len(b));
    let delta = u64(len(h) - first);
    let marker = marker_offset(off,n,delta);
    if (marker == mx()) {return u64(4);} else {unit};
    if (begin_write(off) != u64(0)) {return u64(8);} else {unit};
    if (!write_head(off,read(job@visible),n,delta)) {return u64(8);} else {unit};
    let good = loop (i = usize(0)) {
        if (i >= len(b)) {break true;} else {unit};
        let r = bound(b,i);
        let j = receipt_offset(off,u64(i));
        if (!putword(j,r@lo) || !putword(add(j,u64(8)),r@hi) || !putword(add(j,u64(16)),value(v,i))) {break false;} else {unit};
        continue(inc(i));
    };
    if (!good) {return u64(8);} else {unit};
    let start = receipt_offset(off,n);
    let receipts_ok = loop (i = first, j = start) {
        if (i >= len(h)) {break true;} else {unit};
        let r = at(h,i);
        if (!putword(j,r@id) || !putword(add(j,u64(8)),r@lo) || !putword(add(j,u64(16)),r@hi) ||
            !putword(add(j,u64(24)),r@val) || !putword(add(j,u64(32)),r@gen)) {break false;} else {unit};
        continue(inc(i),add(j,u64(40)));
    };
    if (!receipts_ok) {return u64(8);} else {unit};
    finish_write(marker,if (keep) {u64(174)} else {u64(173)})
}

fn read_image(b: span<write,Bounds>, v: span<write,u32>, start: u64) -> bool {
    loop (i = usize(0), j = add(start,u64(24))) {
        if (i >= len(b)) {break true;} else {unit};
        let l = match getword(j) {None => {break false;}, Some(x) => {x},};
        let r = match getword(add(j,u64(8))) {None => {break false;}, Some(x) => {x},};
        let val = match getword(add(j,u64(16))) {None => {break false;}, Some(x) => {x},};
        row(b,v,i,l,r,val);
        continue(inc(i),add(j,u64(24)));
    }
}
fn read_rec(j: u64) -> Option<Rec> {
    let id = match getword(j) {None => {return Option<Rec>::None;}, Some(x) => {x},};
    let l = match getword(add(j,u64(8))) {None => {return Option<Rec>::None;}, Some(x) => {x},};
    let r = match getword(add(j,u64(16))) {None => {return Option<Rec>::None;}, Some(x) => {x},};
    let v = match getword(add(j,u64(24))) {None => {return Option<Rec>::None;}, Some(x) => {x},};
    let g = match getword(add(j,u64(32))) {None => {return Option<Rec>::None;}, Some(x) => {x},};
    Option<Rec>::Some(Rec {id:id,lo:l,hi:r,val:v,gen:g})
}
fn find_delta(j: u64, n: u64, id: u64) -> Option<Rec> {
    loop (i = u64(0), off = j) {
        if (i >= n) {break Option<Rec>::Some(none_rec());} else {unit};
        let key = match getword(off) {None => {break Option<Rec>::None;}, Some(x) => {x},};
        if (key == id) {break read_rec(off);} else {unit};
        continue(add(i,u64(1)),add(off,u64(40)));
    }
}
fn find_disk(end: u64, id: u64) -> Option<Rec> {
    loop (off = u64(0)) {
        if (off >= end || id == u64(0)) {break Option<Rec>::Some(none_rec());} else {unit};
        let h = header(off,end);
        if (h@code != u64(0)) {break Option<Rec>::None;} else {unit};
        let r = match find_delta(receipt_offset(off,h@rows),h@receipts,id) {
            None => {break Option<Rec>::None;}, Some(x) => {x},
        };
        if (r@id != u64(0)) {break Option<Rec>::Some(r);} else {unit};
        continue(add(h@marker,u64(1)));
    }
}
fn read_receipts(s: span<write,Rec>, off: u64, n: u64, first: usize) -> bool {
    loop (i = u64(0), j = off, dest = first) {
        if (i >= n) {break true;} else {unit};
        let r = match read_rec(j) {None => {break false;}, Some(x) => {x},};
        put(s,dest,r);
        continue(add(i,u64(1)),add(j,u64(40)),inc(dest));
    }
}
fn read_history(s: span<write,Rec>, end: u64) -> bool {
    loop (off = u64(0), used = u64(0)) {
        if (off >= end) {break true;} else {unit};
        let h = header(off,end);
        if (h@code != u64(0)) {break false;} else {unit};
        if (!read_receipts(s,receipt_offset(off,h@rows),h@receipts,usize(used))) {break false;} else {unit};
        continue(add(h@marker,u64(1)),add(used,h@receipts));
    }
}
fn load(p: ref<write,Ledger>) -> u64 {
    let sc = scan(pilot_storage_len());
    if (sc@error != u64(0)) {return sc@error;} else {unit};
    let h = sc@head;
    let old = sc@older_head;
    if (h@rows > bcap() || old@rows > bcap() || sc@total > u64(hcap())) {return u64(4);} else {unit};
    if (!tables(p,usize(h@rows),false) || !tables(p,usize(old@rows),true) || !history(p,usize(sc@total))) {return u64(7);} else {unit};
    if (!read_image(array_span(p@bounds),array_span(p@vals),sc@start)) {return u64(10);} else {unit};
    if (!read_image(array_span(p@older_bounds),array_span(p@older_vals),sc@older_start)) {return u64(10);} else {unit};
    store(p@older,old@gen);
    if (sc@total != u64(0) && !read_history(array_span(p@hist),sc@end)) {return u64(10);} else {unit};
    store(p@serial,h@gen); store(p@visible,h@gen); store(p@end,sc@end);
    u64(0)
}
fn install(p: ref<write,Ledger>, q: Ledger, new_history: bool, restoring: bool) -> unit {
    let Ledger {bounds,vals,hist,batch,older_bounds,older_vals,older,used,serial,visible,end,loaded} = q;
    let prev = replace(p@bounds,bounds);
    let prev_vals = replace(p@vals,vals);
    if (restoring) {
        release_heap(prev); release_heap(prev_vals);
        release_heap(replace(p@older_bounds,older_bounds)); release_heap(replace(p@older_vals,older_vals));
        store(p@older,older);
    } else {
        release_heap(older_bounds); release_heap(older_vals);
        release_heap(replace(p@older_bounds,prev)); release_heap(replace(p@older_vals,prev_vals));
        store(p@older,read(p@visible));
    };
    if (new_history) {release_heap(replace(p@hist,hist)); store(p@loaded,true);} else {release_heap(hist);};
    release_heap(batch);
    if (serial > read(p@serial)) {store(p@serial,serial);} else {unit};
    store(p@visible,visible); store(p@end,end);
}
fn state(p: ref<read,Ledger>, k: u64) -> Result {
    let b = array_span(p@bounds);
    result(k,read(p@visible),u64(len(b)),u64(0))
}
fn recover(p: ref<write,Ledger>, reopen: bool) -> Result {
    if (reopen) {
        clear_image(p); clear_batch(p);
        match try_heap_array<Rec>(usize(0)) {None => {unit}, Some(h) => {release_heap(replace(p@hist,h));},};
        store(p@end,u64(0)); store(p@loaded,false);
    } else {unit};
    let q = match empty() {None => {return status(u64(7));}, Some(x) => {x},};
    let k = loan_write(q) { |w| load(w) };
    if (k != u64(0)) {free_ledger(q); return status(k);} else {unit};
    install(p,q,true,true);
    state(p,u64(0))
}
fn context(p: ref<read,Ledger>) -> Context {
    let serial = read(p@serial);
    if (read(p@loaded)) {
        let h = array_span(p@hist);
        return Context {serial:serial,end:read(p@end),count:u64(len(h)),disk:false,error:u64(0)};
    } else {unit};
    let sc = scan(pilot_storage_len());
    let h = sc@head;
    Context {serial:if (h@gen > serial) {h@gen} else {serial},end:sc@end,count:sc@total,disk:true,error:sc@error}
}
fn prepare(base: ref<read,Ledger>, job: ref<write,Ledger>, s: span<read,Rec>, n: usize, direct: bool, x: Rec,
           snap: bool, fresh: usize, ctx: Context) -> u64 {
    let gen = add(ctx@serial,u64(1));
    if (marker_offset(ctx@end,u64(0),u64(fresh)) == mx()) {return u64(4);} else {unit};
    if (fresh != usize(0)) {
        let total = add(ctx@count,u64(fresh));
        if (total > u64(hcap())) {return u64(4);} else {unit};
        if (!history(job,usize(total))) {return u64(7);} else {unit};
        if (ctx@disk) {
            if (!read_history(array_span(job@hist),ctx@end)) {return u64(10);} else {unit};
        } else {
            copy_rec(array_span(job@hist),array_span(base@hist),usize(ctx@count),usize(0));
        };
        extend(array_span(job@hist),usize(ctx@count),s,n,gen);
    } else {unit};
    let count = if (direct) {if (x@lo == x@hi) {usize(0)} else {usize(1)}} else {painting(base,job,s,n,snap,usize(ctx@count))};
    if (u64(count) > bcap()) {return u64(4);} else {unit};
    let end = marker_offset(ctx@end,u64(count),u64(fresh));
    if (end == mx()) {return u64(4);} else {unit};
    if (!tables(job,count,false)) {return u64(7);} else {unit};
    if (direct) {
        if (count != usize(0)) {row(array_span(job@bounds),array_span(job@vals),usize(0),x@lo,x@hi,x@val);} else {unit};
    } else {
        let done = painting(base,job,s,n,snap,usize(ctx@count));
    };
    store(job@serial,gen); store(job@visible,gen); store(job@end,add(end,u64(1)));
    u64(0)
}
fn view(p: ref<read,Ledger>, op: u64, gen: u64, arg: u64) -> Result {
    if (op == u64(2) && arg >= universe()) {return status(u64(4));} else {unit};
    let g = read(p@visible);
    if (g != u64(0) && {gen == u64(0) || gen == g}) {
        return view_image(array_span(p@bounds),array_span(p@vals),op,g,arg);
    } else {unit};
    if (gen != u64(0) && gen == read(p@older)) {
        return view_image(array_span(p@older_bounds),array_span(p@older_vals),op,gen,arg);
    } else {unit};
    status(u64(1))
}
fn view_image(b: span<read,Bounds>, v: span<read,u32>, op: u64, g: u64, arg: u64) -> Result {
    if (op == u64(3)) {return result(u64(0),g,u64(len(b)),u64(0));} else {unit};
    if (op == u64(4)) {
        if (arg >= u64(len(b))) {return result(u64(2),g,u64(0),u64(0));} else {unit};
        let r = bound(b,usize(arg));
        return result(u64(0),r@lo,r@hi,value(v,usize(arg)));
    } else {unit};
    loop (i = usize(0)) {
        if (i >= len(b)) {break result(u64(2),g,u64(0),u64(0));} else {unit};
        let r = bound(b,i);
        if (arg >= r@lo && arg < r@hi) {break result(u64(3),g,value(v,i),u64(0));} else {unit};
        continue(inc(i));
    }
}
fn receipt(p: ref<read,Ledger>, id: u64) -> Result {
    let h = array_span(p@hist);
    let r = find(h,len(h),id);
    if (r@id == u64(0)) {status(u64(2))} else {result(u64(11),r@gen,u64(0),u64(0))}
}

struct Plan { error: u64, off: u64, first: usize }
fn reject(k: u64) -> Plan {Plan {error:k,off:u64(0),first:usize(0)}}
fn plan(base: ref<read,Ledger>, job: ref<write,Ledger>, op: u64, x: Rec) -> Plan {
    let s = array_span(base@batch);
    let n = read(base@used);
    let direct = op == u64(1);
    if (if (direct) {range(x)} else {!domain(s,n)}) {return reject(u64(4));} else {unit};
    let snap = op == u64(16);
    // Known validation results do not depend on successfully reading a
    // history cache that was dropped by a failed REOPEN.
    if (snap || direct) {
        let serial = read(base@serial);
        if (serial == mx()) {return reject(u64(4));} else {unit};
        if (direct && x@lo > x@hi) {return reject(u64(5));} else {unit};
        if (snap) {
            let known = Context {serial:serial,end:u64(0),count:u64(0),disk:false,error:u64(0)};
            let validation = review(s,n,array_span(base@hist),known,true);
            if (validation@error != u64(0)) {return reject(validation@error);} else {unit};
        } else {unit};
    } else {unit};
    let ctx = context(base);
    if (ctx@error != u64(0)) {return reject(ctx@error);} else {unit};
    if (direct) {
        if (ctx@serial == mx()) {return reject(u64(4));} else {unit};
        let k = prepare(base,job,s,n,true,x,true,usize(0),ctx);
        return Plan {error:k,off:ctx@end,first:usize(0)};
    } else {unit};
    let info = if (snap) {Review {error:u64(0),fresh:usize(0)}} else {review(s,n,array_span(base@hist),ctx,false)};
    if (info@error != u64(0)) {return reject(info@error);} else {unit};
    if (!snap && info@fresh == usize(0)) {return reject(u64(11));} else {unit};
    let k = prepare(base,job,s,n,false,x,snap,info@fresh,ctx);
    Plan {error:k,off:ctx@end,first:if (snap) {usize(0)} else {usize(ctx@count)}}
}
fn publish(p: ref<write,Ledger>, op: u64, x: Rec) -> Result {
    if (op == u64(8) && read(p@used) == usize(0)) {return state(p,u64(0));} else {unit};
    let q = match empty() {None => {return status(u64(7));}, Some(a) => {a},};
    let job = loan_write(q) { |w| plan(p,w,op,x) };
    if (job@error != u64(0)) {
        free_ledger(q);
        if (job@error == u64(11)) {return state(p,u64(11));} else {unit};
        return status(job@error);
    } else {unit};
    let keep = read(p@visible) != u64(0);
    let ack = loan_read(q) { |r| write_record(r,job@off,job@first,keep) };
    if (ack == u64(0) || ack == u64(9)) {
        install(p,q,op == u64(8),false);
        if (ack == u64(0)) {state(p,u64(0))} else {status(ack)}
    } else {
        free_ledger(q); status(ack)
    }
}
fn durable_receipt(p: ref<read,Ledger>, id: u64) -> Result {
    if (read(p@loaded)) {return receipt(p,id);} else {unit};
    if (id == u64(0)) {return status(u64(2));} else {unit};
    let ctx = context(p);
    if (ctx@error != u64(0)) {return status(ctx@error);} else {unit};
    let r = match find_disk(ctx@end,id) {None => {return status(u64(10));}, Some(x) => {x},};
    if (r@id == u64(0)) {status(u64(2))} else {result(u64(11),r@gen,u64(0),u64(0))}
}
fn write_retirement(off: u64, gen: u64, marker: u64) -> u64 {
    if (begin_write(off) != u64(0)) {return u64(8);} else {unit};
    if (!write_head(off,gen,u64(0),u64(0))) {return u64(8);} else {unit};
    finish_write(marker,u64(175))
}
fn retire(p: ref<write,Ledger>, gen: u64) -> Result {
    if (gen == u64(0) || gen == read(p@visible) || gen != read(p@older)) {return status(u64(5));} else {unit};
    let off = read(p@end);
    let marker = marker_offset(off,u64(0),u64(0));
    if (marker == mx()) {return status(u64(4));} else {unit};
    let ack = write_retirement(off,gen,marker);
    if (ack == u64(0) || ack == u64(9)) {
        clear_older(p);
        store(p@end,add(marker,u64(1)));
    } else {unit};
    status(ack)
}
fn operate(p: ref<write,Ledger>, op: u64, a: u64, b: u64, c: u64, d: u64) -> Result {
    if (op == u64(1)) {return publish(p,op,Rec {id:u64(0),lo:a,hi:b,val:c,gen:u64(0)});} else {unit};
    if (op >= u64(2) && op <= u64(4)) {return view(p,op,a,b);} else {unit};
    if (op == u64(5)) {clear_image(p); return status(u64(0));} else {unit};
    if (op == u64(6)) {clear_batch(p); return status(u64(0));} else {unit};
    if (op == u64(7)) {return append(p,Rec {id:a,lo:b,hi:c,val:d,gen:u64(0)});} else {unit};
    if (op == u64(8) || op == u64(16)) {return publish(p,op,none_rec());} else {unit};
    if (op == u64(9)) {return durable_receipt(p,a);} else {unit};
    if (op == u64(10) || op == u64(14)) {return recover(p,op == u64(14));} else {unit};
    if (op == u64(11)) {return retire(p,a);} else {unit};
    if (op == u64(12)) {return status(u64(0));} else {unit};
    if (op == u64(13)) {return status(if (a > bcap() || b > u64(hcap())) {u64(4)} else {u64(0)});} else {unit};
    if (op == u64(17)) {
        if (read(p@serial) == u64(0) && read(p@end) == u64(0) && read(p@visible) == u64(0)) {store(p@serial,a);} else {unit};
        return status(u64(0));
    } else {unit};
    status(u64(5))
}
export(c) fn pilot_main() -> unit {
    let n = pilot_get(u64(0));
    let l = match empty() {None => {return unit;}, Some(x) => {x},};
    loan_write(l) { |p|
        loop (i = u64(0), off = u64(1)) {
            if (i >= n) {break unit;} else {unit};
            pilot_control(i);
            let op = pilot_get(off);
            let a = pilot_get(add(off,u64(1)));
            let b = pilot_get(add(off,u64(2)));
            let c = pilot_get(add(off,u64(3)));
            let d = pilot_get(add(off,u64(4)));
            let r = operate(p,op,a,b,c,d);
            pilot_out(r@kind,r@a,r@b,r@c);
            continue(add(i,u64(1)),add(off,u64(6)));
        }
    };
    free_ledger(l);
}
