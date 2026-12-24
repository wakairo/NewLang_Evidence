fn main() -> unit {
    let holding = match try_allocate_one<u16>() {
        None => { return unit; },
        Some(payload) => { payload },
    };
    let OneBacking { allocation, raw } = holding;
    deallocate(allocation, raw)
}
