fn adler_join(a: u64, b: u64) -> u64 {
    let lo = a % u64(65521);
    let hi = b % u64(65521);
    let up = hi * u64(65536);
    lo + up
}

fn adler_tail(s: span<read,u8>, from: usize, a: u64, b: u64) -> u64 {
    loop (i = from, pa = a, pb = b) {
        if (i < len(s)) {
            let a0 = if (pa > u64(4294967295)) { pa % u64(65521) } else { pa };
            let b0 = if (pb > u64(4294967295)) { pb % u64(65521) } else { pb };
            let x = u64(read(element(s, i)));
            let a1 = a0 + x;
            let b1 = b0 + a1;
            continue(i + usize(1), a1, b1);
        } else {
            return adler_join(pa, pb);
        }
    }
}

struct Sums { a: u64, b: u64 }

fn step(s: span<read,u8>, i: usize, p: Sums) -> Sums {
    let Sums { a, b } = p;
    let x = if (i < len(s)) { u64(read(element(s, i))) } else { u64(0) };
    let a0 = if (a >= u64(1099511627776)) { a % u64(65521) } else { a };
    let b0 = if (b >= u64(1099511627776)) { b % u64(65521) } else { b };
    let a1 = a0 + x;
    let b1 = b0 + a1;
    Sums { a: a1, b: b1 }
}

fn adler_blocks(s: span<read,u8>, a: u64, b: u64) -> u64 {
    loop (i = usize(0), pa = a, pb = b) {
        if (i > len(s)) { return u64(0); } else { unit };
        let left = len(s) - i;
        if (left >= usize(16)) {
            let a0 = if (pa > u64(4294967295)) { pa % u64(65521) } else { pa };
            let b0 = if (pb > u64(4294967295)) { pb % u64(65521) } else { pb };
            let p0 = step(s, i, Sums { a: a0, b: b0 });
            let p1 = step(s, i + usize(1), p0);
            let p2 = step(s, i + usize(2), p1);
            let p3 = step(s, i + usize(3), p2);
            let p4 = step(s, i + usize(4), p3);
            let p5 = step(s, i + usize(5), p4);
            let p6 = step(s, i + usize(6), p5);
            let p7 = step(s, i + usize(7), p6);
            let p8 = step(s, i + usize(8), p7);
            let p9 = step(s, i + usize(9), p8);
            let p10 = step(s, i + usize(10), p9);
            let p11 = step(s, i + usize(11), p10);
            let p12 = step(s, i + usize(12), p11);
            let p13 = step(s, i + usize(13), p12);
            let p14 = step(s, i + usize(14), p13);
            let p15 = step(s, i + usize(15), p14);
            let Sums { a: a1, b: b1 } = p15;
            let j = i + usize(16);
            continue(j, a1, b1);
        } else { return adler_tail(s, i, pa, pb); }
    }
}
fn adler_some(s: span<read,u8>, adler: u64) -> u64 {
    let a = adler % u64(65536);
    let hi = adler >> usize(16);
    let b = hi % u64(65536);
    if (len(s) == usize(1)) {
        let x = u64(read(element(s, usize(0))));
        let a1 = a + x;
        let a2 = if (a1 >= u64(65521)) { a1 - u64(65521) } else { a1 };
        let b1 = b + a2;
        let b2 = if (b1 >= u64(65521)) { b1 - u64(65521) } else { b1 };
        let up = b2 * u64(65536);
        return a2 + up;
    } else { unit };
    if (len(s) < usize(16)) { return adler_tail(s, usize(0), a, b); } else { unit };
    adler_blocks(s, a, b)
}

fn adler32_s(adler: u64, s: span<read,u8>) -> u64 { adler_some(s, adler) }

fn main() -> unit {
    let t = Array<u8,40>{u8(3), u8(10), u8(17), u8(24), u8(31), u8(38), u8(45), u8(52), u8(59), u8(66), u8(73), u8(80), u8(87), u8(94), u8(101), u8(108), u8(115), u8(122), u8(129), u8(136), u8(143), u8(150), u8(157), u8(164), u8(171), u8(178), u8(185), u8(192), u8(199), u8(206), u8(213), u8(220), u8(227), u8(234), u8(241), u8(248), u8(255), u8(6), u8(13), u8(20)};
    let x = loan_read(t) { |p| adler32_s(u64(1), array_span(p)) };
    assert(x == u64(659493581));
    unit
}
