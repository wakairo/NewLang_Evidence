#!/usr/bin/env python3
"""Stage 1: small forms of C, written in Pank as they are, and then reworded.
usage: probes.py NEWLANGC [NAME...]
Each entry: (group, name, "as"|"re"|"C", Pank, C that must hold, header or "").
"as" keeps the form of C, "re" rewords it, "C" leaves the act to a C helper."""
import subprocess, sys, tempfile, pathlib
P = []
def p(group, name, kind, nl, test="1", header=""): P.append((group, name, kind, nl, test, header))

# --- reading and writing through a pointer
p("pointer", "read_one", "as", "export(c) fn f(nonnull p: ref<read,i32>) -> i32 { read(p) }", "({int32_t x = 7; f(&x) == 7;})")
p("pointer", "write_one", "as", "export(c) fn f(nonnull p: ref<write,i32>) -> unit { store(p, i32(5)) }", "({int32_t x = 7; f(&x); x == 5;})")
p("pointer", "p_plus_1", "as", "export(c) fn f(nonnull p: ref<read,u8>) -> u8 { read(p + usize(1)) }", '({uint8_t x[2] = {1,2}; f(x) == 2;})')
p("pointer", "unchecked_read", "as", "export(c) fn f(nonnull p: ref<read,u8>) -> u8 { unchecked read(p) }", '({uint8_t x[2] = {1,2}; f(x) == 1;})')
p("pointer", "unchecked_element", "as", "export(c) fn f(nonnull s: span<read,u8>, i: usize) -> u8 { unchecked read(element(s, i)) }", '({uint8_t x[2] = {1,2}; f(x,2,1) == 2;})')
p("pointer", "address_as_number", "as", "export(c) fn f(nonnull p: ref<read,u8>) -> usize { addr(p) }", "({uint8_t x = 1; f(&x) == (size_t)&x;})")
p("pointer", "number_to_pointer", "as", "export(c) fn f(a: usize) -> u8 { let p = ptr_from_addr<u8>(a); u8(0) }", "({uint8_t x = 1; f((size_t)&x) == 1;})")
p("pointer", "local_pointer", "as", "export(c) fn f(nonnull s: span<read,u8>) -> u8 { if (usize(0) < len(s)) { let p = element(s, usize(0)); read(p) } else { u8(0) } }", "({uint8_t x = 3; f(&x,1) == 3;})")
p("pointer", "return_pointer", "as", "fn g(s: span<read,u8>) -> span<read,u8> { s }\nexport(c) fn f(nonnull s: span<read,u8>) -> usize { len(g(s)) }", "({uint8_t x = 3; f(&x,1) == 1;})")
p("pointer", "index_assert", "re", "export(c) fn f(nonnull s: span<read,u8>, i: usize) -> u8 { let n = len(s); assert(i < n); read(element(s, i)) }", "({uint8_t x[2] = {1,2}; f(x,2,1) == 2;})")
p("pointer", "write_assert", "re", "export(c) fn f(nonnull s: span<write,u8>, i: usize, v: u8) -> unit { let n = len(s); assert(i < n); store(element(s, i), v) }", "({uint8_t x[2] = {1,2}; f(x,2,1,9); x[1] == 9;})")
p("pointer", "address_in_c", "C", "unchecked extern(c) fn rd8(at: usize) -> u8;\nexport(c) fn f(at: usize, i: usize) -> u8 { assert(at < usize(9223372036854775807)); assert(i < usize(1000)); rd8(at + i) }",
  "({uint8_t x[2] = {1,2}; f((size_t)x,1) == 2;})", "static inline uint8_t rd8(size_t a) { return *(uint8_t *)a; }")

