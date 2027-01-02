# 生成Cの、番号だけの違いを除いて比べる：関数ごとに、番号を出た順に付け直す
import re,sys,subprocess,os,collections
from concurrent.futures import ThreadPoolExecutor as T
def funcs(t):
    out=[];cur=[]
    for l in t.split('\n'):
        if re.match(r'static .*\);$',l) and cur: out.append('\n'.join(cur)); cur=[]
        cur.append(l)
        if l=='}' or re.match(r'static .*\);$',l) or l=='};' or l=='' : out.append('\n'.join(cur)); cur=[]
    R=[]
    for f in out:
        ls=[l for l in f.split('\n') if not re.match(r'\s*\(void\)\s*nl_(local|value|hidden)\w*;$',l)]
        f='\n'.join(ls); m={}
        R.append(re.sub(r'nl_(?!fn_)([a-z_]+?)_(\d+)',lambda x: m.setdefault(x.group(0),f'N{x.group(1)}#{len(m)}'),f))
    return collections.Counter(R)
def gen(b,f):
    o=f'/tmp/cn.{os.getpid()}.{b}.{abs(hash(f))}.c'; p=subprocess.run([f'/home/user/build/{b}/newlangc','--emit-c17-to',o,f],capture_output=True); t=open(o).read() if os.path.exists(o) else ''; subprocess.run(['rm','-f',o]); return p.returncode,t
def one(f):
    a,b=gen(sys.argv[2],f),gen(sys.argv[3],f); return f,a[0],b[0],a[1]==b[1],funcs(a[1])==funcs(b[1])
if __name__=='__main__':
    C=collections.defaultdict(list)
    with T(4) as e:
        for r in e.map(one,[l.strip() for l in open(sys.argv[1])]): C[r[1:]].append(r[0])
    for k,v in C.items(): print(k,len(v),v[:5])
