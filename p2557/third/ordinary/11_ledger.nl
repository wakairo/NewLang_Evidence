struct Account { id: u32, balance: i64, open: bool }
sum Moved { Ok, NoAccount, NotEnough(i64), TooMuch, SameAccount, }
fn find(book: span<read,Account>, id: u32) -> Option<usize> {
    loop (i = usize(0)) {
        if (i >= len(book)) { return Option<usize>::None; } else { unit };
        let a = read(element(book, i));
        if (a@id == id && a@open) { return Option<usize>::Some(i); } else { continue(i + usize(1)); }
    }
}
fn transfer(book: span<write,Account>, from: u32, to: u32, amount: i64) -> Moved {
    if (amount <= i64(0) || amount > i64(1000000)) { return Moved::TooMuch; } else { unit };
    if (from == to) { return Moved::SameAccount; } else { unit };
    let a = match find(book, from) { None => { return Moved::NoAccount; }, Some(i) => { i } };
    let b = match find(book, to) { None => { return Moved::NoAccount; }, Some(i) => { i } };
    if (a >= len(book) || b >= len(book)) { return Moved::NoAccount; } else { unit };
    let src = element(book, a);
    let dst = element(book, b);
    let have = read(src@balance);
    if (have < amount) { return Moved::NotEnough(have); } else { unit };
    let other = read(dst@balance);
    if (other > i64(1000000000000)) { return Moved::TooMuch; } else { unit };
    store(src@balance, have - amount);
    store(dst@balance, other + amount);
    Moved::Ok
}
fn main() -> unit {
    let book = Array<Account,2>{Account { id: u32(1), balance: i64(100), open: true }, Account { id: u32(2), balance: i64(5), open: true }};
    let r = loan_write(book) { |w| transfer(array_span(w), u32(1), u32(2), i64(40)) };
    let good = match r { Ok => { true }, NoAccount => { false }, NotEnough(x) => { false }, TooMuch => { false }, SameAccount => { false } };
    assert(good);
    let b = loan_read(book) { |r| let e = element(array_span(r), usize(1)); read(e@balance) };
    assert(b == i64(45));
}
