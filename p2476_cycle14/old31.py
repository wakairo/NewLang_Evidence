"""The programs that CHECK accepts and C17 refuses after conv.py: take the old value by a read before the write.  Do all pass?  usage: old31.py COMPILER DIR"""
import re,subprocess,sys,os,collections
B,D=sys.argv[1:];C=collections.Counter()
for l in open('conv.tsv'):
    f,_,a,b=l.rstrip('\n').split('\t')
    if a!='ok' or b=='ok':continue
    t=open(D+'/'+f.replace('/','__')).read()
    u,n=re.subn(r'let (\w+)\s*=\s*loan_write\(\s*(\w+@\w+)\s*\)',r'let \1 = \2; loan_write(\2)',t)
    v=re.sub(r'(?m)^',' ',u);p='/tmp/o31.nl';open(p,'w').write(v)
    r=[]
    for m in('--check',''):
        q=subprocess.run([B,*filter(None,[m]),p],capture_output=True,text=True,env=dict(os.environ,NLSUP='30'));e=re.search(r'\w+\)\[([^]]+)\]: (.*)',q.stderr);r.append('ok' if not q.returncode else e[1]+' '+e[2][:80])
    C[tuple(r),n>0]+=1
    if r[1]!='ok':print(f,n,r)
print(C)
