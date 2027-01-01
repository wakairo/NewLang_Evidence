unchecked extern(c) fn pilot_get(index: u64) -> u64;
unchecked extern(c) fn pilot_control(index: u64) -> unit;
unchecked extern(c) fn pilot_out(kind: u64, a: u64, b: u64, c: u64) -> unit;
unchecked extern(c) fn pilot_alloc_role(role: u64) -> unit;
unchecked extern(c) fn pilot_storage_len() -> u64;
unchecked extern(c) fn pilot_storage_read(index: u64) -> u64;
unchecked extern(c) fn pilot_storage_write(index: u64, octet: u64) -> u64;
unchecked extern(c) fn pilot_storage_truncate(end: u64) -> u64;
unchecked extern(c) fn pilot_storage_commit(index: u64, marker: u64) -> u64;

struct Disk { status: u64, serial: u64, hpos: u64, hn: u64 }
struct DiskHit { status: u64, found: bool, same: bool }
struct Word { ok: bool, value: u64 }
struct Scan { status: u64, end: u64, last: u64, found: bool }
struct Op { id: u64, lo: u64, hi: u64, value: u64 }
struct Receipt { id: u64, lo: u64, hi: u64, value: u64, serial: u64 }
struct Row { lo: u64, hi: u64, value: u64 }
struct Cell { present: bool, value: u64 }
struct Ledger {
    bounds: HeapArray<u64>, values: HeapArray<u32>, oldbounds: HeapArray<u64>, oldvalues: HeapArray<u32>, oldcount: usize, oldserial: u64, staged: HeapArray<Op>, history: HeapArray<Receipt>,
    hcount: usize, needs_recover: bool,
    used: usize, count: usize, serial: u64, current: u64
}
struct Result { kind: u64, a: u64, b: u64, c: u64 }
fn result(k: u64, a: u64, b: u64, c: u64) -> Result { Result { kind: k, a: a, b: b, c: c } }
fn error(k: u64) -> Result { result(k, u64(0), u64(0), u64(0)) }

fn word_at(pos: u64) -> Word {
    if (pos > u64(18446744073709551608)) { return Word { ok: false, value: u64(0) }; } else { unit };
    loop (i = u64(0), v = u64(0)) {
        if (i >= u64(8)) { break Word { ok: true, value: v }; } else { unit };
        let b = pilot_storage_read(pos + { u64(7) - i });
        if (b > u64(255) || v > u64(72057594037927935)) { break Word { ok: false, value: u64(0) }; } else { unit };
        continue(i + u64(1), v * u64(256) + b);
    }
}
fn put_word(pos: u64, value: u64) -> bool {
    if (pos > u64(18446744073709551608)) { return false; } else { unit };
    loop (i = u64(0), v = value) {
        if (i >= u64(8)) { break true; } else { unit };
        if (pilot_storage_write(pos + i, v % u64(256)) != u64(1)) { break false; } else { unit };
        continue(i + u64(1),v / u64(256));
    }
}
fn scan_storage() -> Scan {
    let length = pilot_storage_len();
    loop (pos = u64(0), last = u64(0), found = false) {
        if (pos > length || length - pos < u64(16)) { break Scan { status: u64(0), end: pos, last: last, found: found }; } else { unit };
        let magic = word_at(pos);
        if (!magic@ok) { break Scan { status: u64(10), end: pos, last: last, found: found }; } else { unit };
        if (magic@value != u64(10190281948053897431)) { break Scan { status: u64(0), end: pos, last: last, found: found }; } else { unit };
        let size = word_at(pos + u64(8));
        if (!size@ok) { break Scan { status: u64(10), end: pos, last: last, found: found }; } else { unit };
        let remain = length - pos - u64(16);
        if (size@value < u64(32) || size@value >= remain) { break Scan { status: u64(0), end: pos, last: last, found: found }; } else { unit };
        let markerpos = pos + u64(16) + size@value;
        let marker = pilot_storage_read(markerpos);
        if (marker > u64(255)) { break Scan { status: u64(10), end: pos, last: last, found: found }; } else { unit };
        if (marker != u64(165)) { break Scan { status: u64(0), end: pos, last: last, found: found }; } else { unit };
        continue(markerpos + u64(1),pos,true);
    }
}
fn put_rows(pos: u64, bounds: span<read,u64>, values: span<read,u32>, count: usize) -> bool {
    loop (i = usize(0), off = pos) {
        if (i >= count) { break true; } else { unit };
        if (i >= len(values) || i > usize(9223372036854775806) || off > u64(18446744073709551591)) { break false; } else { unit };
        let j = i * usize(2);
        if (j >= len(bounds) || j + usize(1) >= len(bounds)) { break false; } else { unit };
        if (!put_word(off,read(element(bounds,j))) || !put_word(off + u64(8),read(element(bounds,j + usize(1)))) || !put_word(off + u64(16),u64(read(element(values,i))))) { break false; } else { unit };
        continue(i + usize(1),off + u64(24));
    }
}
fn put_history(pos: u64, h: span<read,Receipt>, count: usize) -> bool {
    loop (i = usize(0), off = pos) {
        if (i >= count) { break true; } else { unit };
        if (i >= len(h) || off > u64(18446744073709551575)) { break false; } else { unit };
        let r = read(element(h,i));
        if (!put_word(off,r@id) || !put_word(off + u64(8),r@lo) || !put_word(off + u64(16),r@hi) || !put_word(off + u64(24),r@value) || !put_word(off + u64(32),r@serial)) { break false; } else { unit };
        continue(i + usize(1),off + u64(40));
    }
}
fn record_fits(count: usize, hn: usize, oldcount: usize) -> bool {
    if (u64(count) > u64(576460752303423487) || u64(oldcount) > u64(576460752303423487) || u64(hn) > u64(230584300921369395)) { return false; } else { unit };
    let rows = u64(count) * u64(24); let history = u64(hn) * u64(40); let older = u64(oldcount) * u64(24);
    if (rows > u64(18446744073709551551) || history > u64(18446744073709551551) - rows) { return false; } else { unit };
    older <= u64(18446744073709551551) - rows - history
}
fn persist(bounds: span<read,u64>, values: span<read,u32>, history: span<read,Receipt>, count: usize, hn: usize, serial: u64, ob: span<read,u64>, ov: span<read,u32>, on: usize, os: u64) -> u64 {
    if (u64(count) > u64(768614336404564648) || u64(hn) > u64(461168601842738789)) { return u64(4); } else { unit };
    let rowbytes = u64(count) * u64(24);
    let histbytes = u64(hn) * u64(40);
    if (rowbytes > u64(18446744073709551567) || histbytes > u64(18446744073709551567) - rowbytes) { return u64(4); } else { unit };
    if (u64(on) > u64(576460752303423487)) { return u64(4); } else { unit };
    let oldbytes = u64(on) * u64(24);
    if (rowbytes > u64(18446744073709551551) || histbytes > u64(18446744073709551551) - rowbytes || oldbytes > u64(18446744073709551551) - rowbytes - histbytes) { return u64(4); } else { unit };
    let size = u64(48) + rowbytes + histbytes + oldbytes;
    let scan = scan_storage();
    if (scan@status != u64(0)) { return scan@status; } else { unit };
    let start = scan@end;
    if (start > u64(18446744073709551598) || size > u64(18446744073709551598) - start) { return u64(4); } else { unit };
    if (pilot_storage_len() > start && pilot_storage_truncate(start) != u64(1)) { return u64(8); } else { unit };
    if (!put_word(start,u64(10190281948053897431)) || !put_word(start + u64(8),size) || !put_word(start + u64(16),serial) || !put_word(start + u64(24),serial) || !put_word(start + u64(32),u64(count)) || !put_word(start + u64(40),u64(hn))) { return u64(8); } else { unit };
    if (!put_rows(start + u64(48),bounds,values,count)) { return u64(8); } else { unit };
    if (!put_history(start + u64(48) + rowbytes,history,hn)) { return u64(8); } else { unit };
    let oldpos = start + u64(48) + rowbytes + histbytes;
    if (!put_word(oldpos,os) || !put_word(oldpos + u64(8),u64(on)) || !put_rows(oldpos + u64(16),ob,ov,on)) { return u64(8); } else { unit };
    let marker = pilot_storage_commit(start + u64(16) + size,u64(165));
    if (marker == u64(1)) { u64(0) } else { if (marker == u64(2)) { u64(9) } else { u64(8) } }
}

