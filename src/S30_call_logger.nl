extern(c, struct journal) type Journal;
unchecked extern(c) fn journal_add(j: ref<write,Journal>, code: u32, text: span<read,u8>) -> i32;
unchecked extern(c) fn journal_count(j: ref<read,Journal>) -> u32;

fn report(j: ref<write,Journal>, code: u32, amount: u32) -> bool {
    let digits = Array<u8,3>{u8(48), u8(48), u8(48)};
    if (amount > u32(999)) { return false; } else { };
    loan_write(digits) { |w|
        let d = array_span(w);
        store(element(d, usize(0)), u8(amount / u32(100)) + u8(48));
        store(element(d, usize(1)), u8(amount / u32(10) % u32(10)) + u8(48));
        store(element(d, usize(2)), u8(amount % u32(10)) + u8(48));
    };
    let status = loan_read(digits) { |r| journal_add(j, code, array_span(r)) };
    status == i32(0)
}

export(c) fn summarize_sales(nonnull j: ref<write,Journal>, nonnull sales: span<read,u32>) -> u32 {
    loop (i = usize(0), total = u32(0)) {
        if (i < len(sales)) {
            let amount = read(element(sales, i));
            if (total > u32(1000000) || amount > u32(1000000)) { break u32(0); } else { };
            if (report(j, u32(i % usize(1000)), amount)) {
                continue(i + usize(1), total + amount);
            } else { continue(i + usize(1), total); }
        } else {
            let lines = journal_count(j);
            break if (lines == u32(0)) { u32(0) } else { total / lines };
        }
    }
}
