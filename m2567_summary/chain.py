import sys
d,f,s=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
t='m32' if s=='wrap' else 'u32'
o=['fn f0(x: m32) -> m32 { x + m32(1) }' if s=='wrap' else 'fn f0(x: u32) -> u32 { if (x < u32(1000)) { x + u32(1) } else { u32(0) } }']
for i in range(1,d+1):
    if s=='par': b=' '.join(f'let a{j} = f{i-1}(x);' for j in range(f)); 
    else: b=' '.join(f'let a{j} = f{i-1}({"x" if j==0 else "a"+str(j-1)});' for j in range(f))
    o.append(f'fn f{i}(x: {t}) -> {t} {{ {b} a{f-1} }}')
o.append(f'export(c) fn top(x: {t}) -> {t} {{ f{d}(x) }}')
print('\n'.join(o))
