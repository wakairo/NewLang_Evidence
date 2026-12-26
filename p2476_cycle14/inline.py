"""Programs the tests make themselves (inl/), and what happens to them when all entries are stopped."""
import subprocess,glob,os,re,collections,hashlib,sys
sys.path.insert(0,'t14')
H=lambda b:hashlib.sha1(b).hexdigest()
T={H(open('base/'+f,'rb').read()) for f in subprocess.run(['git','-C','base','ls-files','*.nl'],capture_output=True,text=True).stdout.split()}
I=[f for f in glob.glob('inl/*.nl')];X=[f for f in I if H(open(f,'rb').read()) not in T];print(len(I),'sources in the 110 tests;',len(X),'not a tracked .nl')
def run(p,m=()):
    q=subprocess.run(['b0/newlangc',*m,p],capture_output=True,text=True,env=dict(os.environ,NLSUP='30',NLROUTE='1'));e=re.findall(r'\w+\)\[([^]]+)\]: (.*)',q.stderr);return 'ok' if not q.returncode else e[0][0]
C=collections.Counter()
for f in X:
    t=open(f).read();r=run(f);k='LiveTail' if re.search(r'\bLiveTail\b',t) else 'loan_read_ptr' if 'loan_read_ptr' in t else 'unchecked' if 'unchecked ref' in t else '-'
    c=''
    if r!='ok' and k=='LiveTail':
        n=re.search(r'struct (\w+)\s*\{[^}]*Option<ptr<\1>>',t)
        nm='Packet' if not re.search(r'\bPacket\b',t) else 'LivePacket'
        u=f'struct {nm} {{ owned_ptr: ptr<{n[1]}>, owned_allocation: Allocation, owned_domain: LifetimeDomain }}\n'+re.sub(r'\bLiveTail\b',nm,t) if n else ''
        open('/tmp/i.nl','w').write(u);c=run('/tmp/i.nl',['--check'])+'/'+run('/tmp/i.nl')
        if c=='ok/V1-BACKEND-UNSUPPORTED':
            open('/tmp/i.nl','w').write(re.sub(r'let (\w+)\s*=\s*loan_write\(\s*(\w+@\w+)\s*\)',r'let \1 = \2; loan_write(\2)',u));c+=' read-first:'+run('/tmp/i.nl')
    C[k,r,c]+=1
    if c and 'ok/ok' not in c and 'read-first:ok' not in c and 'OPTION' not in c and 'P13' not in c:print(f,c)
for k,v in C.most_common():print(v,*k)
