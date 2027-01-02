fn set_marker(actual: ref<write,u32>) -> unit {
    store(actual, u32(35))
}

export(c) fn r_observe(flag: bool) -> u32 {
    let marker = u32(21);
    if (flag) {
        loan_read(marker) { |actual| set_marker(actual) }; u32(15)
    } else {
        u32(15)
    }
}
