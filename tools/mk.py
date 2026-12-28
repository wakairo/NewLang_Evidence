"""Expand  #text NAME "..."  lines into functions that return the bytes of the text (Pank has no string literal)."""
import sys,re,ast
def ex(src):
    out=[]
    for ln in src.split('\n'):
        m=re.match(r'#text (\w+) (".*")$',ln)
        if not m: out.append(ln);continue
        b=ast.literal_eval(m[2]).encode();n=len(b)
        out.append(f'fn {m[1]}() -> Array<u8,{n}> {{');out.append(f'    Array<u8,{n}>{{')
        for i in range(0,n,12): out.append('        '+', '.join(f'u8({c})' for c in b[i:i+12])+(',' if i+12<n else ''))
        out+=['    }','}']
    return '\n'.join(out)
for p in sys.argv[2:]:
    q=sys.argv[1]+'/'+p.split('/')[-1].replace('.src','.nl');open(q,'w').write(ex(open(p).read()))
