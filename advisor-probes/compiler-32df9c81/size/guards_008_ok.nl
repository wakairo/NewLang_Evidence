fn f(n: usize) -> usize {
 if (n == usize(1)) { return usize(7); } else { unit };
 if (n == usize(2)) { return usize(8); } else { unit };
 if (n == usize(3)) { return usize(9); } else { unit };
 if (n == usize(4)) { return usize(10); } else { unit };
 if (n == usize(5)) { return usize(11); } else { unit };
 if (n == usize(6)) { return usize(12); } else { unit };
 if (n == usize(7)) { return usize(13); } else { unit };
 if (n == usize(8)) { return usize(14); } else { unit };
 usize(0)
}
fn main() -> unit { let x = f(usize(1)); assert(x == usize(7)); unit }
