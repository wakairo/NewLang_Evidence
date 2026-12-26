# 2つのコンパイラを、置き場の全例で比べる。受理が減れば「後退」、増えた物は1本ずつCにして動かす。時間も受理と拒否に分けて出す。
#   python3 pooldiff.py 古い 新しい 例の置き場
import sys,os,re,subprocess,collections,time,tempfile
from concurrent.futures import ThreadPoolExecutor
A,B,P=sys.argv[1:4]; fs=[f for f in sorted(os.listdir(P)) if f.endswith('.nl')]
def chk(k,f):
    t=time.perf_counter()
    try: q=subprocess.run([k,'--check',P+'/'+f],capture_output=True,text=True,timeout=120)
    except subprocess.TimeoutExpired: return -99,'TIMEOUT',120
    m=re.search(r'\((\w+)\)\[([\w-]+)\]',q.stderr); return q.returncode,(m[1]+':'+m[2] if m else ''),time.perf_counter()-t
def one(f):
    a,b=chk(A,f),chk(B,f); r=''
    if b[0]==0:
        def emit(k,d,o):
            t=open(P+'/'+f,errors='replace').read(); x=['--emit-c-library',d+'/'+o] if 'export(c)' in t else ['--emit-c17-to',d+'/'+o+'.c']
            return None if 'extern(c' in t else subprocess.run([k,*x,P+'/'+f],capture_output=True,text=True).returncode
        with tempfile.TemporaryDirectory() as d:
            y=emit(B,d,'n')
            if a[0]==0:
                x=emit(A,d,'o')
                if x==0 and y: r='!!! Cにならなくなった'
                elif x==0 and y==0:
                    g=lambda o:re.sub(r'[0-9a-f]{40,}|"[on]\.h"','',open(f'{d}/{o}.c').read())
                    if g('o')!=g('n'): r='Cが違う'
            elif y: r='!!! 新しく受理してCにならない'
            elif y==0 and os.path.exists(d+'/n.c'):
                q=subprocess.run(['gcc-14','-std=c17','-O1','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','-x','c',d+'/n.c','-o',d+'/x'],capture_output=True,text=True)
                if q.returncode: r='ライブラリ' if 'main' in q.stderr else '!!! 組み立てられない'
                else:
                    try: q=subprocess.run([d+'/x'],capture_output=True,text=True,timeout=5); r='動いた' if not q.returncode and not q.stderr else 'assertで止まる' if 'assertion' in q.stderr else '!!! 壊れた '+q.stderr[:90]
                    except subprocess.TimeoutExpired: r='終わらない'
    return f,a,b,r
c=collections.Counter(); T={}; N=[]
with ThreadPoolExecutor(4) as ex:
    for f,a,b,r in ex.map(one,fs):
        k=('受理' if a[0]==0 else '拒否')+'→'+('受理' if b[0]==0 else '拒否'); c[k]+=1; T.setdefault(k,[]).append((a[2]*1e3,b[2]*1e3,f))
        if a[0] and b[0] and a[1]!=b[1]: c['診断が変わった '+a[1]+' → '+b[1]]+=1
        if b[0]<0 or k=='受理→拒否': print('!!! 後退',f,a[:2],b[:2])
        if k=='拒否→受理': N.append((f,a[1],r)); c['新しい受理：'+a[1]+' '+r[:14]]+=1
        elif r: c[r]+=1
        if '!!!' in r: print(r,f)
for k,v in c.most_common(): print('  ',k,v)
q=lambda v,p: sorted(v)[min(len(v)-1,int(len(v)*p))]
for k,v in T.items():
    for w,i in(('古い',0),('新しい',1)): x=[z[i] for z in v]; print(k,len(v),w,'中央 %.1f p95 %.1f p99 %.1f 最長 %.0f 合計 %.0f ms'%(q(x,.5),q(x,.95),q(x,.99),max(x),sum(x)))
open('/tmp/w/newacc.txt','w').write('\n'.join(map(str,N)))