fn stage(p: ref<write,Ledger>, op: Op) -> Result {
    let n = read(p@used);
    let capacity = { let s = array_span(p@staged); len(s) };
    if (n >= capacity) {
        if (n > usize(1152921504606846974)) { return error(u64(7)); } else { unit };
        let newcap = n + usize(1);
        match try_heap_array<Op>(newcap) {
            None => { return error(u64(7)); },
            Some(a) => {
                loan_write(a) { |w|
                    let old = array_span(p@staged);
                    let dst = array_span(w);
                    if (len(old) <= len(dst)) { copy_elements(subspan(dst, usize(0), len(old)), old); } else { unit };
                };
                release_heap(replace(p@staged, a));
            },
        };
    } else { unit };
    let s = array_span(p@staged);
    if (n >= len(s)) { return error(u64(7)); } else { unit };
    store(element(s, n), op);
    store(p@used, n + usize(1));
    error(u64(0))
}

fn snapshot(p: ref<write,Ledger>, lo: u64, hi: u64, value: u64) -> Result {
    if (lo > u64(4294967296) || hi > u64(4294967296) || value > u64(4294967295) || read(p@serial) == u64(18446744073709551615)) { return error(u64(4)); } else { unit };
    let n = if (lo == hi) { usize(0) } else { usize(1) };
    if (!record_fits(n,read(p@hcount),read(p@count))) { return error(u64(4)); } else { unit };
    if (lo > hi) { return error(u64(5)); } else { unit };
    if (n > usize(0)) { pilot_alloc_role(u64(1)); } else { unit };
    let bounds = match try_heap_array<u64>(n * usize(2)) { None => { return error(u64(7)); }, Some(a) => { a }, };
    if (n > usize(0)) { pilot_alloc_role(u64(2)); } else { unit };
    let vals = match try_heap_array<u32>(n) { None => { release_heap(bounds); return error(u64(7)); }, Some(a) => { a }, };
    loan_write(bounds) { |w| let s = array_span(w); if (len(s) >= usize(2)) { store(element(s, usize(0)), lo); store(element(s, usize(1)), hi); } else { unit }; };
    loan_write(vals) { |w| let s = array_span(w); if (len(s) >= usize(1)) { store(element(s, usize(0)), u32(value)); } else { unit }; };
    let previous = read(p@serial);
    if (previous == u64(18446744073709551615)) { release_heap(bounds); release_heap(vals); return error(u64(4)); } else { unit };
    let serial = previous + u64(1);
    let status = loan_read(bounds) { |br| loan_read(vals) { |vr|
        persist(array_span(br),array_span(vr),array_span(p@history),n,read(p@hcount),serial,array_span(p@bounds),array_span(p@values),read(p@count),read(p@current))
    } };
    if (status != u64(0) && status != u64(9)) { release_heap(bounds); release_heap(vals); return error(status); } else { unit };
    let previous_b = replace(p@bounds, bounds); let previous_v = replace(p@values, vals);
    release_heap(replace(p@oldbounds,previous_b)); release_heap(replace(p@oldvalues,previous_v));
    store(p@oldcount,read(p@count)); store(p@oldserial,read(p@current));
    store(p@serial, serial);
    store(p@current, serial);
    store(p@count, n);
    if (status == u64(9)) { error(u64(9)) } else { result(u64(0), serial, u64(n), u64(0)) }
}

