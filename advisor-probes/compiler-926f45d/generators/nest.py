import subprocess,re,os
T=subprocess.run(['git','-C','/home/user/NewLang_Evidence','show','a7892f87:v2478/weights/functions.tsv'],capture_output=True,text=True).stdout.splitlines()[1:]
D={'curl':'/tmp/up/curl/','sqlite':'/tmp/up/sqlite/','zlib':'/tmp/up/zl/'}
def strip(s): return re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',lambda m:'\n'*m[0].count('\n') or ' ',s,flags=re.S)
res={}
for l in T:
    i,v,f,fn,a,b=l.split('\t'); k=v.split('-')[0]
    if k not in D: continue
    p=D[k]+f
    if not os.path.exists(p): res.setdefault(k,[]).append((i,fn,'nofile'));continue
    s=strip(open(p,errors='replace').read()); s='\n'.join(s.split('\n')[int(a)-1:int(b)])
    # token scan: stack of loop statements
    tok=re.findall(r'\b(?:for|while|do)\b|[{}();]',s); 
    depth=0;mx=0;stack=[];j=0;par=0
    # each loop: body is a brace block or a single statement
    pend=0
    # simple recursive parser
    pos=0
    def stmt(d):
        global pos,mx
        while pos<len(tok) and tok[pos]=='(' : skip()
        if pos>=len(tok): return
        t=tok[pos]
        if t=='{':
            pos+=1
            while pos<len(tok) and tok[pos]!='}': stmt(d)
            pos+=1
        elif t in('for','while'):
            pos+=1; mx=max(mx,d+1)
            if pos<len(tok) and tok[pos]=='(': skip()
            stmt(d+1)
        elif t=='do':
            pos+=1; mx=max(mx,d+1); stmt(d+1)
            if pos<len(tok) and tok[pos]=='while':
                pos+=1
                if pos<len(tok) and tok[pos]=='(': skip()
                if pos<len(tok) and tok[pos]==';': pos+=1
        else: pos+=1
    def skip():
        global pos
        n=0
        while pos<len(tok):
            n+=(tok[pos]=='(')-(tok[pos]==')'); pos+=1
            if n==0: return
    while pos<len(tok): stmt(0)
    res.setdefault(k,[]).append((i,fn,mx))
for k,r in res.items():
    ok=[x for x in r if x[2]!='nofile']
    print(k,len(r),'found',len(ok),'with loop',sum(x[2]>=1 for x in ok),'nested',sum(x[2]>=2 for x in ok),[x[:2] for x in ok if x[2]>=2])
