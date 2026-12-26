struct Date { year: u16, month: u8 }
struct Entry { when: Date, paid: bool, amount: i64 }
struct Book { first: Entry, second: Entry }
fn settle(b: Book) -> Book {
    let Book { first, second: rest } = b;
    let Entry { when, paid: was, amount } = first;
    let Date { year, month } = when;
    let next = if (month < u8(12)) { Date { year: year, month: month + u8(1) } } else { Date { year: year, month: u8(1) } };
    Book { second: Entry { amount: amount, paid: true, when: next }, first: rest }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    let e = Entry { when: Date { year: u16(2026), month: x }, paid: false, amount: i64(-5) };
    let f = Entry { when: Date { year: u16(1999), month: u8(7) }, paid: false, amount: i64(6) };
    let b = settle(Book { first: e, second: f });
    let two = b@second;
    let date = two@when;
    let one = b@first;
    let old = one@when;
    if (two@paid && two@amount == i64(-5) && old@year == u16(1999)) { usize(date@month) + usize(date@year) } else { len(s) }
}
