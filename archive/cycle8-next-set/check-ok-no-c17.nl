fn heads() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => {
  let OneBacking { allocation, raw } = g;
  deallocate(allocation, raw);
  true }, } }
fn main() -> unit {
  let inner = heads();
  match try_allocate_one<u64>() { None => { unit }, Some(g) => {
    let life = lifetime_domain();
    let OneBacking { allocation, raw } = g;
    let slot = into_slot<u64>(raw);
    let first = loan_read(life) { |s| initialize(slot, u64(1), s) };
    let again = loan_exclusive_read(life) { |x| destroy(first, x) };
    let second = loan_read(life) { |s| initialize(again, u64(2), s) };
    let pick = if (inner) { first } else { second };
    let end = loan_exclusive_read(life) { |x| destroy(second, x) };
    deallocate(allocation, erase_slot<u64>(end));
    finalize_domain(life);
    unit }, } }
