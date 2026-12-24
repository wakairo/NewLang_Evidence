fn main() -> unit {
    let holding = match try_allocate_one<u16>() {
        Some(payload) => { payload },
        None => { return unit; },
    };
    let OneBacking { allocation, raw } = holding;
    deallocate(allocation, raw)
}
