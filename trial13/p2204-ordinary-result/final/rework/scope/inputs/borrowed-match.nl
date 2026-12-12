fn value(input: ref<read, Result<u8, u8>>) -> u8 {
    match input { Ok(success) => { success }, Err(failure) => { failure } }
}
fn main() -> unit { unit }
