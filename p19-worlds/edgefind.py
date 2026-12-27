import subprocess
s=open('edge.py').read().split('import tempfile')[0].replace('O,N=sys.argv[1:3]','')
g={}; exec(s,g)
for n,f in g['T'].items():
    big=lambda k:b'LARGE' in subprocess.run(['./nl_t','--check','/dev/stdin'],input=(g['LIB']+f(k,0)+"\nfn main() -> unit { unit }\n").encode(),capture_output=True).stderr
    lo,hi=0,800
    if not big(hi): print(n,'never at 800'); continue
    while hi-lo>1:
        m=(lo+hi)//2
        if big(m): hi=m
        else: lo=m
    print(n,'first large at',hi,flush=True)
