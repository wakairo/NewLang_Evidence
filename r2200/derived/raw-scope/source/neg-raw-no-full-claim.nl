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
                    {
                        let OneBacking { allocation, raw } = first;
                        deallocate(allocation, raw);
                    };
                    let OneBacking { allocation, raw } = second;
                    let slot = into_slot<Cell>(raw);
                    deallocate(allocation, slot);
                    unit
                },
            }
        },
    }
}
