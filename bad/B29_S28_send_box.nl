struct Parcel { data: HeapArray<u8>, size: usize }
struct Outbox { store_room: HeapArray<u8>, used: usize, sent: u32 }
sum Delivery { Accepted(usize), Refused(Parcel), }

fn end_parcel(p: Parcel) -> unit {
    let Parcel { data, size } = p;
    release_heap(data)
}

fn new_parcel(size: usize, fill: u8) -> Option<Parcel> {
    match try_heap_array<u8>(size) {
        None => { Option<Parcel>::None },
        Some(data) => {
            loan_write(data) { |w|
                let bytes = array_span(w);
                loop (i = usize(0)) {
                    if (i < len(bytes)) { store(element(bytes, i), fill); continue(i + usize(1)); } else { break unit; }
                }
            };
            Option<Parcel>::Some(Parcel { data: data, size: size })
        },
    }
}

fn hand_over(box: ref<write,Outbox>, p: Parcel) -> Delivery {
    let used = read(box@used);
    let stored = loan_read(p@data) { |r|
        let from = array_span(r);
        let room = array_span(box@store_room);
        if (used <= len(room) && len(from) <= len(room) - used) {
            copy_elements(subspan(room, used, len(from)), from);
            store(box@used, used + len(from));
            true
        } else { false }
    };
    if (stored) {
        let sent = read(box@sent);
        assert(sent < u32(1000000));
        store(box@sent, sent + u32(1));
        end_parcel(p);
        Delivery::Accepted(used)
    } else {
        end_parcel(p);
        Delivery::Refused(p)
    }
}

fn send(box: ref<write,Outbox>, size: usize, fill: u8) -> usize {
    match new_parcel(size, fill) {
        None => { usize(9000) },
        Some(p) => {
            match hand_over(box, p) {
                Accepted(at) => { at },
                Refused(back) => {
                    let kept = back@size;
                    end_parcel(back);
                    if (kept < usize(100)) { kept + usize(500) } else { usize(9001) }
                },
            }
        },
    }
}

fn main() -> unit {
    match try_heap_array<u8>(usize(16)) {
        None => { assert(false); },
        Some(room) => {
            let box = Outbox { store_room: room, used: usize(0), sent: u32(0) };
            let a = loan_write(box) { |w| send(w, usize(10), u8(1)) };
            let b = loan_write(box) { |w| send(w, usize(7), u8(2)) };
            let c = loan_write(box) { |w| send(w, usize(6), u8(3)) };
            assert(a == usize(0) && b == usize(507) && c == usize(10));
            let byte_at_ten = loan_read(box) { |r|
                let all = array_span(r@store_room);
                if (usize(10) < len(all)) { read(element(all, usize(10))) } else { u8(0) }
            };
            assert(byte_at_ten == u8(3));
            assert(box@sent == u32(2));
            let Outbox { store_room, used, sent } = box;
            release_heap(store_room);
        },
    }
}
