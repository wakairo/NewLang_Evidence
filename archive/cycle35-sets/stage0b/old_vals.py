import re,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
d='/tmp/t35/oldcases/';N='/tmp/s19/q5';os.makedirs('/tmp/t35/ov',exist_ok=True)
post={m[1]:(m[2],m[3],m[4]) for m in re.finditer(r"^(\S+) owned and native \[.*'display (\d+)', 'post (\d+) (\d+)'\]",open('/tmp/t35/old_cases.log').read(),re.M)}
m45={m[1]:m[2] for m in re.finditer(r"^(\S+) original/index/child .* match (\d+)$",open('/tmp/t35/old_cases.log').read(),re.M)}
m50={m[1]:m[2] for m in re.finditer(r"^(\S+) \d \d \d (\d+) owned and native$",open('/tmp/t35/old_cases.log').read(),re.M)}
def go(l):
    c,n,k=l.rstrip('\n').split('\t');t=open(d+f'{c}.{n}.nl').read();a=0
    if k!='ok':return
    if c=='p2058':
        v,x,y=post[n];i=t.rstrip().rfind('}')
        tail='' ; body=t[:i].rstrip()
        if body.endswith('unit'): body=body[:-4].rstrip();tail='    unit\n'
        t=body+f'\n    let qa = queue@mode;\n    let qb = queue@reserve;\n    assert(qa == u8({x}));\n    assert(qb == u8({y}));\n'+tail+'}\n'
        t=re.sub(r'^(\s+)display;',rf'\1assert(display == u8({v}));',t,flags=re.M);a=t.count('assert(')
    else:
        v=(m45 if c=='p2045' else m50).get(n)
        t2=re.sub(r'^(\s+)(selected|visible);',lambda q:f'{q[1]}assert({q[2]} == u8({v}));',t,flags=re.M);a=int(t2!=t);t=t2
    b=f'/tmp/t35/ov/{c}.{n}';open(b+'.nl','w').write(t)
    r=subprocess.run([N,'--emit-c17-to',b+'.c',b+'.nl'],capture_output=True,text=True)
    if r.returncode:return c,n,a,'REFUSED '+r.stderr[:200]
    subprocess.run(['gcc','-std=c17','-O1','-fsanitize=address,undefined',b+'.c','-o',b],check=True)
    return c,n,a,subprocess.run([b],capture_output=True).returncode
with ThreadPoolExecutor(4) as p: R=[x for x in p.map(go,open(d+'list.tsv')) if x]
from collections import Counter
print(Counter((c,a,r if isinstance(r,int) else 'REF') for c,n,a,r in R));print([x for x in R if x[3]!=0][:5])
