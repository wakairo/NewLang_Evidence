struct ReportMode { active: u8, reserve: u8 }

fn main() -> unit {
    let formats = Array<Option<u8>,4>{
        Option<u8>::Some(u8(73)), Option<u8>::None,
        Option<u8>::None, Option<u8>::None
    };
    let settings = ReportMode { reserve: u8(101), active: u8(64) };
    loan_read(formats) { |slots|
        let observed = match read(array_element(slots, usize(0))) {
            None => { u8(31) },
            Some(mode) => {
                loan_write(settings@active) { |target|
                    replace(target, mode);
                    unit
                };
                mode
            },
        };
        observed;
        unit
    };
    let active_now = settings@active;
    let reserve_now = settings@reserve;
    active_now;
    reserve_now;
    return unit;
}
