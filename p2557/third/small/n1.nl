fn sum(a: ref<read,Array<Array<u32,3>,3>>) -> u32 {
    loop (i = usize(0), t = u32(0)) {
        if (i >= usize(3)) { return t; } else { unit };
        let row = loop (j = usize(0), r = u32(0)) {
            if (j >= usize(3)) { break r; } else { unit };
            let line = read(element(array_span(a), i));
            let x = loan_read(line) { |l| read(element(array_span(l), j)) };
            if (r > u32(1000) || x > u32(1000)) { break r; } else { unit };
            continue(j + usize(1), r + x);
        };
        if (t > u32(100000) || row > u32(100000)) { return t; } else { unit };
        continue(i + usize(1), t + row);
    }
}
fn sort(a: ref<write,Array<u8,6>>) -> unit {
    let s = array_span(a);
    loop (i = usize(0)) {
        if (i >= len(s)) { break unit; } else { unit };
        loop (j = usize(0)) {
            let k = j + usize(1);
            if (k >= len(s)) { break unit; } else { unit };
            let x = read(element(s, j)); let y = read(element(s, k));
            if (x > y) { store(element(s, j), y); store(element(s, k), x); } else { unit };
            continue(k);
        };
        continue(i + usize(1));
    }
}
fn primes(n: u32) -> u32 {
    loop (i = u32(2), c = u32(0)) {
        if (i >= n || c > u32(1000)) { break c; } else { unit };
        let prime = loop (d = u32(2)) {
            if (d >= i) { break true; } else { unit };
            let q = i % d; if (q == u32(0)) { break false; } else { unit };
            continue(d + u32(1));
        };
        continue(i + u32(1), if (prime) { c + u32(1) } else { c });
    }
}
fn inloan() -> u32 {
    let a = Array<u8,4>{u8(0), u8(0), u8(0), u8(0)};
    loop (i = u8(0)) {
        if (i >= u8(3)) { break unit; } else { unit };
        loan_write(a) { |w| let s = array_span(w);
            loop (k = usize(0)) {
                if (k >= len(s)) { break unit; } else { unit };
                let old = read(element(s, k));
                if (old < u8(100)) { store(element(s, k), old + u8(2)); } else { unit };
                continue(k + usize(1));
            } };
        continue(i + u8(1));
    };
    let x = loan_read(a) { |r| read(element(array_span(r), usize(3))) };
    u32(x)
}
fn main() -> unit {
    let r1 = Array<u32,3>{u32(1), u32(2), u32(3)};
    let m = Array<Array<u32,3>,3>{r1, r1, r1};
    let t = loan_read(m) { |r| sum(r) }; assert(t == u32(18));
    let b = Array<u8,6>{u8(5), u8(3), u8(9), u8(1), u8(7), u8(3)};
    loan_write(b) { |w| sort(w) };
    let x = loan_read(b) { |r| read(element(array_span(r), usize(0))) }; assert(x == u8(1));
    let y = loan_read(b) { |r| read(element(array_span(r), usize(5))) }; assert(y == u8(9));
    let p = primes(u32(30)); assert(p == u32(10));
    let q = inloan(); assert(q == u32(6));
}
