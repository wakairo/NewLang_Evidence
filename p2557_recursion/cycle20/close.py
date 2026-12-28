"""開いた写しの一番奥を、一番浅い写しへつないで、生成Cを本物の再帰として動かす。 close.py < in.c > out.c"""
import re,sys
c=sys.stdin.read(); n=0
def fn(mark):
    at=c.find(f'UINTMAX_C({mark})')
    if at<0: return None
    s=c.rindex('\n{\n',0,at)+3; h=c.rindex('\n',0,s-4)+1
    m=re.match(r'static ([^\n]*?)\b(nl_(?:qty_)?fn_\d+)\(([^\n]*)\)$',c[h:s-3]); return m,s
for i in range(60):
    b=fn(77000009+10*i); a=next(filter(None,(fn(77000000+10*i+k) for k in range(9))),None)
    if not b: continue
    m,s=b; args=[x.split()[-1].lstrip('*') for x in m[3].split(', ')] if m[3]!='void' else []
    call=f'{a[0][2]}({", ".join(args)});'
    c=c[:s]+('    '+call if m[1].strip()=='void' else '    return '+call)+c[c.index('\n}\n',s):]; n+=1
print('closed',n,file=sys.stderr); sys.stdout.write(c)
