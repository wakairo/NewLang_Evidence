struct Point { x: usize, y: usize }

fn step(state: m32) -> m32 {
    state * m32(1103515245) + m32(12345)
}

fn coordinate(state: m32) -> usize {
    usize(state) / usize(65536) % usize(1000)
}

fn inside(p: Point) -> bool {
    if (p@x < usize(1000) && p@y < usize(1000)) {
        p@x * p@x + p@y * p@y < usize(1000000)
    } else { false }
}

fn hits(seed: m32, rounds: usize) -> usize {
    loop (i = usize(0), state = seed, count = usize(0)) {
        if (i < rounds) {
            let first = step(state);
            let second = step(first);
            let point = Point { x: coordinate(first), y: coordinate(second) };
            assert(count <= i);
            let next = if (inside(point)) { count + usize(1) } else { count };
            continue(i + usize(1), second, next);
        } else { break count; }
    }
}

fn main() -> unit {
    let first = step(m32(1));
    assert(first == m32(1103527590));
    let x = coordinate(first);
    assert(x == usize(838));
    let wrapped = step(m32(4294967295));
    assert(wrapped == m32(3191464396));
    let none = hits(m32(1), usize(0));
    assert(none == usize(0));
    let many = hits(m32(1), usize(1000));
    assert(many > usize(740) && many < usize(830));
}