fn access_rows(code: u64, arg: u64, serial: u64, count: usize, b: span<read,u64>, v: span<read,u32>) -> Result {
    if (code == u64(3)) { return result(u64(0), serial, u64(count), u64(0)); } else { unit };
    if (code == u64(4)) {
        if (arg >= u64(count)) { return result(u64(2), serial, u64(0), u64(0)); } else { unit };
        if (arg > u64(9223372036854775806)) { return result(u64(2), serial, u64(0), u64(0)); } else { unit };
        let i = usize(arg);
        let j = i * usize(2);
        if (i >= len(v) || j >= len(b) || j + usize(1) >= len(b)) { return result(u64(2), serial, u64(0), u64(0)); } else { unit };
        return result(u64(0), read(element(b,j)), read(element(b,j + usize(1))), u64(read(element(v,i))));
    } else { unit };
    if (arg > u64(4294967295)) { return error(u64(4)); } else { unit };
    loop (i = usize(0)) {
        if (i >= count || i >= len(v)) { break result(u64(2), serial, u64(0), u64(0)); } else { unit };
        if (i > usize(9223372036854775806)) { break result(u64(2), serial, u64(0), u64(0)); } else { unit };
        let j = i * usize(2);
        if (j >= len(b) || j + usize(1) >= len(b)) { break result(u64(2), serial, u64(0), u64(0)); } else { unit };
        if (read(element(b,j)) <= arg && arg < read(element(b,j + usize(1)))) { break result(u64(3), serial, u64(read(element(v,i))), u64(0)); } else { unit };
        continue(i + usize(1));
    }
}

fn access(p: ref<write,Ledger>, code: u64, gen: u64, arg: u64) -> Result {
    if (code == u64(2) && arg > u64(4294967295)) { return error(u64(4)); } else { unit };
    let current = read(p@current); let old = read(p@oldserial);
    if (gen != u64(0) && gen == old && old != u64(0)) { return access_rows(code,arg,old,read(p@oldcount),array_span(p@oldbounds),array_span(p@oldvalues)); } else { unit };
    if (current == u64(0) || gen != u64(0) && gen != current) { return error(u64(1)); } else { unit };
    access_rows(code,arg,current,read(p@count),array_span(p@bounds),array_span(p@values))
}

