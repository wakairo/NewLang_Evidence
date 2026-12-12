fn select_value(ready: bool, good: u8, bad: usize) -> Result<u8, usize> {
    if (ready) {
        Result<u8, usize>::Ok(good)
    } else {
        Result<u8, usize>::Err(bad)
    }
}

fn acknowledge(payload: u8) -> u8 {
    payload
}

fn deliver(ready: bool, first: u8, second: usize) -> Result<u8, usize> {
    let incoming = select_value(ready, first, second);
    let success = match incoming {
        Ok(actual) => { actual },
        Err(failure) => { return Result<u8, usize>::Err(failure); },
    };
    let completed = acknowledge(success);
    Result<u8, usize>::Ok(completed)
}

fn main() -> unit {
    let ready = usize(4) < usize(2);
    let first = u8(37);
    let second = usize(479);
    let received = deliver(ready, first, second);
    match received {
        Ok(value) => { let accepted = value; unit },
        Err(error) => { let reported = error; unit },
    };
    unit
}