# --- struct
S = "struct S { a: u8, b: u32, c: i32 }\n"
p("struct", "field_through_ref", "as", S + "fn g(s: ref<write,S>) -> u32 { store(s@b, read(s@b) / u32(2)); read(s@b) }\nexport(c) fn f(x: u32) -> u32 { let s = S { a: u8(1), b: x, c: i32(0) }; loan_write(s) { |r| g(r) } }", "f(9) == 4")
p("struct", "c_struct_pointer", "as", S + "export(c) fn f(nonnull s: ref<read,S>) -> u32 { read(s@b) }", "1")
p("struct", "pass_and_return", "as", S + "fn g(s: S) -> S { S { a: s@a, b: s@b, c: i32(4) } }\nexport(c) fn f(x: u32) -> u32 { let s = g(S { a: u8(1), b: x, c: i32(0) }); s@b }", "f(9) == 9")
p("struct", "array_field", "as", "struct S { n: u8, a: Array<u8,4> }\nfn g(s: ref<write,S>, i: usize) -> u8 { let v = array_span(s@a); if (i < len(v)) { store(element(v, i), u8(6)); read(element(v, i)) } else { u8(0) } }\nexport(c) fn f(i: usize) -> u8 { let s = S { n: u8(0), a: Array<u8,4>{u8(0),u8(0),u8(0),u8(0)} }; loan_write(s) { |r| g(r, i) } }", "f(2) == 6")
p("struct", "big_array_field", "as", "struct S { n: u8, a: Array<u8,256> }\nexport(c) fn f(i: usize) -> usize { i }", "f(2) == 2")
p("struct", "nested", "as", "struct T { x: u32 }\nstruct S { t: T, n: u8 }\nfn g(s: ref<write,S>) -> u32 { store(s@t@x, u32(3)); read(s@t@x) }\nexport(c) fn f() -> u32 { let s = S { t: T { x: u32(1) }, n: u8(0) }; loan_write(s) { |r| g(r) } }", "f() == 3")
p("struct", "array_of_struct", "as", S + "fn g(v: span<write,S>, i: usize) -> u32 { if (i < len(v)) { let e = element(v, i); store(e@b, u32(3)); read(e@b) } else { u32(0) } }\nexport(c) fn f() -> u32 { match try_heap_array<S>(usize(3)) { None => { u32(9) }, Some(h) => { let k = h; let r = loan_write(k) { |w| g(array_span(w), usize(1)) }; release_heap(k); r }, } }", "f() == 3")
p("struct", "span_field", "as", "struct S { s: span<read,u8>, n: usize }\nexport(c) fn f() -> usize { usize(1) }", "f() == 1")
p("struct", "pointer_field", "as", "struct S { s: ptr<u8>, n: usize }\nexport(c) fn f() -> usize { usize(1) }", "f() == 1")

# --- globals
p("global", "mutable", "as", "static n: u32 = u32(0);\nexport(c) fn f() -> u32 { n }", "1")
p("global", "let_top", "as", "let n = u32(0);\nexport(c) fn f() -> u32 { n }", "1")
p("global", "const_table", "as", "const T: Array<u8,3> = Array<u8,3>{u8(1),u8(2),u8(3)};\nexport(c) fn f(i: usize) -> u8 { u8(0) }", "1")
p("global", "table_in_function", "re", "export(c) fn f(i: usize) -> u8 { let t = Array<u8,3>{u8(1),u8(2),u8(3)}; loan_read(t) { |r| let s = array_span(r); if (i < len(s)) { read(element(s, i)) } else { u8(0) } } }", "f(2) == 3 && f(3) == 0")
p("global", "state_passed", "re", "export(c) fn f(nonnull n: ref<write,u32>) -> u32 { let v = read(n); assert(v < u32(4294967295)); store(n, v + u32(1)); v }", "({uint32_t n = 4; f(&n) == 4 && n == 5;})")
p("global", "state_in_c", "C", "unchecked extern(c) fn get_n() -> u32;\nunchecked extern(c) fn set_n(v: u32) -> unit;\nexport(c) fn f() -> u32 { let v = get_n(); assert(v < u32(4294967295)); set_n(v + u32(1)); get_n() }", "f() == 1 && f() == 2",
  "extern uint32_t the_n; static inline uint32_t get_n(void) { return the_n; } static inline void set_n(uint32_t v) { the_n = v; }\n#ifdef MAIN\nuint32_t the_n;\n#endif")