fn oldid(p: ref<write,Ledger>, id: u64) -> bool {
    let h = array_span(p@history);
    loop (i = usize(0)) {
        if (i >= read(p@hcount) || i >= len(h)) { break false; } else { unit };
        let rec = read(element(h,i));
        if (rec@id == id) { break true; } else { unit };
        continue(i + usize(1));
    }
}
fn isnew(p: ref<write,Ledger>, index: usize) -> bool {
    let st = array_span(p@staged);
    if (index >= len(st)) { return false; } else { unit };
    let item = read(element(st,index));
    let id = item@id;
    if (id == u64(0)) { return false; } else { unit };
    if (oldid(p,id)) { return false; } else { unit };
    loop (i = usize(0)) {
        if (i >= index || i >= len(st)) { break true; } else { unit };
        let item2 = read(element(st,i));
        if (item2@id == id) { break false; } else { unit };
        continue(i + usize(1));
    }
}
fn valid_batch(p: ref<write,Ledger>, mode: u64) -> u64 {
    let s = array_span(p@staged);
    let n = read(p@used);
    let range = loop (i = usize(0)) {
        if (i >= n || i >= len(s)) { break false; } else { unit };
        let op = read(element(s,i));
        if (op@lo > u64(4294967296) || op@hi > u64(4294967296) || op@value > u64(4294967295)) { break true; } else { unit };
        continue(i + usize(1));
    };
    if (range) { return u64(4); } else { unit };
    let invalid = loop (i = usize(0), lastlo = u64(0), lasthi = u64(0), prev = false) {
        if (i >= n || i >= len(s)) { break false; } else { unit };
        let op = read(element(s,i));
        if (op@lo > op@hi || mode == u64(8) && op@id == u64(0)) { break true; } else { unit };
        if (mode == u64(16) && prev && op@lo <= lastlo) { break true; } else { unit };
        if (mode == u64(16) && op@lo < op@hi && op@lo < lasthi) { break true; } else { unit };
        continue(i + usize(1), op@lo, if (op@lo < op@hi) { op@hi } else { lasthi }, true);
    };
    if (invalid) { return u64(5); } else { unit };
    u64(0)
}
fn conflicts(p: ref<write,Ledger>) -> bool {
    let s = array_span(p@staged);
    let h = array_span(p@history);
    loop (i = usize(0)) {
        if (i >= read(p@used) || i >= len(s)) { break false; } else { unit };
        let op = read(element(s,i));
        let hbad = loop (j = usize(0)) {
            if (j >= read(p@hcount) || j >= len(h)) { break false; } else { unit };
            let r = read(element(h,j));
            if (op@id == r@id && { op@lo != r@lo || op@hi != r@hi || op@value != r@value }) { break true; } else { unit };
            continue(j + usize(1));
        };
        if (hbad) { break true; } else { unit };
        let sbad = loop (j = usize(0)) {
            if (j >= i || j >= len(s)) { break false; } else { unit };
            let prev = read(element(s,j));
            if (op@id == prev@id && { op@lo != prev@lo || op@hi != prev@hi || op@value != prev@value }) { break true; } else { unit };
            continue(j + usize(1));
        };
        if (sbad) { break true; } else { unit };
        continue(i + usize(1));
    }
}
fn newcount(p: ref<write,Ledger>) -> usize {
    let s = array_span(p@staged);
    loop (i = usize(0), n = usize(0)) {
        if (i >= read(p@used) || i >= len(s)) { break n; } else { unit };
        if (isnew(p,i)) { continue(i + usize(1), n + usize(1)); } else { continue(i + usize(1), n); }
    }
}
fn next_boundary(p: ref<write,Ledger>, at: u64, mode: u64) -> u64 {
    let b = array_span(p@bounds);
    let s = array_span(p@staged);
    let fromold = if (mode == u64(8)) {
        loop (i = usize(0), best = u64(4294967297)) {
            if (i >= len(b)) { break best; } else { unit };
            let x = read(element(b,i));
            continue(i + usize(1), if (x > at && x < best) { x } else { best });
        }
    } else { u64(4294967297) };
    loop (i = usize(0), best = fromold) {
        if (i >= read(p@used) || i >= len(s)) { break best; } else { unit };
        let op = read(element(s,i));
        let x = if (op@lo > at && op@lo < best) { op@lo } else { best };
        let y = if (op@hi > at && op@hi < x) { op@hi } else { x };
        continue(i + usize(1), y);
    }
}
fn cell_at(p: ref<write,Ledger>, at: u64, mode: u64) -> Cell {
    let b = array_span(p@bounds);
    let v = array_span(p@values);
    let s = array_span(p@staged);
    let base = if (mode == u64(8)) {
        loop (i = usize(0)) {
            if (i >= read(p@count) || i >= len(v) || i > usize(9223372036854775806)) { break Cell { present: false, value: u64(0) }; } else { unit };
            let j = i * usize(2);
            if (j >= len(b) || j + usize(1) >= len(b)) { break Cell { present: false, value: u64(0) }; } else { unit };
            if (read(element(b,j)) <= at && at < read(element(b,j + usize(1)))) { break Cell { present: true, value: u64(read(element(v,i))) }; } else { unit };
            continue(i + usize(1));
        }
    } else { Cell { present: false, value: u64(0) } };
    loop (i = usize(0), found = base@present, value = base@value) {
        if (i >= read(p@used) || i >= len(s)) { break Cell { present: found, value: value }; } else { unit };
        let op = read(element(s,i));
        if (op@lo <= at && at < op@hi && { mode == u64(16) || isnew(p,i) }) { continue(i + usize(1), true, op@value); } else { continue(i + usize(1),found,value); }
    }
}
fn build_rows(p: ref<write,Ledger>, rows: span<write,Row>, mode: u64) -> usize {
    loop (at = u64(0), n = usize(0), active = false, val = u64(0)) {
        let end = next_boundary(p,at,mode);
        if (end > u64(4294967296)) { break n; } else { unit };
        let cell = cell_at(p,at,mode);
        if (cell@present) {
            if (active && val == cell@value && n > usize(0)) {
                let j = n - usize(1);
                if (j < len(rows)) { let prev = read(element(rows,j)); store(element(rows,j), Row { lo: prev@lo, hi: end, value: val }); } else { unit };
                continue(end,n,true,val);
            } else {
                if (n >= len(rows)) { break n; } else { unit };
                store(element(rows,n), Row { lo: at, hi: end, value: cell@value });
                continue(end,n + usize(1),true,cell@value);
            }
        } else { continue(end,n,false,u64(0)); }
    }
}

