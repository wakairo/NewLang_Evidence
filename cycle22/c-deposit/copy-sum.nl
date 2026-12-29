struct Key { mark: u8 }
sum Holding { Empty, Held(Key), }

fn main() -> unit {
    let first = Holding::Held(Key { mark: u8(1) });
    match first {
        Empty => { assert(false) },
        Held(key) => {
            let Key { mark } = key;
            assert(mark == u8(1))
        },
    }
}
