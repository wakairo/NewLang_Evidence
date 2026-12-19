struct Flags { true: bool, false: bool }
fn main() -> unit { let a=Flags{true:true,false:false}; assert(a@true); let f=a@false; f; unit }
