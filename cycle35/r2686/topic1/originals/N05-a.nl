export(c) fn r_observe(flag: bool) -> u32 {
    let marker = u32(21);
    if (flag) {
        loan_read(marker) { |actual| store(actual, u32(35)) }; u32(15)
    } else {
        u32(15)
    }
}
