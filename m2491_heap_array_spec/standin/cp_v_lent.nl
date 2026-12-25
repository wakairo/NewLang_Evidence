struct Text { data: u8, used: usize }
fn new_text(data: u8) -> Text { Text { data: data, used: usize(0) } }
fn end_text(t: Text) -> unit { let Text { data, used } = t; unit }
fn main() -> unit {
    let t = new_text(u8(1));
    loan_write(t) { |w| end_text(t) }
}
