struct Preset { mode: u8, limit: usize }

struct Mirror { mode: u8, limit: usize }

fn revise(left: Preset, right: Preset) -> Preset {
    let prior = loan_write(right@mode) { |cell| let displaced = replace(cell, u8(156)); displaced };
    let old_copy = prior;
    let baseline_mode = left@mode;
    let baseline_limit = left@limit;
    right
}

fn main() -> unit {
    let origin = Preset{limit: usize(4109), mode: u8(43)};
    let backup = Mirror{mode: u8(87), limit: usize(8273)};
    let revised = revise(origin, backup);
    let result_mode = revised@mode;
    let result_limit = revised@limit;
    let source_mode = origin@mode;
    let source_limit = origin@limit;
    let backup_mode = backup@mode;
    let backup_limit = backup@limit;
    unit
}
