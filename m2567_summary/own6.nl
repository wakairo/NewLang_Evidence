fn f0(a: HeapArray<u8>) -> HeapArray<u8> { a }
fn f1(a: HeapArray<u8>) -> HeapArray<u8> { let b = f0(a); let c = f0(b); let e = f0(c); e }
fn f2(a: HeapArray<u8>) -> HeapArray<u8> { let b = f1(a); let c = f1(b); let e = f1(c); e }
fn f3(a: HeapArray<u8>) -> HeapArray<u8> { let b = f2(a); let c = f2(b); let e = f2(c); e }
fn f4(a: HeapArray<u8>) -> HeapArray<u8> { let b = f3(a); let c = f3(b); let e = f3(c); e }
fn f5(a: HeapArray<u8>) -> HeapArray<u8> { let b = f4(a); let c = f4(b); let e = f4(c); e }
fn f6(a: HeapArray<u8>) -> HeapArray<u8> { let b = f5(a); let c = f5(b); let e = f5(c); e }
fn main() -> i32 { i32(0) }
