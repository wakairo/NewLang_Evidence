sum Keeper { Full(LifetimeDomain), }

fn main() -> unit {
    let keeper = Keeper::Full(lifetime_domain());
    let seen = loan_read(keeper) { |view|
        let premature = keeper;
        match view {
            Full(inside) => { unit },
        }
    };
    match keeper {
        Full(life) => { finalize_domain(life) },
    }
}
