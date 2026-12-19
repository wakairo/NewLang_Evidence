struct Flags { true: bool, false: bool }
fn True(False: bool) -> bool { if (False) { return false; } else { true } }
fn main() -> unit { let a=Flags{true:true,false:false}; let x=True(a@true); let y=True(a@false); x; y; unit }
