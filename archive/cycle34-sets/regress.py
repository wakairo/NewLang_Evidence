"""regress.py COMPILERS: the two reports of the owner (#2136 issuecomment-8281066126), fixed as programs. 2026's a674fc06 is the start of cycle 33, 5b1a13b0 its end.
replaced: one arm ends the owner and opens another, under a condition known only when it runs; the join is followed at once by the release, or by something else.
early: one arm ends b and returns a at once; what is left ends a and gives b. The same meaning in five spellings.
Each program goes through --check and C; what becomes C is run with ASan and UBSan for both conditions, every allocation failing in turn."""
import sys,subprocess,tempfile,pathlib,re
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'cycle33-sets')); import rewrite as W, measure as M
T={}
new='let g = close(a); open(u8(7))'
for arm,t in(('A',f'if (c) {{ {new} }} else {{ a }}'),('B',f'if (c) {{ a }} else {{ {new} }}')):
    def run(c,n,f,arm=arm):
        other=(c!=0)==(arm=='A'); v=0 if f==1 else 5
        if other: return (0 if f==2 else 7),2
        return v,1
    T[f'replaced.{arm}.let']=('',f'let a = open(u8(5)); let r = {t}; usize(close(r))',run)
    T[f'replaced.{arm}.direct']=('',f'let a = open(u8(5)); usize(close({t}))',run)
    T[f'replaced.{arm}.function']=(f'fn f(a: Slot, c: bool) -> u8 {{ let r = {t}; close(r) }}\n','usize(f(open(u8(5)), c))',run)
    T[f'replaced.{arm}.returned']=(f'fn f(a: Slot, c: bool) -> Slot {{ {t} }}\n','usize(close(f(open(u8(5)), c)))',run)
    T[f'replaced.{arm}.calc-between']=('',f'let a = open(u8(5)); let r = {t}; let x = n % usize(3); usize(close(r))',run)
    T[f'replaced.{arm}.pass-between']=('',f'let a = open(u8(5)); let r = pass({t}); usize(close(r))',run)
def early(c,n,f): return ((0 if f==1 else 5) if c else (0 if f==2 else 6)),2
for k,t in {'return':'if (c) { let g = close(b); return a; } else { unit }; let h = close(a); b','return-both':'if (c) { let g = close(b); return a; } else { let h = close(a); return b; }','rest-in-else':'if (c) { let g = close(b); return a; } else { let h = close(a); }; b','value':'if (c) { let g = close(b); a } else { let h = close(a); b }','let':'let r = if (c) { let g = close(b); a } else { let h = close(a); b }; r'}.items():
    T['early.'+k]=(f'fn f(a: Slot, b: Slot, c: bool) -> Slot {{ {t} }}\n','usize(close(f(open(u8(5)), open(u8(6)), c)))',early)
def text(kind,k): f,b,_=T[k]; return (W.PTR if kind=='ptr' else W.HEAP)+W.COMMON+f+f'export(c) fn go(c: bool, n: usize) -> usize {{ {b} }}\n'
def ask(c,src,run):
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); (d/'a.nl').write_text(src); R=[]
        for e in(['--check','a.nl'],['--emit-c-library','l','a.nl']):
            p=subprocess.run([c,*e],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); R.append('ok' if p.returncode==0 else m[1] if m else str(p.returncode))
        return (R[0] if R[0]==R[1] else '/'.join(R))+(', '+M.native(d,run,False) if R[1]=='ok' else '')
if __name__=='__main__':
    V=sys.argv[1:]; print('| program | '+' | '.join(f'{k} {v.split("/")[-1]}' for v in V for k in('ptr','heap'))+' |\n'+'| --- '*(1+2*len(V))+'|')
    for k in T: print(f'| {k} | '+' | '.join(ask(v,text(o,k),T[k][2]) for v in V for o in('ptr','heap'))+' |')
