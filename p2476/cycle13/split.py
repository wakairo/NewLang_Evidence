import subprocess,glob,os,re,sys,tempfile
from concurrent.futures import ThreadPoolExecutor as E
T='/tmp/m13/'
F=subprocess.run(['git','-C',T,'ls-files','*.nl'],capture_output=True,text=True).stdout.split()
FN={'scalar':'\nfn zz_added(a: usize) -> usize { a }\n','unit':'\nfn zz_added() -> unit { unit }\n','span':'\nfn zz_added<life r>(d: span<exclusive r,u8>, n: usize) -> unit { if (n < len(d)) { set(element_ref_exclusive(d, n), u8(0)); unit } else { unit } }\n','type':'\nstruct ZzAdded { zz: u8 }\n'}
def run(b,t,m):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/p.nl','w').write(t);q=subprocess.run([b,*m,d+'/p.nl'],capture_output=True,text=True)
        c=re.search(r'\w+\)\[([^]]+)\]',q.stderr);return 'ok' if q.returncode==0 else (c[1] if c else '?')+str(q.returncode)
def one(f):
    try:t=open(T+f).read()
    except Exception:return
    r=[run('/tmp/w/nl',t,['--check'])]
    if r[0]!='ok':return f,r
    r+=[run('/tmp/w/nl',t,[]),run('/tmp/w/nls',t,[])]
    for k,x in FN.items():
        r+=[run('/tmp/w/nl',t+x,['--check']),run('/tmp/w/nl',t+x,[])]
    return f,r
with E(4) as e:R=[x for x in e.map(one,F) if x]
ok=[x for x in R if x[1][0]=='ok'];print(len(F),'checked ok',len(ok),'c ok',sum(x[1][1]=='ok' for x in ok),'c ok suppressed',sum(x[1][2]=='ok' for x in ok))
print('cols check c suppressed',*FN)
for f,r in ok:
    if len(set(r[1:3]+r[4::2]))>1 or r[1]!=r[2]:print(f,*r)
