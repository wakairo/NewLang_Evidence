import subprocess,glob,os,json,gzip,shutil,collections,sys
R={}
for d in sorted(os.listdir('g')):
    base=f'/tmp/h/g/{d}/tmp/h/c-src'; wd=f'/tmp/h/g/{d}/j'; os.makedirs(wd,exist_ok=True)
    gc=[]
    for a in glob.glob(base+'/**/*.gcda',recursive=True):
        n=a[:-5]+'.gcno'
        src='/tmp/h/c-src'+a[len(base):-5]+'.gcno'
        if not os.path.exists(n): os.symlink(src,n)
        if '/src/' in a: gc.append(a)
    subprocess.run(['gcov-14','-b','--json-format']+gc,cwd=wd,capture_output=True)
    s={}
    for j in glob.glob(wd+'/*.gz'):
        for f in json.load(gzip.open(j))['files']:
            if '/src/src/' not in '/'+f['file'] and not f['file'].startswith('/tmp/h/src/src/'): continue
            for l in f['lines']:
                k=(os.path.basename(f['file']),l['line_number'],l.get('function_name'))
                if l['count']: s[k]=1
                for i,b in enumerate(l.get('branches',[])):
                    if b['count']: s[k+(i,)]=1
    R[d]=set(s); shutil.rmtree(wd)
K=set().union(*[v for k,v in R.items() if k.startswith('KEPT')])
O=set().union(*[v for k,v in R.items() if k.startswith('old')])
ln=lambda S:{x for x in S if len(x)==3}
print('kept',len(ln(K)),len(K),'old',len(ln(O)),len(O))
D=O-K; print('lost lines',len(ln(D)),'lost branch edges',len(D)-len(ln(D)))
for x in sorted(D,key=str): print(x,[k[4:30] for k,v in R.items() if x in v][:4])
import re
print('---')
src={}
for x in sorted(ln(K)):
    L=src.setdefault(x[0],open('/tmp/h/src/src/'+x[0]).read().split('\n'))
    if re.search(r'free\(|_destroy\(',L[x[1]-1]) and 'failure' in '\n'.join(L[max(0,x[1]-14):x[1]]): print(x, L[x[1]-1].strip(), sum(x in v for v in R.values()))
