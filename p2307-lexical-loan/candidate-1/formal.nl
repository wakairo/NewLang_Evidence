fn replace_local(cell: usize) -> usize { loan_write(cell){|w|replace(w,usize(8))} }
fn main()->unit{let x=replace_local(usize(7)); x;unit}
