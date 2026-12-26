sum Slot { Free, Used(u32), }

fn add(slot: ref<write,Slot>, n: u32) -> bool {
    match slot {
        Free => { false },
        Used(v) => {
            let old = read(v);
            if (old < u32(1000) && n < u32(1000)) { store(v, old + n); true } else { false }
        },
    }
}

fn main() -> unit {
    let slot = Slot::Used(u32(3));
    let ok = loan_write(slot) { |w| add(w, u32(4)) };
    let n = match slot { Free => { u32(0) }, Used(v) => { v }, };
    assert(ok);
    assert(n == u32(7))
}
