fn main() -> unit {
    let residue: m8 = modular_observation();
    forward_residue(residue);
}

fn modular_observation() -> m8 {
    let seed: m8 = m8(250);
    return subtract_residues(increase_residue(seed), forward_residue(m8(17)));
}

fn subtract_residues(first: m8, second: m8) -> m8 {
    first - second
}

fn increase_residue(value: m8) -> m8 {
    value + m8(19)
}

fn forward_residue(value: m8) -> m8 {
    return value;
}
