sum Machine { Idle, Holding(u32), SoldOut, }
sum Event { Coin(u32), Choose(u8), Cancel, }
struct Totals { stock: u32, sales: u32, returned: u32 }

fn price(item: u8) -> Option<u32> {
    if (item == u8(1)) { Option<u32>::Some(u32(120)) } else {
        if (item == u8(2)) { Option<u32>::Some(u32(150)) } else { Option<u32>::None }
    }
}

fn insert_coin(m: ref<write,Machine>, value: u32) -> u32 {
    match read(m) {
        Idle => { store(m, Machine::Holding(value)); u32(0) },
        SoldOut => { value },
        Holding(credit) => {
            if (credit <= u32(1000) && value <= u32(1000)) {
                store(m, Machine::Holding(credit + value));
                u32(0)
            } else { value }
        },
    }
}

fn choose(m: ref<write,Machine>, totals: ref<write,Totals>, item: u8) -> u32 {
    let cost = match price(item) { None => { return u32(0); }, Some(p) => { p }, };
    let credit = match m { Idle => { u32(0) }, SoldOut => { u32(0) }, Holding(c) => { read(c) }, };
    if (credit < cost) { return u32(0); } else { };
    let stock = read(totals@stock);
    if (stock == u32(0)) { return u32(0); } else { };
    store(totals@stock, stock - u32(1));
    let sales = read(totals@sales);
    assert(sales < u32(1000000) && cost < u32(1000000));
    store(totals@sales, sales + cost);
    store(m, if (stock == u32(1)) { Machine::SoldOut } else { Machine::Idle });
    credit - cost
}

fn cancel(m: ref<write,Machine>) -> u32 {
    match read(m) {
        Idle => { u32(0) },
        SoldOut => { u32(0) },
        Holding(credit) => { store(m, Machine::Idle); credit },
    }
}

fn step(m: ref<write,Machine>, totals: ref<write,Totals>, event: Event) -> unit {
    let back = match event {
        Coin(value) => { insert_coin(m, value) },
        Choose(item) => { choose(m, totals, item) },
        Cancel => { cancel(m) },
    };
    let returned = read(totals@returned);
    assert(returned < u32(1000000) && back < u32(1000000));
    store(totals@returned, returned + back);
}

fn main() -> unit {
    let machine = Machine::Idle;
    let totals = Totals { stock: u32(2), sales: u32(0), returned: u32(0) };
    let events = Array<Event,8>{
        Event::Coin(u32(100)),
        Event::Choose(u8(1)),
        Event::Coin(u32(50)),
        Event::Choose(u8(1)),
        Event::Coin(u32(500)),
        Event::Cancel,
        Event::Coin(u32(150)),
        Event::Choose(u8(2))
    };
    loan_write(machine) { |m| loan_write(totals) { |t| loan_read(events) { |r|
        let all = array_span(r);
        loop (i = usize(0)) {
            if (i < len(all)) { step(m, t, read(element(all, i))); continue(i + usize(1)); } else { break unit; }
        }
    } } };
    assert(totals@stock == u32(0));
    assert(totals@sales == u32(270));
    assert(totals@returned == u32(530));
    let late = loan_write(machine) { |m| insert_coin(m, u32(10)) };
    assert(late == u32(10));
}