# --- function pointers
p("function pointer", "parameter", "as", "fn g(x: u32) -> u32 { x }\nfn h(k: fn(u32) -> u32, x: u32) -> u32 { k(x) }\nexport(c) fn f(x: u32) -> u32 { h(g, x) }", "f(3) == 3")
p("function pointer", "tag", "re", "sum K { A, B }\nfn h(k: K, x: u32) -> u32 { match k { A => { x }, B => { x / u32(2) }, } }\nexport(c) fn f(b: bool, x: u32) -> u32 { if (b) { h(K::A, x) } else { h(K::B, x) } }", "f(1,4) == 4 && f(0,4) == 2")
p("function pointer", "call_in_c", "C", "extern(c, struct cb) type Cb;\nunchecked extern(c) fn cb_call(k: ref<write,Cb>, x: u32) -> u32;\nexport(c) fn f(nonnull k: ref<write,Cb>, x: u32) -> u32 { cb_call(k, x) }", "({struct cb k = {twice}; f(&k, 4) == 8;})",
  "struct cb { uint32_t (*fn)(uint32_t); }; static inline uint32_t cb_call(struct cb *k, uint32_t x) { return k->fn(x); }\n#ifdef MAIN\nstatic uint32_t twice(uint32_t x) { return 2 * x; }\n#endif")

# --- goto
p("goto", "goto", "as", "export(c) fn f(x: u32) -> u32 { if (x > u32(3)) { goto out; } else { unit }; return u32(1); out: u32(2) }", "f(4) == 2")
p("goto", "cleanup_as_function", "re", "fn done(h: HeapArray<u8>, r: u32) -> u32 { release_heap(h); r }\nexport(c) fn f(x: u32) -> u32 { match try_heap_array<u8>(usize(4)) { None => { u32(9) }, Some(h) => { if (x > u32(3)) { return done(h, u32(2)); } else { unit }; done(h, u32(1)) }, } }", "f(4) == 2 && f(1) == 1")
p("goto", "state_machine", "re", "export(c) fn f(n: u32) -> u32 { loop (s = u8(0), i = u32(0)) { if (s == u8(0)) { continue(u8(1), i); } else { if (i < n) { continue(u8(0), i + u32(1)); } else { return i; } } } }", "f(5) == 5")

# --- variable arguments, macros, text
p("varargs", "define", "as", "export(c) fn f(n: u32, ...) -> u32 { n }", "1")
p("varargs", "call", "as", "unchecked extern(c) fn printf(s: ref<read,Array<u8,2>>, ...) -> i32;\nexport(c) fn f(n: u32) -> u32 { n }", "1")
p("varargs", "fixed_shape_in_c", "C", "unchecked extern(c) fn put_u32(to: span<write,u8>, x: u32) -> i32;\nexport(c) fn f(nonnull s: span<write,u8>, x: u32) -> i32 { put_u32(s, x) }", '({uint8_t b[9]; f(b, 9, 42) == 2 && b[0] == \'4\';})',
  "#include <stdio.h>\nstatic inline int32_t put_u32(uint8_t *p, size_t n, uint32_t x) { return snprintf((char *)p, n, \"%u\", x); }")
p("macro", "constant", "as", "#define N 4\nexport(c) fn f() -> u32 { u32(N) }", "1")
p("macro", "function", "re", "fn max(a: u32, b: u32) -> u32 { if (a > b) { a } else { b } }\nexport(c) fn f(a: u32, b: u32) -> u32 { max(a, b) }", "f(2,3) == 3")
p("macro", "conditional", "as", "#ifdef X\nfn g() -> u32 { u32(1) }\n#endif\nexport(c) fn f() -> u32 { u32(1) }", "1")
p("text", "string_literal", "as", 'export(c) fn f() -> u8 { let s = "ab"; u8(0) }', "1")
p("text", "char_literal", "as", "export(c) fn f(c: u8) -> bool { c == 'a' }", "f('a')")
p("text", "char_as_number", "re", "export(c) fn f(c: u8) -> bool { c == u8(97) }", "f('a')")

