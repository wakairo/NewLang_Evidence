# Cが変わった例だけを両方の版で動かして、終わり方と出力を比べる。   python3 emitrun.py 古い 新しい 置き場
import sys,os,re,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
A,B,P=sys.argv[1:4]; fs=[f for f in sorted(os.listdir(P)) if f.endswith('.nl') and re.search('ptr',open(P+'/'+f,errors='replace').read())]
def one(f):
    with tempfile.TemporaryDirectory() as d:
        r=[subprocess.run([k,'--emit-c17-to',f'{d}/{n}.c',P+'/'+f],capture_output=True,text=True).returncode for k,n in((A,'a'),(B,'b'))]
        if r[1]: return f,'後退' if not r[0] else ''
        g=lambda n:re.sub(r'[0-9a-f]{40,}','',open(f'{d}/{n}.c').read())
        if not r[0] and g('a')==g('b'): return f,'同じC'
        o=[]
        for n in('a','b')if not r[0] else('b',):
            for x in(['gcc-14','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all'],['gcc-14','-O3'],['clang','-O3']):
                q=subprocess.run([*x,'-std=c17','-w',f'{d}/{n}.c','-o',d+'/x'],capture_output=True,text=True)
                if q.returncode: o.append('組み立て'); continue
                q=subprocess.run([d+'/x'],capture_output=True,text=True,timeout=20); o.append((q.returncode,q.stdout,bool(q.stderr)))
        return f,('動いて一致' if o[0]==(0,'',False) else '一致 '+str(o[0])) if len(set(o))==1 else '!!! 違う '+str(o)
with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,fs))
print(len(fs),collections.Counter(r[:40] for _,r in R)); [print(f,r) for f,r in R if '!!!' in r or r=='後退']
