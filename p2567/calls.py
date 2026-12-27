import sys
n=int(sys.argv[1])
print("""fn pick(x: usize, y: usize) -> usize {
    let a = if (x < usize(10)) { x } else { usize(10) };
    let b = if (y < usize(10)) { y } else { usize(10) };
    if (a < b) { b } else { a }
}
fn main() -> unit {""")
for i in range(n): print(f"    let r{i} = pick(usize({i%7}), usize(3));\n    assert(r{i} < usize(11));")
print("}")
