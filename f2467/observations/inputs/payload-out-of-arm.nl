sum Keeper { Full(LifetimeDomain), }

fn main() -> unit {
    let keeper = Keeper::Full(lifetime_domain());
    let seen = loan_read(keeper) { |view|
        match view {
            Full(inside) => { inside },
        }
    };
    match keeper {
        Full(life) => { finalize_domain(life) },
    }
}
