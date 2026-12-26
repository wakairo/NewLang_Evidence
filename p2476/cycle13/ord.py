import subprocess,os,re,collections
R=[l.rstrip('\n').split('\t') for l in open('route.tsv')]
C=collections.defaultdict(list)
for f,lt,ob,a,off,w,wo in R:
    if off[0]!='X' and 'p2199' not in f:continue
    q=subprocess.run(['./nls','/tmp/m13/'+f],capture_output=True,text=True,env=dict(os.environ,NLREAD='1',NLSUP='30'))
    m=re.search(r'(\d+):(\d+)-.*?error\((\w+)\)\[([^]]+)\]: (.*)',q.stderr) or re.search(r'()()error\((\w+)\)\[([^]]+)\]: (.*)',q.stderr)
    line=''
    if m and m[1] and m[1]!='1':line=open('/tmp/m13/'+f).read().split('\n')[int(m[1])-1].strip()[:60]
    C[(lt,a,w,off[0]=='X',q.returncode,m[4]+' '+m[5][:70] if m else '')].append((f,line))
for k,v in C.items():
    print(len(v),*k)
    for x in v[:(20 if len(v)<20 else 3)]:print('     ',*x)
