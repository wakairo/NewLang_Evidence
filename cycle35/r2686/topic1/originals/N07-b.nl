fn unguarded_quotient(flag: bool) -> u32 {
    let divisor = if (flag) {
        u32(0)
    } else {
        u32(3)
    };
    u32(129) / divisor
}

export(c) fn r_observe(flag: bool) -> u32 {
    unguarded_quotient(flag)
}
