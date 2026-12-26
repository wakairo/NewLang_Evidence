extern(c) type port_t;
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
