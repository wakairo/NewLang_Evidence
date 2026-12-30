sum Pass { Empty, Left(LifetimeDomain), Right(LifetimeDomain), }
fn witness(mark: u8) -> u8 {
    match try_allocate_one<u8>() {
        None => { u8(0) },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            deallocate(allocation, raw);
            mark
        },
    }
}

fn exercise_left() -> u8 {
    let t = Pass::Left(lifetime_domain());
    match t {
        Empty => { witness(u8(17)) },
        Left(left) => { finalize_domain(left); witness(u8(31)) },
        Right(right) => {
            finalize_domain(right);
            let fresh = lifetime_domain();
            finalize_domain(fresh);
            witness(u8(41))
        },
    }
}
fn exercise_right() -> u8 {
    let t = Pass::Right(lifetime_domain());
    match t {
        Right(right) => { finalize_domain(right); witness(u8(43)) },
        Empty => { witness(u8(12)) },
        Left(left) => { finalize_domain(left); witness(u8(33)) },
    }
}
fn exercise_empty() -> u8 {
    let t = Pass::Empty;
    match t {
        Left(left) => { finalize_domain(left); witness(u8(53)) },
        Empty => { witness(u8(63)) },
        Right(right) => { finalize_domain(right); witness(u8(73)) },
    }
}
fn main() -> unit {
    let a = exercise_left();
    let b = exercise_right();
    let c = exercise_empty();
    assert(a == u8(31) || a == u8(0));
    assert(b == u8(43) || b == u8(0));
    assert(c == u8(63) || c == u8(0))
}
