struct Text { data: u8, used: usize }
fn new_text(data: u8) -> Text { Text { data: data, used: usize(0) } }
fn end_text(t: Text) -> unit { let Text { data, used } = t; unit }
fn main() -> unit {
    let t = new_text(u8(1));
    end_text(t)
}
fn put(t: ref<write,Text>) -> unit { store(t@used, usize(1)) }
