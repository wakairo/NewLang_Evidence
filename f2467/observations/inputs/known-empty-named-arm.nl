sum Keeper { Empty, Full(LifetimeDomain), }

fn main() -> unit {
    let packed = Keeper::Empty;
    let seen = loan_read(packed) { |whole|
        match whole {
            Empty => { u8(43) },
            Full(unreached) => { u8(7) },
        }
    };
    assert(seen == u8(43));
    match packed {
        Empty => { unit },
        Full(owner) => { finalize_domain(owner) },
    }
}
