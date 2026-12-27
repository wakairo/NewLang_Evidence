// P9-RETURN-CONTEXT
fn z(p: Point) -> usize { loan_read(p) { |r| return read(r@x); } }
