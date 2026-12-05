struct Settings { mode: u8, retry: u8 }

fn main() -> unit {
    let entries = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::None,
        Option<u8>::Some(u8(81)), Option<u8>::None
    };
    loan_read(entries) { |view|
        let report = match read(array_element(view, usize(2))) {
            None => { u8(29) },
            Some(value) => {
                loan_write(defaults@retry) { |target|
                    replace(target, value);
                    unit
                };
                value
            },
        };
        report;
        unit
    };
    let defaults = Settings { retry: u8(13), mode: u8(167) };
    let mode_now = defaults@mode;
    let retry_now = defaults@retry;
    mode_now;
    retry_now;
    unit
}
