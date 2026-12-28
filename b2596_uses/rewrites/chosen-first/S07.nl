fn power_mod(base: u32, exponent: u32, m: u32) -> u32 {
    if (m <= u32(1)) { return u32(0); } else { };
    if (exponent == u32(0)) { return u32(1); } else { };
    let half = power_mod(base, exponent / u32(2), m);
    let square = multiply_mod(half, half, m);
    if (exponent % u32(2) == u32(0)) { square } else { multiply_mod(square, base % m, m) }
}
fn reduce(f: Fraction) -> Fraction {
    let common = loop (a = f@top, b = f@bottom) {
        if (b == u64(0)) { break a; } else { continue(b, a % b); }
    };
    if (common <= u64(1)) { return f; } else { };
    let Fraction { top, bottom } = f;
    Fraction { top: top / common, bottom: bottom / common }
}
