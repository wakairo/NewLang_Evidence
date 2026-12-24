import sys,re,subprocess,tempfile,difflib
from spec import *
P='/home/user/w/advisor-probes/compiler-3205cd0/'
def emit(s):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(s); f.flush(); r=subprocess.run([N,f.name],capture_output=True,text=True); return r.stdout or 'ERR '+r.stderr
for n in('musl/t2_selpos_ok','musl/t2_condins_ok','links/join_write_ok'):
    s=open(P+n+'.nl').read(); a,b=emit(specialise(s,[1])),emit(specialise(s,[0])); t=emit(taildup(s))
    d=[l for l in difflib.unified_diff(a.splitlines(),b.splitlines(),lineterm='',n=0) if l[0] in '+-' and l[:3] not in('+++','---')]
    print('==',n,len(a.splitlines()),len(b.splitlines()),'differing',len(d),'taildup lines',len(t.splitlines()))
    print('\n'.join(x[:170] for x in d[:24]))
    print('functions:',[l for l in a.splitlines() if re.match(r'static .*\) ?\{?$',l)][:12] if n=='musl/t2_selpos_ok' else '')
