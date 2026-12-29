fn f(s: span<read,u32>) -> u32 {
    loop (i = usize(0), t = u32(0)) {
        if (i < len(s)) { continue(i + usize(1), t + read(element(s, i))); } else { break t; }
    }
}
