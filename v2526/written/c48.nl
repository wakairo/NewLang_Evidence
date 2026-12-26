struct Easy { sock: i32, left: i64 }
fn xfer_send(data: ref<write,Easy>, b: span<read,u8>, nwritten: ref<write,usize>) -> i32 { let n = len(b); store(nwritten, if (n > usize(2)) { usize(2) } else { n }); i32(0) }
fn timeleft(data: ref<write,Easy>) -> i64 { read(data@left) }
fn writable(s: i32, ms: i64) -> i32 { i32(1) }
fn failf(data: ref<write,Easy>, m: span<read,u8>) -> unit { unit }
fn go(data: ref<write,Easy>, buffer: span<read,u8>) -> i32 {
    loop (from = usize(0)) {
        if (from < len(buffer)) {
            let nw = usize(0);
            let r = loan_write(nw) { |w| xfer_send(data, subspan(buffer, from, len(buffer) - from), w) };
            if (r == i32(0)) { unit } else { return r; };
            let n = nw;
            let rest = len(buffer) - from;
            assert(n <= rest);
            let to = from + n;
            if (to < len(buffer)) {
                let sock = read(data@sock);
                let left = timeleft(data);
                if (left < i64(0)) { let m = Array<u8,49>{u8(91), u8(87), u8(83), u8(93), u8(32), u8(84), u8(105), u8(109), u8(101), u8(111), u8(117), u8(116), u8(32), u8(119), u8(97), u8(105), u8(116), u8(105), u8(110), u8(103), u8(32), u8(102), u8(111), u8(114), u8(32), u8(115), u8(111), u8(99), u8(107), u8(101), u8(116), u8(32), u8(98), u8(101), u8(99), u8(111), u8(109), u8(105), u8(110), u8(103), u8(32), u8(119), u8(114), u8(105), u8(116), u8(97), u8(98), u8(108), u8(101)}; loan_read(m) { |x| failf(data, array_span(x)) }; return i32(55); } else { unit };
                if (sock == i32(-1)) { return i32(55); } else { unit };
                let ev = writable(sock, if (left == i64(0)) { i64(500) } else { left });
                if (ev < i32(0)) { let m = Array<u8,53>{u8(91), u8(87), u8(83), u8(93), u8(32), u8(69), u8(114), u8(114), u8(111), u8(114), u8(32), u8(119), u8(104), u8(105), u8(108), u8(101), u8(32), u8(119), u8(97), u8(105), u8(116), u8(105), u8(110), u8(103), u8(32), u8(102), u8(111), u8(114), u8(32), u8(115), u8(111), u8(99), u8(107), u8(101), u8(116), u8(32), u8(98), u8(101), u8(99), u8(111), u8(109), u8(105), u8(110), u8(103), u8(32), u8(119), u8(114), u8(105), u8(116), u8(97), u8(98), u8(108), u8(101)}; loan_read(m) { |x| failf(data, array_span(x)) }; return i32(55); } else { unit };
            } else { unit };
            continue(to);
        } else { return i32(0); }
    }
}
fn send_raw(data: Option<ptr<Easy>>, buffer: span<read,u8>, d: ref<read,LifetimeDomain>) -> i32 {
    match data { None => { i32(0) }, Some(p) => { let e = ref_from_ptr(write, p, d); go(e, buffer) }, }
}
fn main() -> unit {
    match try_allocate_one<Easy>() { None => { unit }, Some(g) => {
        let OneBacking { allocation, raw } = g;
        let d = lifetime_domain();
        let p = loan_read(d) { |s| initialize(into_slot<Easy>(raw), Easy { sock: i32(3), left: i64(0) }, s) };
        let t = Array<u8,5>{u8(1), u8(2), u8(3), u8(4), u8(5)};
        let r = loan_read(d) { |s| loan_read(t) { |b| send_raw(Option<ptr<Easy>>::Some(p), array_span(b), s) } };
        assert(r == i32(0));
        let y = loan_read(d) { |s| loan_read(t) { |b| send_raw(Option<ptr<Easy>>::None, array_span(b), s) } };
        assert(y == i32(0));
        let e = loan_exclusive_read(d) { |z| destroy(p, z) };
        deallocate(allocation, erase_slot<Easy>(e));
        finalize_domain(d);
        unit }, }
}