fn publish(p: ref<write,Ledger>, mode: u64) -> Result {
    let n = read(p@used);
    if (mode == u64(8) && n == usize(0)) { return result(u64(0), read(p@current), u64(read(p@count)), u64(0)); } else { unit };
    let valid = valid_batch(p, mode);
    if (valid == u64(4)) { return error(u64(4)); } else { unit };
    let new = if (mode == u64(8)) { newcount(p) } else { usize(0) };
    if ({ mode == u64(16) || new > usize(0) } && read(p@serial) == u64(18446744073709551615)) { return error(u64(4)); } else { unit };
    let hcount = read(p@hcount);
    if (hcount > usize(230584300921369395) || new > usize(230584300921369395) - hcount) { return error(u64(4)); } else { unit };
    if (valid != u64(0)) { return error(valid); } else { unit };
    if (mode == u64(8) && conflicts(p)) { return error(u64(6)); } else { unit };
    if (mode == u64(8) && new == usize(0)) { return result(u64(11), read(p@current), u64(read(p@count)), u64(0)); } else { unit };
    let oldn = if (mode == u64(8)) { read(p@count) } else { usize(0) };
    if (oldn > usize(192153584101141161) || n > usize(192153584101141161) - oldn) { return error(u64(7)); } else { unit };
    let cap = { oldn + n } * usize(2);
    let rows = match try_heap_array<Row>(cap) { None => { return error(u64(7)); }, Some(x) => { x }, };
    let rowcount = loan_write(rows) { |w| build_rows(p, array_span(w), mode) };
    if (rowcount > usize(576460752303423487)) { release_heap(rows); return error(u64(4)); } else { unit };
    if (!record_fits(rowcount,hcount + new,read(p@count))) { release_heap(rows); return error(u64(4)); } else { unit };
    if (rowcount > usize(0)) { pilot_alloc_role(u64(1)); } else { unit };
    let bounds = match try_heap_array<u64>(rowcount * usize(2)) { None => { release_heap(rows); return error(u64(7)); }, Some(x) => { x }, };
    if (rowcount > usize(0)) { pilot_alloc_role(u64(2)); } else { unit };
    let values = match try_heap_array<u32>(rowcount) { None => { release_heap(bounds); release_heap(rows); return error(u64(7)); }, Some(x) => { x }, };
    if (new > usize(0)) { pilot_alloc_role(u64(3)); } else { unit };
    let hist = match try_heap_array<Receipt>(if (new > usize(0)) { hcount + new } else { usize(0) }) {
        None => { release_heap(values); release_heap(bounds); release_heap(rows); return error(u64(7)); }, Some(x) => { x },
    };
    let previous = read(p@serial);
    if (previous == u64(18446744073709551615)) { release_heap(hist); release_heap(values); release_heap(bounds); release_heap(rows); return error(u64(4)); } else { unit };
    let serial = previous + u64(1);
    loan_read(rows) { |r| loan_write(bounds) { |bw| loan_write(values) { |vw|
        let rr = array_span(r); let bb = array_span(bw); let vv = array_span(vw);
        loop (i = usize(0)) {
            if (i >= rowcount || i >= len(rr) || i >= len(vv) || i > usize(9223372036854775806)) { break unit; } else { unit };
            let j = i * usize(2);
            if (j >= len(bb) || j + usize(1) >= len(bb)) { break unit; } else { unit };
            let row = read(element(rr,i));
            store(element(bb,j), row@lo); store(element(bb,j + usize(1)), row@hi);
            if (row@value <= u64(4294967295)) { store(element(vv,i), u32(row@value)); } else { unit };
            continue(i + usize(1));
        }
    } } };
    if (new > usize(0)) {
        loan_write(hist) { |w|
            let dst = array_span(w); let src = array_span(p@history); let ops = array_span(p@staged);
            if (len(src) <= len(dst)) { copy_elements(subspan(dst,usize(0),len(src)),src); } else { unit };
            loop (i = usize(0), j = hcount) {
                if (i >= n || i >= len(ops)) { break unit; } else { unit };
                if (isnew(p,i)) {
                    if (j >= len(dst)) { break unit; } else { unit };
                    let op = read(element(ops,i));
                    store(element(dst,j), Receipt { id: op@id, lo: op@lo, hi: op@hi, value: op@value, serial: serial });
                    continue(i + usize(1),j + usize(1));
                } else { continue(i + usize(1),j); }
            }
        };
    } else { unit };
    let status = loan_read(bounds) { |br| loan_read(values) { |vr|
        if (new > usize(0)) {
            loan_read(hist) { |hr| persist(array_span(br),array_span(vr),array_span(hr),rowcount,hcount + new,serial,array_span(p@bounds),array_span(p@values),read(p@count),read(p@current)) }
        } else { persist(array_span(br),array_span(vr),array_span(p@history),rowcount,hcount,serial,array_span(p@bounds),array_span(p@values),read(p@count),read(p@current)) }
    } };
    if (status != u64(0) && status != u64(9)) { release_heap(hist); release_heap(values); release_heap(bounds); release_heap(rows); return error(status); } else { unit };
    if (new > usize(0)) { release_heap(replace(p@history,hist)); store(p@hcount,hcount + new); } else { release_heap(hist); };
    let previous_b = replace(p@bounds,bounds); let previous_v = replace(p@values,values);
    release_heap(replace(p@oldbounds,previous_b)); release_heap(replace(p@oldvalues,previous_v)); release_heap(rows);
    store(p@oldcount,read(p@count)); store(p@oldserial,read(p@current));
    store(p@count,rowcount); store(p@serial,serial); store(p@current,serial);
    if (status == u64(9)) { error(u64(9)) } else { result(u64(0),serial,u64(rowcount),u64(0)) }
}
fn receipt(p: ref<write,Ledger>, id: u64) -> Result {
    let h = array_span(p@history);
    loop (i = usize(0)) {
        if (i >= read(p@hcount) || i >= len(h)) { break error(u64(2)); } else { unit };
        let r = read(element(h,i));
        if (r@id == id) { break result(u64(11),r@serial,u64(0),u64(0)); } else { unit };
        continue(i + usize(1));
    }
}

