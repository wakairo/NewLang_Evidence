struct A { n: u32 }
struct Holder { a: Option<ptr<A>>, n: u32 }
fn get(h: ref<read,Holder>, l: ref<read,LifetimeDomain>) -> u32 {
    match read(h@a) { None => { u32(0) }, Some(p) => { let r = ref_from_ptr(read, p, l); read(r@n) } , }
}
fn put(h: ref<write,Holder>, p: ptr<A>) -> unit { store(h@a, Option<ptr<A>>::Some(p)) }
fn main() -> unit { unit }
