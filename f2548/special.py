# 専用の経路に当たるくり返し（追跡中の .nl が種）を変え、くり返しの後や中で「値がこの範囲にある」と言い張る文を足す（#2543 の2つの読み方）。
#   python3 special.py 種の一覧 main 候補 最初の読み方だけの版 普通の経路だけの版 開始 終了
# 種の一覧は1行に「結果 SPECIALn .nlのパス」（読み方を標準エラーに出す写しで作る。READMEを参照）。
# 言い張りが誤りなら、配列の範囲の外を読むので、受理した物をUBSanで動かせば誤受理が見える。答えを別に計算しない。
import sys,os,re,random,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
L,K,(a,b)=sys.argv[1],sys.argv[2:6],map(int,sys.argv[6:8]); SEEDS=[(x[1],open(x[2]).read()) for x in map(str.split,open(L))]
KIND=sorted({k for k,_ in SEEDS}); BY={k:[t for q,t in SEEDS if q==k] for k in KIND}; keep=os.environ.get('KEEP')
def gen(i,n=0):
    r=random.Random(i*100+n); k=KIND[i%len(KIND)]; t=r.choice(BY[k]); m={}
    t=re.sub(r'u8\((\d+)\)',lambda x:f'u8({m.setdefault(x[1],r.randrange(8))})',t)
    def lit(x): return f'{x[1]}({max(0,int(x[2])+r.choice((-1,1)))%(8 if x[1]=="u8" else 99)})'
    for _ in range(r.choice((0,0,1,1,2,3))):
        q=r.randrange(6)
        if q<2: c=list(re.finditer(r'\b(u8|usize)\((\d+)\)',t)); f=lit
        elif q==2: c=list(re.finditer(r' (<|<=|==) ',t)); f=lambda x:' '+r.choice(('<','<=','=='))+' '
        elif q==3:   # 欄の名前を入れ替える
            c=list(re.finditer(r'@(\w+)',t)); n=[x[1] for x in c]; f=lambda x:'@'+r.choice(n)
        elif q==4:   # 文を2度書く
            c=[x for x in re.finditer(r'\n( *)let \w+ ?= ?loan_write[^\n]*;(?=\n)',t)]; f=lambda x:x[0]+re.sub(r'let \w+',f'let dup{r.randrange(999)}',x[0],count=1)
        else:        # 渡す値を、見えている別の値に替える
            n=[x[1] for x in re.finditer(r'\blet (\w+)',t)]; c=list(re.finditer(r'(replace\(\w+, ?)(\w+)(?=\))',t)); f=lambda x:x[1]+r.choice(n)
        if c: x=r.choice(c); t=t[:x.start()]+f(x)+t[x.end():]
    # 言い張り：最後の loop の後（main の終わり）か、loop の中の文の後
    lines=t.split('\n'); mi=next((j for j,l in enumerate(lines) if 'fn main' in l),0); lp=[j for j,l in enumerate(lines) if re.search(r'\bloop ?\(',l) and j>mi] or [mi]
    lets=[j for j,l in enumerate(lines) if j>lp[-1] and re.search(r'^\s*let \w+ ?=.*;\s*$',l)]
    if not lets: return t
    j=r.choice(lets[-3:]) if r.random()<.75 else r.choice(lets); seen=[x[1] for l in lines[:j+1][mi:] for x in [re.search(r'\blet (\w+) ?=',l)] if x and 'loop' not in l]
    seen+=[x[1] for l in lines[mi:j] for x in [re.search(r'\blet (\w+) ?= ?loop',l)] if x and r.random()<.6]
    seen+=re.findall(r'\b\w+@\w+','\n'.join(lines[mi:j+1])); x,y=r.choice(seen),r.choice(seen); n=r.randrange(8); q=r.randrange(5); u=lambda v:v if r.random()<.25 else f'usize({v})'
    T=lambda n:f'let zt=Array<u8,{n}>{{{",".join(["u8(0)"]*n)}}}; '
    at=lambda e:f'let zi={e}; let zr=loan_read(zt){{|zz| let zv=array_span(zz); read(element(zv,zi))}}; '
    p=[T(max(1,n))+at(u(x)), T(8)+at(f'{u(x)} - usize({n})'), T(1)+f'if ({x} == u8({n})) {{ {at("usize(1)")} unit }} else {{ unit }};',
       T(8)+at(f'{u(x)} - {u(y)}'), T(1)+f'if ({x} == {y}) {{ unit }} else {{ {at("usize(1)")} unit }};'][q]
    lines.insert(j+1,' '+p); return '\n'.join(lines)
def mk(p): m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); return 'OK' if not p.returncode else f'{p.returncode}:'+(m[1] if m else 'CRASH' if p.returncode<0 else '?')
BAD=re.compile('BINDING|TYPE|ARITY|FIELD-PROFILE|CONVERSION-PROFILE|IF-RESULT|SYNTAX')   # 書き間違いなので、作り直す
def one(i):
    with tempfile.TemporaryDirectory() as d:
        f=lambda k,*o:mk(subprocess.run([k,*o,'i.nl'],cwd=d,capture_output=True,text=True)); e=x=''
        for n in range(12):
            t=gen(i,n); open(d+'/i.nl','w').write(t); o=f(K[1],'--check')
            if not BAD.search(o): break
        r=[f(k,'--check') for k in K]
        if r[1]=='OK' or r[3]=='OK' or r[2]=='OK':
            for k,v in ((K[1],r[1]),(K[2],r[2]),(K[3],r[3])):
                if v!='OK': continue
                w=f(k,'--emit-c17-to','o.c'); e=e or w
                if w!='OK': continue
                q=subprocess.run(['gcc-14','-std=c17','-O1','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','o.c','-o','o'],cwd=d,capture_output=True,text=True)
                if q.returncode: x='Cが組み立てられない '+q.stderr[:200]; break
                try: z=subprocess.run(['./o'],cwd=d,capture_output=True,text=True,timeout=5)
                except subprocess.TimeoutExpired: x=x or '終わらない'; continue
                if 'assertion failed' in z.stderr: x=x or '自分のassert'; break
                if z.returncode or z.stderr: x=f'!!! 誤受理 {os.path.basename(os.path.dirname(k))} {z.returncode} '+z.stderr[:160]; break
                x=x or '動いた'; break
    return i,t,r,e,x
if __name__=='__main__':
    c=collections.Counter(); g=lambda v:v if v=='OK' else 'x'
    with ThreadPoolExecutor(4) as ex:
        for i,t,(m,n,f,o),e,x in ex.map(one,range(a,b)):
            c['main/候補/最初/普通 '+'/'.join(map(g,(m,n,f,o)))]+=1; c[x[:12]]+=1
            for q in(m,n): c[('main ' if q is m else '候補 ')+q]+=q!='OK'
            bad='!!!' in x or '組み立て' in x or 'CRASH' in m+n+f+o or (m=='OK' and n!='OK') or (m!='OK' and n=='OK' and e!='OK') or (f!='OK' and not f.startswith('3:') and n=='OK')
            if n=='OK' and e!='OK': c['受理してCにならない '+e]+=1
            if bad: print('!!!',i,m,n,f,o,e,x)
            if keep and (bad or (m!='OK' and n=='OK')): os.makedirs(keep,exist_ok=True); open(f'{keep}/{i}.nl','w').write(t)
    print('==',a,b); [print('  ',k or '動かしていない',v) for k,v in sorted(c.items(),key=lambda x:-x[1]) if v]
