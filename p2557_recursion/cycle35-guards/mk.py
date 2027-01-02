"""build the mutants: loop 1..14, issue 21..32"""
import ast,sys,subprocess,shutil,re
H='/tmp/w/fe/f2665/'; S='/tmp/w/mu/src/semantic_check.c'
t=ast.parse(open(H+'mutloop34.py').read()); M={}
for n in t.body:
    if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='M': M={'L'+k:v for k,v in ast.literal_eval(n.value).items()}
t=ast.parse(open(H+'mutissue35.py').read())
for n in t.body:
    if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='M': M|={f'I{i+1}':v for i,v in enumerate(ast.literal_eval(n.value)) if v[1]}
if __name__=='__main__':
    orig=open(S).read()
    for k,(d,a,b) in M.items():
        if sys.argv[1:] and k not in sys.argv[1:]: continue
        if orig.count(a)!=1: print(k,d,'places',orig.count(a),flush=True); continue
        open(S,'w').write(orig.replace(a,b)); r=subprocess.run(['ninja','-C','/tmp/b/m','newlangc'],capture_output=True,text=True)
        if r.returncode: print(k,d,'no build',[l for l in r.stdout.split('\n') if 'error' in l][:2],flush=True); continue
        shutil.copy('/tmp/b/m/newlangc','/tmp/q/m/'+k); print(k,d,'built',flush=True)
    open(S,'w').write(orig)
