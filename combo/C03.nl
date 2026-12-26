struct Dot { x: u8, y: u8 }
sum Shape { Point(Dot), Ball(u8), Nothing, }
sum Event { Draw(Shape), Quit, }
fn decode(k: u8, v: u8) -> Event {
    if (k == u8(0)) { Event::Quit } else {
        if (k == u8(1)) { Event::Draw(Shape::Point(Dot { x: v, y: k })) } else {
            if (k == u8(2)) { Event::Draw(Shape::Ball(v)) } else { Event::Draw(Shape::Nothing) }
        }
    }
}
fn bump(e: Event) -> usize {
    let seen = loan_write(e) { |w|
        match w {
            Quit => { usize(0) },
            Draw(shape) => {
                match shape {
                    Point(d) => {
                        let old = replace(d, Dot { x: u8(9), y: u8(8) });
                        usize(old@x)
                    },
                    Ball(r) => {
                        store(r, u8(7));
                        usize(1)
                    },
                    Nothing => { usize(2) },
                }
            },
        }
    };
    let after = match e {
        Quit => { usize(100) },
        Draw(shape) => {
            match shape {
                Point(d) => { usize(d@x) + usize(d@y) },
                Ball(r) => { usize(r) },
                Nothing => { usize(300) },
            }
        },
    };
    add_cap(if (seen <= usize(255)) { seen * usize(1000) } else { usize(0) }, after)
}
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    if (len(s) > usize(0)) { bump(decode(read(element(s, usize(0))), x)) } else { bump(Event::Quit) }
}