fn get_rows(pos: u64, bounds: span<write,u64>, values: span<write,u32>, count: usize) -> bool {
    loop (i = usize(0), off = pos) {
        if (i >= count) { break true; } else { unit };
        if (i >= len(values) || i > usize(9223372036854775806) || off > u64(18446744073709551591)) { break false; } else { unit };
        let j = i * usize(2);
        if (j >= len(bounds) || j + usize(1) >= len(bounds)) { break false; } else { unit };
        let lo = word_at(off); let hi = word_at(off + u64(8)); let v = word_at(off + u64(16));
        if (!lo@ok || !hi@ok || !v@ok || v@value > u64(4294967295)) { break false; } else { unit };
        store(element(bounds,j),lo@value); store(element(bounds,j + usize(1)),hi@value); store(element(values,i),u32(v@value));
        continue(i + usize(1),off + u64(24));
    }
}
fn get_history(pos: u64, h: span<write,Receipt>, count: usize) -> bool {
    loop (i = usize(0), off = pos) {
        if (i >= count) { break true; } else { unit };
        if (i >= len(h) || off > u64(18446744073709551575)) { break false; } else { unit };
        let id = word_at(off); let lo = word_at(off + u64(8)); let hi = word_at(off + u64(16)); let v = word_at(off + u64(24)); let serial = word_at(off + u64(32));
        if (!id@ok || !lo@ok || !hi@ok || !v@ok || !serial@ok) { break false; } else { unit };
        store(element(h,i),Receipt { id: id@value, lo: lo@value, hi: hi@value, value: v@value, serial: serial@value });
        continue(i + usize(1),off + u64(40));
    }
}
fn recover(p: ref<write,Ledger>) -> Result {
    let scan = scan_storage();
    if (scan@status != u64(0)) { return error(scan@status); } else { unit };
    if (!scan@found) { store(p@needs_recover,false); return result(u64(0),u64(0),u64(0),u64(0)); } else { unit };
    let pos = scan@last;
    if (pos > u64(18446744073709551567)) { return error(u64(4)); } else { unit };
    let size = word_at(pos + u64(8)); let serial = word_at(pos + u64(16)); let current = word_at(pos + u64(24));
    let count = word_at(pos + u64(32)); let hn = word_at(pos + u64(40));
    if (!size@ok || !serial@ok || !current@ok || !count@ok || !hn@ok) { return error(u64(10)); } else { unit };
    if (count@value > u64(576460752303423487) || hn@value > u64(230584300921369395) || count@value > u64(768614336404564648) || hn@value > u64(461168601842738789)) { return error(u64(4)); } else { unit };
    let rowsize = count@value * u64(24); let hsize = hn@value * u64(40);
    if (rowsize > u64(18446744073709551567) || hsize > u64(18446744073709551567) - rowsize) { return error(u64(4)); } else { unit };
    if (rowsize > u64(18446744073709551551) || hsize > u64(18446744073709551551) - rowsize || pos > u64(18446744073709551551) - rowsize - hsize) { return error(u64(4)); } else { unit };
    let oldpos = pos + u64(48) + rowsize + hsize;
    let os = word_at(oldpos); let oc = word_at(oldpos + u64(8));
    if (!os@ok || !oc@ok) { return error(u64(10)); } else { unit };
    if (oc@value > u64(576460752303423487)) { return error(u64(4)); } else { unit };
    let oldbytes = oc@value * u64(24);
    if (oldbytes > u64(18446744073709551551) - rowsize - hsize || size@value != u64(48) + rowsize + hsize + oldbytes) { return error(u64(10)); } else { unit };
    let n = usize(count@value); let nh = usize(hn@value);
    if (n > usize(0)) { pilot_alloc_role(u64(1)); } else { unit };
    let bounds = match try_heap_array<u64>(n * usize(2)) { None => { return error(u64(7)); }, Some(x) => { x }, };
    if (n > usize(0)) { pilot_alloc_role(u64(2)); } else { unit };
    let values = match try_heap_array<u32>(n) { None => { release_heap(bounds); return error(u64(7)); }, Some(x) => { x }, };
    if (nh > usize(0)) { pilot_alloc_role(u64(3)); } else { unit };
    let history = match try_heap_array<Receipt>(nh) { None => { release_heap(values); release_heap(bounds); return error(u64(7)); }, Some(x) => { x }, };
    let no = usize(oc@value);
    if (no > usize(0)) { pilot_alloc_role(u64(1)); } else { unit };
    let ob = match try_heap_array<u64>(no * usize(2)) { None => { release_heap(history); release_heap(values); release_heap(bounds); return error(u64(7)); }, Some(x) => { x }, };
    if (no > usize(0)) { pilot_alloc_role(u64(2)); } else { unit };
    let ov = match try_heap_array<u32>(no) { None => { release_heap(ob); release_heap(history); release_heap(values); release_heap(bounds); return error(u64(7)); }, Some(x) => { x }, };
    let gotold = loan_write(ob) { |br| loan_write(ov) { |vr| get_rows(oldpos + u64(16),array_span(br),array_span(vr),no) } };
    let gotrows = loan_write(bounds) { |br| loan_write(values) { |vr| get_rows(pos + u64(48),array_span(br),array_span(vr),n) } };
    let gothistory = if (gotrows) { loan_write(history) { |hr| get_history(pos + u64(48) + rowsize,array_span(hr),nh) } } else { false };
    if (!gotold || !gotrows || !gothistory) { release_heap(ob); release_heap(ov); release_heap(history); release_heap(values); release_heap(bounds); return error(u64(10)); } else { unit };
    release_heap(replace(p@bounds,bounds)); release_heap(replace(p@values,values)); release_heap(replace(p@history,history));
    release_heap(replace(p@oldbounds,ob)); release_heap(replace(p@oldvalues,ov)); store(p@oldcount,no); store(p@oldserial,os@value);
    store(p@count,n); store(p@hcount,nh); store(p@serial,serial@value); store(p@current,current@value); store(p@needs_recover,false);
    result(u64(0),current@value,u64(n),u64(0))
}
fn dispose(p: ref<write,Ledger>, reopen: bool) -> unit {
    match try_heap_array<u64>(usize(0)) { None => { unit }, Some(b) => { release_heap(replace(p@bounds,b)); }, };
    match try_heap_array<u32>(usize(0)) { None => { unit }, Some(v) => { release_heap(replace(p@values,v)); }, };
    match try_heap_array<u64>(usize(0)) { None => { unit }, Some(b) => { release_heap(replace(p@oldbounds,b)); }, };
    match try_heap_array<u32>(usize(0)) { None => { unit }, Some(v) => { release_heap(replace(p@oldvalues,v)); }, };
    store(p@oldcount,usize(0)); store(p@oldserial,u64(0));
    store(p@count,usize(0)); store(p@current,u64(0));
    if (reopen) {
        match try_heap_array<Receipt>(usize(0)) { None => { unit }, Some(h) => { release_heap(replace(p@history,h)); }, };
        match try_heap_array<Op>(usize(0)) { None => { unit }, Some(s) => { release_heap(replace(p@staged,s)); }, };
        store(p@hcount,usize(0)); store(p@used,usize(0)); store(p@needs_recover,true);
    } else { unit };
}

