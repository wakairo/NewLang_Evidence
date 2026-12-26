sum Slot { Empty, Filled(u32), }

fn refresh(cell: ref<write,Slot>, x: u32) -> u32 {
    let before = match cell {
        Empty => { u32(0) },
        Filled(value) => {
            store(cell, Slot::Filled(x));
            let seen = read(value);
            seen
        },
    };
    store(cell, Slot::Filled(x));
    before
}
