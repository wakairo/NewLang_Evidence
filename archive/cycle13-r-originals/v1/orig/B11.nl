struct Frac { num: u32, den: u32 }

fn gcd(x: u32, y: u32) -> u32 {
    loop (a = x, b = y) {
        if (b == u32(0)) {
            break a;
        } else {
            continue(b, a % b);
        }
    }
}

fn reduce(f: Frac) -> Frac {
    let Frac { num, den } = f;
    let g = gcd(num, den);
    if (g == u32(0)) {
        f
    } else {
        Frac { num: num / g, den: den / g }
    }
}
fn main() -> unit {
    let q0 = reduce(Frac { num: u32(84), den: u32(36) });
    let n0 = q0@num;
    let d0 = q0@den;
    assert(n0 == u32(7));
    assert(d0 == u32(3));
    let q1 = reduce(Frac { num: u32(0), den: u32(5) });
    let n1 = q1@num;
    let d1 = q1@den;
    assert(n1 == u32(0));
    assert(d1 == u32(1));
    let q2 = reduce(Frac { num: u32(0), den: u32(0) });
    let n2 = q2@num;
    let d2 = q2@den;
    assert(n2 == u32(0));
    assert(d2 == u32(0));
    let q3 = reduce(Frac { num: u32(4294967295), den: u32(65535) });
    let n3 = q3@num;
    let d3 = q3@den;
    assert(n3 == u32(65537));
    assert(d3 == u32(1));
    unit
}
