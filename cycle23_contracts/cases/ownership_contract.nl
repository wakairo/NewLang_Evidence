sum Disposition { Released, Keep(HeapArray<u8>), }

fn settle(data: HeapArray<u8>, keep: bool) -> Disposition {
    if (keep) {
        Disposition::Keep(data)
    } else {
        release_heap(data);
        Disposition::Released
    }
}

fn try_settle(keep: bool) -> bool {
    match try_heap_array<u8>(usize(3)) {
        None => { false },
        Some(data) => {
            match settle(data, keep) {
                Released => { !keep },
                Keep(original) => {
                    let length = loan_read(original) { |r| len(array_span(r)) };
                    release_heap(original);
                    keep && length == usize(3)
                },
            }
        },
    }
}

fn main() -> unit {
    let retained = try_settle(true);
    let released = try_settle(false);
    assert(retained && released);
}
