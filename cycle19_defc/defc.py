# experiment A: C from the first call, the last call and the definition of each function
import re,subprocess,glob,sys,os,pickle,collections
from multiprocessing import Pool
W='/home/user/w/wt_a19/'; B=os.environ.get('B','a19/newlangc')
fs=sorted(glob.glob('tt/all/*.nl')) if os.environ.get('SET')=='T' else [W+f for f in subprocess.run(['git','ls-files','*.nl'],cwd=W,capture_output=True,text=True).stdout.split()]+sorted(glob.glob('tt/archive/**/*.nl',recursive=True))
def r(f,m):
    e=dict(os.environ,NL_C_FROM=m,NL_C_NOTE='1')
    try: p=subprocess.run([B,f],capture_output=True,timeout=200,env=e)
    except subprocess.TimeoutExpired: return 'timeout',b'',[]
    return p.returncode,p.stdout,[l.split()[1:] for l in p.stderr.decode(errors='replace').split('\n') if l.startswith('DEFC')]
def split(c):
    # function id -> text with its variables numbered by appearance
    o={}; head=[]; cur=None
    for l in c.decode().split('\n'):
        m=re.match(r'static .*?\bnl_fn_(\d+)\(.*\)$',l)
        if m: cur=m[1]; o[cur]=[]
        if cur is None:
            if not re.match(r'static .*\bnl_fn_\d+\(.*\);$',l): head.append(l)
        else: o[cur].append(l)
        if l=='}' : cur=None
    def ren(t):
        n={}; return re.sub(r'\bnl_([a-z_]+)_(\d+)\b',lambda m:m[0] if m[1] in('fn','type') else 'nl_%s_#%d'%(m[1],n.setdefault((m[1],m[2]),len(n))),t)
    return '\n'.join(head),{k:ren('\n'.join(v)) for k,v in o.items()}
def g(f):
    a=r(f,'first')
    if a[0]: return f,a[0],None
    return f,0,[a,r(f,'last'),r(f,'def')]
if __name__=='__main__':
    with Pool(4) as P: R=P.map(g,fs,8)
    pickle.dump(R,open('defc%s.pkl'%os.environ.get('SET',''),'wb'))
