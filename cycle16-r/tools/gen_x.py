# 番外: 下書きで使い、mainが断ったので足場からは外した綴り。§5.6の読み方の確認用で、4組の数には入れない
X = {}
def x(n, what, body): X[n]=dict(what=what, runs=[(0,7,0,0)], src='export(c) fn t(k: usize) -> u64 {\n'+body+'\n}\n\nfn main() -> unit {\n    let seen = t(usize(0));\n    unit\n}\n')
x('x01_u8_value_to_m64','u8の値を m64(x) で変換する','    let a = u8(7);\n    let b = m64(a);\n    if (b == m64(7)) { u64(7) } else { u64(0) }')
x('x02_m32_value_to_u32','m32の値を u32(x) で変換する','    let a = m32(7);\n    u64(u32(a))')
