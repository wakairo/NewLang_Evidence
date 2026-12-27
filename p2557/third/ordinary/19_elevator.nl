sum State { Idle, Up(i32), Down(i32), Doors(u32), }
struct Car { floor: i32, moved: u32 }
fn abs(x: i32) -> i32 { if (x < i32(0)) { if (x == i32(-2147483648)) { i32(2147483647) } else { i32(0) - x } } else { x } }
fn step(st: State, car: ref<write,Car>, want: i32) -> State {
    let at = read(car@floor);
    match st {
        Idle => { if (want > at) { State::Up(want) } else { if (want < at) { State::Down(want) } else { State::Doors(u32(3)) } } },
        Up(goal) => {
            if (at >= goal) { State::Doors(u32(3)) } else {
                store(car@floor, at + i32(1));
                let m = read(car@moved);
                if (m < u32(4000000000)) { store(car@moved, m + u32(1)); } else { unit };
                State::Up(goal)
            }
        },
        Down(goal) => {
            if (at <= goal) { State::Doors(u32(3)) } else { store(car@floor, at - i32(1)); State::Down(goal) }
        },
        Doors(left) => { if (left == u32(0)) { State::Idle } else { State::Doors(left - u32(1)) } },
    }
}
fn ride(car: ref<write,Car>, want: i32) -> u32 {
    loop (st = State::Idle, n = u32(0)) {
        if (n >= u32(100)) { return n; } else { unit };
        let next = step(st, car, want);
        match next {
            Idle => { return n; },
            Up(g) => { continue(State::Up(g), n + u32(1)); },
            Down(g) => { continue(State::Down(g), n + u32(1)); },
            Doors(d) => { continue(State::Doors(d), n + u32(1)); },
        }
    }
}
fn main() -> unit {
    let car = Car { floor: i32(0), moved: u32(0) };
    let n = loan_write(car) { |w| ride(w, i32(3)) };
    let f = car@floor;
    assert(f == i32(3));
    assert(n == u32(8));
}
