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
                    let OneBacking { allocation, raw } = first;
                    let first_owner = allocation;
                    let first_raw = raw;
                    {
                        let OneBacking { allocation, raw } = second;
                        deallocate(first_owner, raw);
                    };
                    unit
                },
            }
        },
    }
}
