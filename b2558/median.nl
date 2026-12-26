struct Duo { one: HeapArray<usize>, two: HeapArray<usize> }
fn at(s: span<read,usize>, i: usize) -> usize {
 if (i < len(s)) {
 let e = read(element(s, i));
 e }
 else { usize(80) } }
fn put(s: span<write,usize>) -> unit {
 if (usize(0) < len(s)) { store(element(s, usize(0)), usize(7)) }
 else { unit } }
fn look(w: ref<read,Duo>, i: usize) -> usize { at(array_span(w@one), i) }
sum R { Done(usize), Back(Duo), }
fn give(w: Duo, ok: bool, i: usize) -> R {
 if (ok) {
 let Duo { one: d1, two: g1 } = w;
 release_heap(d1);
 release_heap(g1);
 R::Done(usize(70)) }
 else {
 R::Back(w) } }
fn mid(w: Duo, ok: bool, i: usize) -> R {
 match give(w, ok, i) { Done(x) => { R::Done(x) }, Back(q) => {
 R::Back(q) }, } }
fn f(n: usize, ok: bool, i: usize) -> usize {
 match try_heap_array<usize>(n) { None => {
 usize(90) }, Some(h) => {
 match try_heap_array<usize>(usize(2)) { None => {
 release_heap(h);
 usize(91) }, Some(z) => {
 loan_write(h) { |r| put(array_span(r)) };
 let w = Duo { one: h, two: z };
 let r = mid(w, ok, i);
 let v = match r { Done(x) => { x }, Back(p) => {
 let e = loan_read(p) { |r| look(r, i) };
 let Duo { one: d4, two: g4 } = p;
 release_heap(d4);
 release_heap(g4);
 if (e == usize(7)) { usize(507) }
 else { usize(508) } }, };
 v }, } }, } }
fn main() -> unit {
 let v0 = f(usize(0), true, usize(0));
 assert(v0 == usize(70) || v0 == usize(91));
 let v1 = f(usize(1), true, usize(0));
 assert(v1 == usize(70) || v1 == usize(90) || v1 == usize(91));
 let v2 = f(usize(2), true, usize(0));
 assert(v2 == usize(70) || v2 == usize(90) || v2 == usize(91));
 let v3 = f(usize(4), true, usize(1));
 assert(v3 == usize(70) || v3 == usize(90) || v3 == usize(91));
 let v4 = f(usize(1), false, usize(0));
 assert(v4 == usize(90) || v4 == usize(91) || v4 == usize(507));
 let v5 = f(usize(2), false, usize(0));
 assert(v5 == usize(90) || v5 == usize(91) || v5 == usize(507));
 let v6 = f(usize(4), false, usize(0));
 assert(v6 == usize(90) || v6 == usize(91) || v6 == usize(507));
 let v7 = f(usize(2), false, usize(5));
 assert(v7 == usize(90) || v7 == usize(91) || v7 == usize(508));
 let v8 = f(usize(3), true, usize(9));
 assert(v8 == usize(70) || v8 == usize(90) || v8 == usize(91));
 let v9 = f(usize(3), false, usize(9));
 assert(v9 == usize(90) || v9 == usize(91) || v9 == usize(508));
 unit
}