fn disk_header() -> Disk {
    let scan = scan_storage();
    if (scan@status != u64(0)) { return Disk { status: scan@status, serial: u64(0), hpos: u64(0), hn: u64(0) }; } else { unit };
    if (!scan@found) { return Disk { status: u64(0), serial: u64(0), hpos: u64(0), hn: u64(0) }; } else { unit };
    let p = scan@last;
    if (p > u64(18446744073709551567)) { return Disk { status: u64(4), serial: u64(0), hpos: u64(0), hn: u64(0) }; } else { unit };
    let size = word_at(p + u64(8)); let serial = word_at(p + u64(16)); let n = word_at(p + u64(32)); let hn = word_at(p + u64(40));
    if (!size@ok || !serial@ok || !n@ok || !hn@ok) { return Disk { status: u64(10), serial: u64(0), hpos: u64(0), hn: u64(0) }; } else { unit };
    if (n@value > u64(576460752303423487) || hn@value > u64(230584300921369395)) { return Disk { status: u64(4), serial: u64(0), hpos: u64(0), hn: u64(0) }; } else { unit };
    let rowbytes = n@value * u64(24); let histbytes = hn@value * u64(40);
    if (rowbytes > u64(18446744073709551567) || histbytes > u64(18446744073709551567) - rowbytes || rowbytes > u64(18446744073709551567) - p) { return Disk { status: u64(4), serial: u64(0), hpos: u64(0), hn: u64(0) }; } else { unit };
    if (rowbytes > u64(18446744073709551551) || histbytes > u64(18446744073709551551) - rowbytes || size@value < u64(48) + rowbytes + histbytes) { return Disk { status: u64(10), serial: u64(0), hpos: u64(0), hn: u64(0) }; } else { unit };
    Disk { status: u64(0), serial: serial@value, hpos: p + u64(48) + rowbytes, hn: hn@value }
}
fn disk_find(disk: Disk, op: Op) -> DiskHit {
    loop (i = u64(0), off = disk@hpos) {
        if (i >= disk@hn) { break DiskHit { status: u64(0), found: false, same: false }; } else { unit };
        if (off > u64(18446744073709551575)) { break DiskHit { status: u64(10), found: false, same: false }; } else { unit };
        let id = word_at(off);
        if (!id@ok) { break DiskHit { status: u64(10), found: false, same: false }; } else { unit };
        if (id@value == op@id) {
            let lo = word_at(off + u64(8)); let hi = word_at(off + u64(16)); let value = word_at(off + u64(24));
            if (!lo@ok || !hi@ok || !value@ok) { break DiskHit { status: u64(10), found: false, same: false }; } else { unit };
            break DiskHit { status: u64(0), found: true, same: lo@value == op@lo && hi@value == op@hi && value@value == op@value };
        } else { unit };
        continue(i + u64(1),off + u64(40));
    }
}
fn before_reload(p: ref<write,Ledger>, code: u64, a: u64, b: u64, c: u64) -> u64 {
    if (code == u64(1) && { a > u64(4294967296) || b > u64(4294967296) || c > u64(4294967295) }) { return u64(4); } else { unit };
    if ({ code == u64(1) || code == u64(16) } && read(p@serial) == u64(18446744073709551615)) { return u64(4); } else { unit };
    let validity = if (code == u64(1)) { if (a > b) { u64(5) } else { u64(0) } } else { valid_batch(p,code) };
    if (validity == u64(4)) { return u64(4); } else { unit };
    let disk = disk_header();
    if (disk@status != u64(0)) { return disk@status; } else { unit };
    if (code != u64(8)) {
        if (disk@serial == u64(18446744073709551615) || read(p@serial) == u64(18446744073709551615)) { return u64(4); } else { unit };
        return validity;
    } else { unit };
    let ops = array_span(p@staged);
    let info = loop (i = usize(0), new = u64(0), conflict = false) {
        if (i >= read(p@used) || i >= len(ops)) { break Disk { status: if (conflict) { u64(6) } else { u64(0) }, serial: new, hpos: u64(0), hn: u64(0) }; } else { unit };
        let op = read(element(ops,i));
        let hit = disk_find(disk,op);
        if (hit@status != u64(0)) { break Disk { status: hit@status, serial: u64(0), hpos: u64(0), hn: u64(0) }; } else { unit };
        if (!hit@found && isnew(p,i)) {
            if (new == u64(18446744073709551615)) { break Disk { status: u64(4), serial: u64(0), hpos: u64(0), hn: u64(0) }; } else { unit };
            continue(i + usize(1), new + u64(1), conflict);
        } else { continue(i + usize(1), new, conflict || { hit@found && !hit@same }); }
    };
    if (info@status != u64(0) && info@status != u64(6)) { return info@status; } else { unit };
    if (info@serial > u64(0) && { disk@serial == u64(18446744073709551615) || read(p@serial) == u64(18446744073709551615) }) { return u64(4); } else { unit };
    if (disk@hn > u64(230584300921369395) || info@serial > u64(230584300921369395) - disk@hn) { return u64(4); } else { unit };
    if (validity != u64(0)) { return validity; } else { unit };
    if (info@status == u64(6) || conflicts(p)) { return u64(6); } else { u64(0) }
}

fn retire(p: ref<write,Ledger>, serial: u64) -> Result {
    if (serial == u64(0) || serial != read(p@oldserial)) { return error(u64(5)); } else { unit };
    let status = persist(array_span(p@bounds),array_span(p@values),array_span(p@history),read(p@count),read(p@hcount),read(p@serial),array_span(p@oldbounds),array_span(p@oldvalues),usize(0),u64(0));
    if (status != u64(0) && status != u64(9)) { return error(status); } else { unit };
    match try_heap_array<u64>(usize(0)) { None => { unit }, Some(b) => { release_heap(replace(p@oldbounds,b)); }, };
    match try_heap_array<u32>(usize(0)) { None => { unit }, Some(v) => { release_heap(replace(p@oldvalues,v)); }, };
    store(p@oldserial,u64(0)); store(p@oldcount,usize(0)); error(status)
}

