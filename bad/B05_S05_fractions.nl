struct Fraction { num: u32, den: u32 }

fn gcd(a: u64, b: u64) -> u64 {
    loop (x = a, y = b) {
        if (x == u64(0)) { break x; } else { continue(y, x % y); }
    }
}

fn reduce(num: u64, den: u64) -> Option<Fraction> {
    let g = gcd(num, den);
    if (den == u64(0) || g == u64(0)) { return Option<Fraction>::None; } else { };
    let n = num / g;
    let d = den / g;
    if (n <= u64(4294967295) && d <= u64(4294967295)) {
        Option<Fraction>::Some(Fraction { num: u32(n), den: u32(d) })
    } else {
        Option<Fraction>::None
    }
}

fn add(a: Fraction, b: Fraction) -> Option<Fraction> {
    let left = u64(a@num) * u64(b@den);
    let right = u64(b@num) * u64(a@den);
    if (left <= u64(18446744073709551615) - right) {
        reduce(left + right, u64(a@den) * u64(b@den))
    } else {
        Option<Fraction>::None
    }
}

fn multiply(a: Fraction, b: Fraction) -> Option<Fraction> {
    reduce(u64(a@num) * u64(b@num), u64(a@den) * u64(b@den))
}

fn harmonic(n: u32) -> Option<Fraction> {
    loop (k = u32(1), total = Fraction { num: u32(0), den: u32(1) }) {
        if (k <= n && k < u32(1000)) {
            match add(total, Fraction { num: u32(1), den: k }) {
                None => { return Option<Fraction>::None; },
                Some(next) => { continue(k + u32(1), next); },
            }
        } else { break Option<Fraction>::Some(total); }
    }
}

fn is(value: Option<Fraction>, num: u32, den: u32) -> bool {
    match value {
        None => { false },
        Some(f) => { f@num == num && f@den == den },
    }
}

fn main() -> unit {
    let a = is(add(Fraction { num: u32(1), den: u32(6) }, Fraction { num: u32(3), den: u32(10) }), u32(7), u32(15));
    assert(a);
    let b = is(multiply(Fraction { num: u32(4), den: u32(9) }, Fraction { num: u32(3), den: u32(8) }), u32(1), u32(6));
    assert(b);
    let c = is(harmonic(u32(10)), u32(7381), u32(2520));
    assert(c);
    let broken = match add(Fraction { num: u32(1), den: u32(0) }, Fraction { num: u32(1), den: u32(2) }) {
        None => { true },
        Some(f) => { false },
    };
    assert(broken);
}
