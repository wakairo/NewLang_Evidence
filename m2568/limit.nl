// 正しいのに、証明の探索の上限で断られる例（main ba1dbf77）。limit_ok.nl のように、確かめを2つに分けると通る。
fn get8(s: span<read,u8>, i: usize) -> u8 {
    let n = len(s);
    assert(i < n);
    read(element(s, i))
}
fn get32(s: span<read,u8>, i: usize) -> u32 {
    let n = len(s);
    assert(n >= usize(4));
    let maximum = n - usize(4);
    assert(i <= maximum);
    let a = u32(get8(s, i));
    let j1 = i + usize(1);
    let b = u32(get8(s, j1));
    let j2 = i + usize(2);
    let c = u32(get8(s, j2));
    let j3 = i + usize(3);
    let d = u32(get8(s, j3));
    let b1 = b << usize(8);
    let c1 = c << usize(16);
    let d1 = d << usize(24);
    let ab = a + b1;
    let abc = ab + c1;
    abc + d1
}
fn get64(s: span<read,u8>, i: usize) -> u64 {
    let n = len(s);
    assert(n >= usize(8));
    let maximum = n - usize(8);
    assert(i <= maximum);
    let a = u64(get32(s, i));
    let j = i + usize(4);
    let b = u64(get32(s, j));
    let shifted = b << usize(32);
    a + shifted
}
fn f(p: span<read,u8>, q: span<read,u8>, at: usize, k: usize) -> u64 {
    if (at >= len(p)) { return u64(0); } else { unit };
    let i = at + usize(1);
    if ({ len(p) - i } < usize(9)) { return u64(0); } else { unit };
    let a = get8(p, i);
    let y32 = get32(p, i + usize(2));
    if (y32 > u32(5000)) { return u64(0); } else { unit };
    let j = usize(a) * usize(9);
    let x = get64(q, j + usize(3));
    let y = u64(y32);
    let room = u64(900000) - y;
    assert(x <= room);
    x + y
}
