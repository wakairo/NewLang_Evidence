sum Keeper { Full(LifetimeDomain), }

fn main() -> unit {
    let keeper = Keeper::Full(lifetime_domain());
    let seen = loan_read(keeper) { |view|
        match view {
            Full(inside) => { unit },
        }
    };
    match keeper {
        Full(_) => { unit },
    }
}
