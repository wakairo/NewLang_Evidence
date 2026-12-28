struct Slot { key: u32, count: u32 }

fn home(key: u32, size: usize) -> usize {
    if (size == usize(0)) { usize(0) } else { usize(m32(usize(key)) * m32(2654435761)) % size }
}

fn find(slots: span<read,Slot>, key: u32) -> Option<usize> {
    let size = len(slots);
    if (size == usize(0)) { return Option<usize>::None; } else { };
    loop (tries = usize(0), at = home(key, size)) {
        if (tries < size && at < size) {
            let slot = read(element(slots, at));
            if (slot@count == u32(0) || slot@key == key) {
                break Option<usize>::Some(at);
            } else {
                continue(tries + usize(1), { at + usize(1) } % size);
            }
        } else { break Option<usize>::None; }
    }
}

fn add(slots: span<write,Slot>, key: u32) -> bool {
    match find(slots, key) {
        None => { false },
        Some(at) => {
            assert(at < len(slots));
            let old = read(element(slots, at));
            if (old@count == u32(4294967295)) { false } else {
                store(element(slots, at), Slot { key: key, count: old@count + u32(1) });
                true
            }
        },
    }
}

fn count_of(slots: span<read,Slot>, key: u32) -> u32 {
    match find(slots, key) {
        None => { u32(0) },
        Some(at) => {
            assert(at < len(slots));
            let slot = read(element(slots, at));
            slot@count
        },
    }
}

fn add_all(slots: span<write,Slot>, keys: span<read,u32>) -> usize {
    loop (i = usize(0), refused = usize(0)) {
        if (i < len(keys)) {
            assert(refused <= i);
            if (add(slots, read(element(keys, i)))) {
                continue(i + usize(1), refused);
            } else { continue(i + usize(1), refused + usize(1)); }
        } else { break refused; }
    }
}

fn main() -> unit {
    let keys = Array<u32,10>{u32(7), u32(100), u32(7), u32(42), u32(100), u32(7), u32(13), u32(99), u32(42), u32(55)};
    match try_heap_array<Slot>(usize(5)) {
        None => { assert(false); },
        Some(slots) => {
            let refused = loan_write(slots) { |w| loan_read(keys) { |k| add_all(array_span(w), array_span(k)) } };
            assert(refused == usize(1));
            let sevens = loan_read(slots) { |r| count_of(array_span(r), u32(7)) };
            let hundreds = loan_read(slots) { |r| count_of(array_span(r), u32(100)) };
            let lost = loan_read(slots) { |r| count_of(array_span(r), u32(55)) };
            assert(sevens == u32(3) && hundreds == u32(2) && lost == u32(0));
            release_heap(slots);
        },
    }
}