# --- variables and control
p("variable", "assign_local", "as", "export(c) fn f(x: u32) -> u32 { let v = x; v = u32(3); v }", "f(1) == 3")
p("variable", "local_through_loan", "re", "export(c) fn f(x: u32) -> u32 { let v = x; loan_write(v) { |r| store(r, u32(3)); }; v }", "f(1) == 3")
p("variable", "uninitialized", "as", "export(c) fn f(x: u32) -> u32 { let v: u32; if (x > u32(1)) { v = u32(3); } else { v = u32(4); }; v }", "f(1) == 4")
p("control", "for_loop", "as", "export(c) fn f(n: u32) -> u32 { for (i = 0; i < n; i++) { }; n }", "1")
p("control", "loop_two_states", "re", "export(c) fn f(n: u32) -> u32 { loop (i = u32(0), t = m32(0)) { if (i < n) { continue(i + u32(1), t + m32(i)); } else { return u32(t); } } }", "f(5) == 10")
p("control", "nested_loop", "as", "export(c) fn f(n: u32) -> u32 { loop (i = u32(0), t = u32(0)) { if (i < n) { let k = loop (j = u32(0)) { if (j < i) { continue(j + u32(1)); } else { break j; } }; continue(i + u32(1), k); } else { return t; } } }", "f(5) == 4")
p("control", "loop_in_function", "re", "fn g(i: u32) -> u32 { loop (j = u32(0)) { if (j < i) { continue(j + u32(1)); } else { return j; } } }\nexport(c) fn f(n: u32) -> u32 { loop (i = u32(0), t = u32(0)) { if (i < n) { continue(i + u32(1), g(i)); } else { return t; } } }", "f(5) == 4")
p("control", "recursion", "as", "fn g(n: u32) -> u32 { if (n == u32(0)) { u32(0) } else { g(n - u32(1)) } }\nexport(c) fn f(n: u32) -> u32 { g(n) }", "f(5) == 0")
p("control", "switch", "as", "export(c) fn f(n: u32) -> u32 { switch (n) { case 1: return u32(2); default: return u32(3); } }", "1")
p("control", "match_number", "as", "export(c) fn f(n: u32) -> u32 { match n { 1 => { u32(2) }, _ => { u32(3) }, } }", "f(1) == 2")
p("control", "else_if", "re", "export(c) fn f(n: u32) -> u32 { if (n == u32(1)) { u32(2) } else if (n == u32(2)) { u32(5) } else { u32(3) } }", "f(1) == 2 && f(2) == 5")

# --- integers
p("integer", "wrap_unsigned", "as", "export(c) fn f(a: u32, b: u32) -> u32 { a + b }", "f(4294967295u, 1) == 0")
p("integer", "wrap_modular", "re", "export(c) fn f(a: u32, b: u32) -> u32 { u32(m32(a) + m32(b)) }", "f(4294967295u, 1) == 0")
p("integer", "add_assert", "re", "export(c) fn f(a: i32, b: i32) -> i32 { assert(a < i32(1000)); assert(a > i32(-1000)); assert(b < i32(1000)); assert(b > i32(-1000)); a + b }", "f(2,3) == 5")
p("integer", "truncate", "as", "export(c) fn f(a: u32) -> u8 { u8(a) }", "f(258) == 2")
p("integer", "truncate_mod", "re", "export(c) fn f(a: u32) -> u8 { u8(a % u32(256)) }", "f(258) == 2")
p("integer", "and", "as", "export(c) fn f(a: u32, b: u32) -> u32 { a & b }", "f(6,3) == 2")
p("integer", "or", "as", "export(c) fn f(a: u32, b: u32) -> u32 { a | b }", "f(6,3) == 7")
p("integer", "xor", "as", "export(c) fn f(a: u32, b: u32) -> u32 { a ^ b }", "f(6,3) == 5")
p("integer", "not", "as", "export(c) fn f(a: u32) -> u32 { ~a }", "f(0) == 4294967295u")
p("integer", "shift_left", "as", "export(c) fn f(a: u32, n: usize) -> u32 { if (n < usize(32)) { a << n } else { u32(0) } }", "f(3,2) == 12 && f(1u << 31, 1) == 0")
p("integer", "shift_right", "as", "export(c) fn f(a: u32, n: usize) -> u32 { if (n < usize(32)) { a >> n } else { u32(0) } }", "f(12,2) == 3")
p("integer", "shift_u8", "as", "export(c) fn f(a: u8) -> u8 { a >> usize(3) }", "f(255) == 31")
p("integer", "xor_in_c", "C", "unchecked extern(c) fn xor32(a: u32, b: u32) -> u32;\nexport(c) fn f(a: u32, b: u32) -> u32 { xor32(a, b) }", "f(6,3) == 5", "static inline uint32_t xor32(uint32_t a, uint32_t b) { return a ^ b; }")
p("integer", "signed_to_unsigned", "as", "export(c) fn f(a: i32) -> u32 { u32(a) }", "f(-1) == 4294967295u")
p("integer", "size_minus_1", "as", "export(c) fn f() -> usize { usize(-1) }", "f() == (size_t)-1")
p("integer", "three_terms", "as", "export(c) fn f(a: m32, b: m32, c: m32) -> m32 { a + b + c }", "f(1,2,3) == 6")
p("integer", "three_terms_block", "re", "export(c) fn f(a: m32, b: m32, c: m32) -> m32 { { a + b } + c }", "f(1,2,3) == 6")
p("integer", "and_condition", "as", "export(c) fn f(a: u32, b: u32) -> bool { a > u32(1) && b > u32(1) }", "f(2,2) && !f(2,1)")
p("integer", "or_condition", "as", "export(c) fn f(a: u32, b: u32) -> bool { a > u32(1) || b > u32(1) }", "f(2,1) && !f(1,1)")