fn perform_core(p: ref<write,Ledger>, code: u64, a: u64, b: u64, c: u64, d: u64) -> Result {
    if (code == u64(1)) { return snapshot(p,a,b,c); } else { unit };
    if (code == u64(2) || code == u64(3) || code == u64(4)) { return access(p,code,a,b); } else { unit };
    if (code == u64(5)) { dispose(p,false); return error(u64(0)); } else { unit };
    if (code == u64(6)) { store(p@used,usize(0)); return error(u64(0)); } else { unit };
    if (code == u64(7)) { return stage(p, Op { id: a, lo: b, hi: c, value: d }); } else { unit };
    if (code == u64(8) || code == u64(16)) { return publish(p,code); } else { unit };
    if (code == u64(9)) { return receipt(p,a); } else { unit };
    if (code == u64(10)) { return recover(p); } else { unit };
    if (code == u64(11)) { return retire(p,a); } else { unit };
    if (code == u64(14)) { dispose(p,true); return recover(p); } else { unit };
    if (code == u64(12)) { return error(u64(0)); } else { unit };
    if (code == u64(13)) {
        if (a > u64(576460752303423487) || b > u64(230584300921369395)) { return error(u64(4)); } else { return error(u64(0)); }
    } else { unit };
    if (code == u64(17)) { store(p@serial,a); return error(u64(0)); } else { unit };
    error(u64(5))
}

fn forget_views(p: ref<write,Ledger>) -> unit {
    match try_heap_array<u64>(usize(0)) { None => { unit }, Some(b) => { release_heap(replace(p@bounds,b)); }, };
    match try_heap_array<u32>(usize(0)) { None => { unit }, Some(v) => { release_heap(replace(p@values,v)); }, };
    match try_heap_array<u64>(usize(0)) { None => { unit }, Some(b) => { release_heap(replace(p@oldbounds,b)); }, };
    match try_heap_array<u32>(usize(0)) { None => { unit }, Some(v) => { release_heap(replace(p@oldvalues,v)); }, };
    store(p@count,usize(0)); store(p@current,u64(0)); store(p@oldcount,usize(0)); store(p@oldserial,u64(0));
}
fn forget_reload(p: ref<write,Ledger>, prior_serial: u64) -> unit {
    forget_views(p);
    match try_heap_array<Receipt>(usize(0)) { None => { unit }, Some(h) => { release_heap(replace(p@history,h)); }, };
    store(p@hcount,usize(0)); store(p@serial,prior_serial); store(p@needs_recover,true);
}
fn perform(p: ref<write,Ledger>, code: u64, a: u64, b: u64, c: u64, d: u64) -> Result {
    if (read(p@needs_recover) && { code == u64(1) || code == u64(16) || { code == u64(8) && read(p@used) > usize(0) } }) {
        let pre = before_reload(p,code,a,b,c);
        if (pre != u64(0)) { return error(pre); } else { unit };
        let prior_serial = read(p@serial);
        let rr = recover(p); if (rr@kind != u64(0)) { return rr; } else { unit };
        forget_views(p);
        let r = perform_core(p,code,a,b,c,d);
        if (r@kind != u64(0) && r@kind != u64(9) && r@kind != u64(11)) { forget_reload(p,prior_serial); } else { unit };
        return r;
    } else { unit };
    perform_core(p,code,a,b,c,d)
}

fn run(p: ref<write,Ledger>) -> unit {
    let count = pilot_get(u64(0));
    loop (i = u64(0), pos = u64(1)) {
        if (i >= count) { break unit; } else { unit };
        if (pos > u64(18446744073709551610)) { break unit; } else { unit };
        pilot_control(i);
        let code = pilot_get(pos);
        let a = pilot_get(pos + u64(1));
        let b = pilot_get(pos + u64(2));
        let c = pilot_get(pos + u64(3));
        let d = pilot_get(pos + u64(4));
        let r = perform(p, code, a, b, c, d);
        pilot_out(r@kind,r@a,r@b,r@c);
        if (i == u64(18446744073709551615) || pos > u64(18446744073709551609)) { break unit; } else { unit };
        continue(i + u64(1), pos + u64(6));
    }
}

export(c) fn pilot_main() -> unit {
    match try_heap_array<u64>(usize(0)) {
        None => { unit }, Some(b0) => {
            match try_heap_array<u32>(usize(0)) {
                None => { release_heap(b0); }, Some(v0) => {
                    match try_heap_array<Op>(usize(0)) {
                        None => { release_heap(b0); release_heap(v0); }, Some(s0) => {
                            match try_heap_array<Receipt>(usize(0)) {
                              None => { release_heap(b0); release_heap(v0); release_heap(s0); }, Some(h0) => {
                            match try_heap_array<u64>(usize(0)) { None => { release_heap(b0); release_heap(v0); release_heap(s0); release_heap(h0); }, Some(ob0) => {
                            match try_heap_array<u32>(usize(0)) { None => { release_heap(b0); release_heap(v0); release_heap(s0); release_heap(h0); release_heap(ob0); }, Some(ov0) => {
                            let ledger = Ledger { bounds: b0, values: v0, oldbounds: ob0, oldvalues: ov0, oldcount: usize(0), oldserial: u64(0), staged: s0, history: h0, hcount: usize(0), needs_recover: false, used: usize(0), count: usize(0), serial: u64(0), current: u64(0) };
                            loan_write(ledger) { |p| run(p); };
                            let Ledger { bounds, values, oldbounds, oldvalues, oldcount, oldserial, staged, history, hcount, needs_recover, used, count, serial, current } = ledger;
                            release_heap(bounds); release_heap(values); release_heap(oldbounds); release_heap(oldvalues); release_heap(staged); release_heap(history);
                            }, }
                            }, }
                              },
                            }
                        },
                    }
                },
            }
        },
    }
}
