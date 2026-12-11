struct Node { next: Option<ptr<Node>>, payload: u8, }

fn main() -> unit {
    match try_allocate_one<Node>() {
        None => { unit },
        Some(first) => {
            match try_allocate_one<Node>() {
                None => {
                let OneBacking { allocation, raw } = first;
                deallocate(allocation, raw);
                unit
                },
                Some(second) => {
                let keep_first = true;
                let picked = if (keep_first) {
                    let OneBacking { allocation: a2, raw: r2 } = second;
                    let OneBacking { allocation: a1, raw: r1 } = first;
                    deallocate(a2, r1);
                    first
                } else {
                    let OneBacking { allocation, raw } = first;
                    deallocate(allocation, raw);
                    second
                };
                let OneBacking { allocation, raw } = picked;
                deallocate(allocation, raw);
                unit
                },
            }
        },
    }
}
