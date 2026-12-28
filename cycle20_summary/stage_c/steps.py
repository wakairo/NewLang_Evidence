import sys
n=int(sys.argv[1]);k=sys.argv[2]
o=['fn step(s: span<write,u8>, a: usize) -> usize {'] if k!='u' else ['fn step(s: u32, a: usize) -> usize {']
for i in range(n):
    p='a' if i==0 else f'x{i-1}'
    if k=='if': o.append(f'    let x{i} = if ({p} < len(s)) {{ let v = read(element(s, {p})); if (v == u8({i%200})) {{ usize({i%7}) }} else {{ {p} }} }} else {{ usize({i%5}) }};')
    elif k=='w': o.append(f'    let x{i} = if ({p} < len(s)) {{ write(element(s, {p}), u8({i%200})); {p} }} else {{ usize({i%5}) }};')
    elif k=='ret': o.append(f'    if ({p} == usize({i+3})) {{ return usize({i%9}); }} else {{ unit }}; let x{i} = {p} / usize(2);')
    else: o.append(f'    let x{i} = if ({p} < usize({i*3+5})) {{ {p} + usize(1) }} else {{ {p} / usize(2) }};')
o+=[f'    x{n-1}','}']
if k!='u': o+=['fn use(s: span<write,u8>) -> usize { step(s, usize(3)) }']
else: o+=['fn use(s: u32) -> usize { step(s, usize(3)) }']
o+=['fn main() -> unit { unit }']
print('\n'.join(o))