# --- memory
p("memory", "malloc_free", "re", "export(c) fn f(n: usize) -> bool { match try_heap_array<u8>(n) { None => { false }, Some(h) => { release_heap(h); true }, } }", "f(10)")
p("memory", "owner_in_struct_by_ref", "re", "struct B { d: HeapArray<u8>, n: usize }\nfn push(b: ref<write,B>, x: u8) -> bool { let s = array_span(b@d); let at = read(b@n); if (at < len(s)) { store(element(s, at), x); store(b@n, at + usize(1)); true } else { false } }\nexport(c) fn f(x: u8) -> bool { match try_heap_array<u8>(usize(1)) { None => { false }, Some(h) => { let b = B { d: h, n: usize(0) }; let r = loan_write(b) { |w| push(w, x); push(w, x) }; let B { d, n } = b; release_heap(d); r }, } }", "!f(1)")
p("memory", "union", "as", "union U { a: u32, b: Array<u8,4> }\nexport(c) fn f() -> u32 { u32(0) }", "1")
p("memory", "sum", "re", "sum U { A(u32), B(u8) }\nfn g(u: U) -> u32 { match u { A(x) => { x }, B(y) => { u32(y) }, } }\nexport(c) fn f() -> u32 { g(U::A(u32(4))) }", "f() == 4")

