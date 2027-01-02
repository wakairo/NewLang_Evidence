struct Node { next: Option<ptr<Node>>, payload: u8, }
fn choose(keep: bool, first: OneBacking, second: OneBacking) -> OneBacking { if (keep) { let OneBacking { allocation, raw } = second; deallocate(allocation, raw); return first; } else { let OneBacking { allocation, raw } = first; deallocate(allocation, raw); return second; } }
fn step(keep: bool) -> unit {
    match try_allocate_one<Node>() {
        None => { unit },
        Some(first) => { match try_allocate_one<Node>() {
            None => { let OneBacking { allocation, raw } = first; deallocate(allocation, raw); unit },
            Some(second) => { let picked = choose(keep, first, second); let OneBacking { allocation, raw } = picked; deallocate(allocation, raw); unit },
        } },
    };
    match try_allocate_one<Node>() {
        None => { unit },
        Some(first) => { match try_allocate_one<Node>() {
            None => { let OneBacking { allocation, raw } = first; deallocate(allocation, raw); unit },
            Some(second) => { let picked = choose(keep, first, second); let OneBacking { allocation, raw } = picked; deallocate(allocation, raw); unit },
        } },
    }
}
fn main() -> unit { step(true); unit }
