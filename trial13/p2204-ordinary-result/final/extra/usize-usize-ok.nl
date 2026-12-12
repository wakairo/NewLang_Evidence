fn select_value(ready: bool, good: usize, bad: usize) -> Result<usize, usize> {
    if (ready) {
        Result<usize, usize>::Ok(good)
    } else {
        Result<usize, usize>::Err(bad)
    }
}

fn acknowledge(payload: usize) -> usize {
    payload
}

fn deliver(ready: bool, first: usize, second: usize) -> Result<usize, usize> {
    let incoming = select_value(ready, first, second);
    let success = match incoming {
        Err(failure) => { return Result<usize, usize>::Err(failure); },
        Ok(actual) => { actual },
    };
    let completed = acknowledge(success);
    Result<usize, usize>::Ok(completed)
}

fn main() -> unit {
    let ready = usize(1) < usize(2);
    let first = usize(301);
    let second = usize(479);
    let received = deliver(ready, first, second);
    match received {
        Err(error) => { let reported = error; unit },
        Ok(value) => { let accepted = value; unit },
    };
    unit
}
