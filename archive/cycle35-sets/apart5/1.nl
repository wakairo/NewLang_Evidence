struct Packet<A> { mark: u8, payload: A }
fn copy_packet(source: ref<read,u8>, value: Packet<usize>) -> Packet<usize> {
    value
}
fn main() -> unit { let q = u8(1); let z = loan_read(q) { |r| copy_packet(r, Packet<usize> { mark: u8(1), payload: usize(2) }) }; unit }