# --- second look at forms whose first wording could be the reason
p("struct", "nested_two_steps", "re", "struct T { x: u32 }\nstruct S { t: T, n: u8 }\nfn h(t: ref<write,T>) -> u32 { store(t@x, u32(3)); read(t@x) }\nfn g(s: ref<write,S>) -> u32 { h(s@t) }\nexport(c) fn f() -> u32 { let s = S { t: T { x: u32(1) }, n: u8(0) }; loan_write(s) { |r| g(r) } }", "f() == 3")
p("struct", "nested_whole_value", "re", "struct T { x: u32 }\nstruct S { t: T, n: u8 }\nfn g(s: ref<write,S>) -> u32 { store(s@t, T { x: u32(3) }); let t = read(s@t); t@x }\nexport(c) fn f() -> u32 { let s = S { t: T { x: u32(1) }, n: u8(0) }; loan_write(s) { |r| g(r) } }", "f() == 3")
p("struct", "array_of_struct_whole", "re", S + "fn g(v: span<write,S>, i: usize) -> u32 { if (i < len(v)) { let old = read(element(v, i)); store(element(v, i), S { a: old@a, b: u32(3), c: old@c }); let e = read(element(v, i)); e@b } else { u32(0) } }\nexport(c) fn f() -> u32 { match try_heap_array<S>(usize(3)) { None => { u32(9) }, Some(h) => { let k = h; let r = loan_write(k) { |w| g(array_span(w), usize(1)) }; release_heap(k); r }, } }", "f() == 3")
p("struct", "heap_buffer_field", "re", "struct S { a: HeapArray<u8>, n: usize }\nexport(c) fn f() -> usize { match try_heap_array<u8>(usize(256)) { None => { usize(0) }, Some(h) => { let s = S { a: h, n: usize(1) }; let r = loan_read(s) { |q| len(array_span(q@a)) }; let S { a, n } = s; release_heap(a); r }, } }", "f() == 256")
p("control", "nested_loop_tail", "as", "export(c) fn f(n: u32) -> u32 { loop (i = u32(0), t = u32(0)) { if (i < n) { let k = loop (j = u32(0)) { if (j < i) { continue(j + u32(1)); } else { break j; } }; continue(i + u32(1), k); } else { break t; } } }", "f(5) == 4")
p("control", "if_chain", "re", "export(c) fn f(n: u32) -> u32 { if (n == u32(1)) { u32(2) } else { if (n == u32(2)) { u32(5) } else { u32(3) } } }", "f(1) == 2 && f(2) == 5")
p("control", "loop_three_u32", "re", "export(c) fn f(n: u32) -> u32 { loop (i = u32(0), t = u32(0)) { if (i < n) { assert(t < u32(4000000000)); assert(i < u32(100000)); continue(i + u32(1), t + i); } else { return t; } } }", "f(5) == 10")
p("integer", "modular_literal", "as", "export(c) fn f(a: m32) -> m32 { a + m32(1) }", "f(4294967295u) == 0")
p("integer", "to_modular", "as", "export(c) fn f(a: u32) -> m32 { m32(a) }", "f(4) == 4")
p("integer", "from_modular", "as", "export(c) fn f(a: m32) -> u32 { u32(a) }", "f(4) == 4")
p("integer", "wrap_by_wider", "re", "export(c) fn f(a: u32, b: u32) -> u32 { let t = u64(a) + u64(b); u32(t % u64(4294967296)) }", "f(4294967295u, 1) == 0")
p("integer", "shift_left_simple", "as", "export(c) fn f(a: u32) -> u32 { a << usize(1) }", "f(1u << 31) == 0")
p("integer", "shift_left_by_product", "re", "export(c) fn f(a: u32) -> u32 { u32({ u64(a) * u64(4) } % u64(4294967296)) }", "f(3) == 12")
p("integer", "low_bits", "re", "export(c) fn f(a: u32) -> u32 { a % u32(8) }", "f(15) == 7")
p("integer", "size_minus_1_spelled", "re", "export(c) fn f() -> usize { usize(18446744073709551615) }", "f() == (size_t)-1")
p("text", "text_in_c", "C", "extern(c, struct txt) type Txt;\nunchecked extern(c) fn eq(a: span<read,u8>, which: u32) -> bool;\nexport(c) fn f(nonnull a: span<read,u8>) -> bool { eq(a, u32(0)) }", '({uint8_t x[2] = {\'a\',\'b\'}; f(x, 2);})', '#include <string.h>\nstruct txt { int x; };\nstatic inline bool eq(const uint8_t *p, size_t n, uint32_t w) { static const char *t[] = {"ab"}; return n == strlen(t[w]) && !memcmp(p, t[w], n); }')

def run(cc, probe):
    group, name, kind, nl, test, header = probe
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); (d / "p.nl").write_text(nl + "\n")
        (d / "h.h").write_text("#ifndef H\n#define H\n#include <stdint.h>\n#include <stddef.h>\n#include <stdbool.h>\n" + header + "\n#endif\n")
        a = [cc, "--emit-c-library", str(d / "out"), str(d / "p.nl")] + (["--c-header", str(d / "h.h")] if "extern(c" in nl else [])
        r = subprocess.run(a, capture_output=True, text=True)
        if r.returncode:
            e = [l for l in (r.stderr + r.stdout).splitlines() if "error" in l]
            return "NO", (e or ["?"])[0].split("/p.nl:")[-1]
        (d / "t.c").write_text('#define MAIN\n#include "h.h"\n#include "out.h"\nint main(void) { return !(%s); }\n' % test)
        c = [str(x) for x in d.glob("out*.c")] + [str(d / "t.c")]
        r = subprocess.run(["gcc-14", "-std=gnu17", "-O2", "-I", str(d), *c, "-o", str(d / "t")], capture_output=True, text=True)
        if r.returncode:
            return "C-FAIL", next((l for l in r.stderr.splitlines() if "error" in l), r.stderr[:200])
        r = subprocess.run([str(d / "t")], capture_output=True, text=True)
        return ("ok", "") if r.returncode == 0 else ("WRONG", f"exit {r.returncode} {r.stderr[:120]}")

if __name__ == "__main__":
    for x in P:
        if len(sys.argv) > 2 and x[1] not in sys.argv[2:]: continue
        v, why = run(sys.argv[1], x)
        print(f"{x[0]:17}{x[1]:24}{x[2]}  {v:7}{why}")
