struct Cell { link: Option<ptr<Cell>>, datum: u8, }

fn main() -> unit {
    match try_allocate_one<Cell>() {
        None => { unit },
        Some(first) => {
            match try_allocate_one<Cell>() {
                None => {
                    let OneBacking { allocation, raw } = first;
                    deallocate(allocation, raw);
                    unit
                },
                Some(second) => {
                    let choose_first = usize(11) == usize(12);
                    let picked = if (choose_first) {
                        let OneBacking { allocation, raw } = second;
                        deallocate(allocation, raw);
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
