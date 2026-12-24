fn f0(n: usize) -> usize {
 if (n == usize(1)) { return usize(7); } else { unit };
 if (n == usize(2)) { return usize(7); } else { unit };
 if (n == usize(3)) { return usize(7); } else { unit };
 if (n == usize(4)) { return usize(7); } else { unit };
 if (n == usize(5)) { return usize(7); } else { unit };
 if (n == usize(6)) { return usize(7); } else { unit };
 if (n == usize(7)) { return usize(7); } else { unit };
 if (n == usize(8)) { return usize(7); } else { unit };
 usize(0)
}
fn f1(n: usize) -> usize {
 if (n == usize(9)) { return usize(7); } else { unit };
 if (n == usize(10)) { return usize(7); } else { unit };
 if (n == usize(11)) { return usize(7); } else { unit };
 if (n == usize(12)) { return usize(7); } else { unit };
 if (n == usize(13)) { return usize(7); } else { unit };
 if (n == usize(14)) { return usize(7); } else { unit };
 if (n == usize(15)) { return usize(7); } else { unit };
 if (n == usize(16)) { return usize(7); } else { unit };
 usize(0)
}
fn main() -> unit {
 let x0 = f0(usize(1)); assert(x0 == usize(7));
 let x1 = f1(usize(9)); assert(x1 == usize(7));
 unit }
