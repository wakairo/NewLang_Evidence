struct T { a: usize, b: usize, c: usize, d: usize }
fn fill(t: span<write,u32>) -> unit {
 loop (i = usize(0)) {
 if (i < len(t)) {
 store(element(t, i), u32(3));
 continue(i + usize(1)); }
 else { break unit; } } }
fn f(n: usize, m: usize) -> T {
 match try_heap_array<u32>(usize(4)) { None => { T { a: usize(91), b: usize(0), c: usize(0), d: usize(0) } }, Some(h) => {
 loan_write(h) { |w| fill(array_span(w)) };
 let r = loan_write(h) { |w|
 let t = array_span(w);
 if (usize(2) < len(t)) {
 let p = element(t, usize(1));
 store(p, u32(7));
 let q = element(t, usize(2));
 let v = read(q);
 let d = usize(v);
 let zi = element(t, usize(1));
 let zj = element(t, usize(2));
 let xa = read(zi);
 let xb = usize(0);
 let xc = read(zj);
 let na = usize(xa);
 let nb = xb;
 let nc = usize(xc);
 T { a: na, b: nb, c: nc, d: d } }
 else { T { a: usize(80), b: usize(0), c: usize(0), d: usize(0) } } };
 release_heap(h);
 r }, } }
fn main() -> unit {
 let r100 = f(usize(0), usize(1));
 let a100 = r100@a;
 assert(a100 == usize(7) || a100 == usize(91));
 let b100 = r100@b;
 assert(b100 == usize(0));
 let c100 = r100@c;
 assert(c100 == usize(0) || c100 == usize(3));
 let d100 = r100@d;
 assert(d100 == usize(0) || d100 == usize(3));
 let r101 = f(usize(0), usize(1));
 let a101 = r101@a;
 assert(a101 == usize(7) || a101 == usize(91));
 let b101 = r101@b;
 assert(b101 == usize(0));
 let c101 = r101@c;
 assert(c101 == usize(0) || c101 == usize(3));
 let d101 = r101@d;
 assert(d101 == usize(0) || d101 == usize(3));
 let r102 = f(usize(0), usize(1));
 let a102 = r102@a;
 assert(a102 == usize(7) || a102 == usize(91));
 let b102 = r102@b;
 assert(b102 == usize(0));
 let c102 = r102@c;
 assert(c102 == usize(0) || c102 == usize(3));
 let d102 = r102@d;
 assert(d102 == usize(0) || d102 == usize(3));
 let r103 = f(usize(0), usize(1));
 let a103 = r103@a;
 assert(a103 == usize(7) || a103 == usize(91));
 let b103 = r103@b;
 assert(b103 == usize(0));
 let c103 = r103@c;
 assert(c103 == usize(0) || c103 == usize(3));
 let d103 = r103@d;
 assert(d103 == usize(0) || d103 == usize(3));
 let r104 = f(usize(0), usize(1));
 let a104 = r104@a;
 assert(a104 == usize(7) || a104 == usize(91));
 let b104 = r104@b;
 assert(b104 == usize(0));
 let c104 = r104@c;
 assert(c104 == usize(0) || c104 == usize(3));
 let d104 = r104@d;
 assert(d104 == usize(0) || d104 == usize(3));
 let r105 = f(usize(0), usize(1));
 let a105 = r105@a;
 assert(a105 == usize(7) || a105 == usize(91));
 let b105 = r105@b;
 assert(b105 == usize(0));
 let c105 = r105@c;
 assert(c105 == usize(0) || c105 == usize(3));
 let d105 = r105@d;
 assert(d105 == usize(0) || d105 == usize(3));
 let r106 = f(usize(0), usize(1));
 let a106 = r106@a;
 assert(a106 == usize(7) || a106 == usize(91));
 let b106 = r106@b;
 assert(b106 == usize(0));
 let c106 = r106@c;
 assert(c106 == usize(0) || c106 == usize(3));
 let d106 = r106@d;
 assert(d106 == usize(0) || d106 == usize(3));
 let r107 = f(usize(0), usize(1));
 let a107 = r107@a;
 assert(a107 == usize(7) || a107 == usize(91));
 let b107 = r107@b;
 assert(b107 == usize(0));
 let c107 = r107@c;
 assert(c107 == usize(0) || c107 == usize(3));
 let d107 = r107@d;
 assert(d107 == usize(0) || d107 == usize(3));
 let r108 = f(usize(0), usize(1));
 let a108 = r108@a;
 assert(a108 == usize(7) || a108 == usize(91));
 let b108 = r108@b;
 assert(b108 == usize(0));
 let c108 = r108@c;
 assert(c108 == usize(0) || c108 == usize(3));
 let d108 = r108@d;
 assert(d108 == usize(0) || d108 == usize(3));
 let r109 = f(usize(0), usize(1));
 let a109 = r109@a;
 assert(a109 == usize(7) || a109 == usize(91));
 let b109 = r109@b;
 assert(b109 == usize(0));
 let c109 = r109@c;
 assert(c109 == usize(0) || c109 == usize(3));
 let d109 = r109@d;
 assert(d109 == usize(0) || d109 == usize(3));
 let r110 = f(usize(0), usize(1));
 let a110 = r110@a;
 assert(a110 == usize(7) || a110 == usize(91));
 let b110 = r110@b;
 assert(b110 == usize(0));
 let c110 = r110@c;
 assert(c110 == usize(0) || c110 == usize(3));
 let d110 = r110@d;
 assert(d110 == usize(0) || d110 == usize(3));
 unit
}
