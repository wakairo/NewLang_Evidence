struct Node { next: Option<ptr<Node>>, previous: Option<ptr<Node>>, key: u8 }
struct Owner { original: ptr<Node>, capacity: Allocation, life: LifetimeDomain }
sum Holding { Empty, Held(Owner), }

fn main() -> unit {
    let custody = Holding::Empty;
    unit
}
