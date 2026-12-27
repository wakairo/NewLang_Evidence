struct A { id: u32, balance: i64 }
fn pay(book: span<write,A>, a: usize, b: usize, amount: i64) -> i64 {
    if (amount <= i64(0) || amount > i64(1000000)) { return i64(0); } else { unit };
    if (a >= len(book) || b >= len(book)) { return i64(0); } else { unit };
    let src = element(book, a);
    let dst = element(book, b);
    let have = read(src@balance);
    if (have < amount) { return i64(1); } else { unit };
    store(src@balance, have - amount);
    i64(0)
}
fn main() -> unit { unit }
