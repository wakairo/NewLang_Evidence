fn sequence(stop: bool) -> unit {
    let initial = try_allocate_one<u8>();
    let carried = initial;
    match try_allocate_one<u16>() {
        None => { unit },
        Some(other) => {
            let OneBacking { allocation, raw } = other;
            deallocate(allocation, raw)
        },
    };
    if (stop) { return unit; } else { unit };
    let ready = carried;
    match ready {
        None => { unit },
        Some(original) => {
            let OneBacking { allocation, raw } = original;
            deallocate(allocation, raw)
        },
    }
}
fn main() -> unit { sequence(true) }
