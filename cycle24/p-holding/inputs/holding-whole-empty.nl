struct Node { next: Option<ptr<Node>>, previous: Option<ptr<Node>>, key: u8 }
struct Owner { original: ptr<Node>, capacity: Allocation, life: LifetimeDomain }
sum Holding { Empty, Held(Owner), }

fn main() -> unit {
    let custody = Holding::Empty;
    let displaced = loan_write(custody) { |sink| replace(sink, Holding::Empty) };
    match displaced { Empty => { unit }, Held(unused) => { unit }, };
    match custody { Empty => { unit }, Held(unused) => { unit }, }
}
