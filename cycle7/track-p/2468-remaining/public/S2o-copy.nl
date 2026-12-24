sum Keeper { Full(u8), }

fn main() -> unit {
    let keeper = Keeper::Full(u8(1));
    let seen = loan_read(keeper) { |view|
        match view {
            Full(inside) => { unit },
        }
    };
    match keeper {
        Full(life) => { unit },
    }
}
