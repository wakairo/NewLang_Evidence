import sys; sys.argv=['x']
src=open('/tmp/ct.py').read(); exec(src[:src.index("for name,g in")])
import re
plainm=re.sub(r'if \(pick\) \{\s*loan_read\(shared\) \{ \|stable\| insert_after\(node, head, stable\) \}\s*\} else \{\s*unit\s*\};','loan_read(shared) { |stable| insert_after(node, head, stable) };',main)
def mix(p,k):
    return head+''.join((main if i<p else plainm).replace('fn main()',f'fn part{i}()') for i in range(k))+'fn main() -> unit { '+' '.join(f'part{i}();' for i in range(k))+' unit }\n'
for p in (0,1,2):
    for k in (1,3,6,12):
        if k<p: continue
        x=mix(p,k); print('selected links',p,'len',len(x),{b:t(b,x) for b in ('b0','b1')},flush=True)
print('--')
for k in (2,3,4,5):
    x=mix(1,k); print(1,k,len(x),t('b1',x))
