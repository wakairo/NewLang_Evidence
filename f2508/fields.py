# cp.py（写しと書換えの対）を、fieldの直接読み w@field に書き換えた版。加えて、読んだ後に書き換える対。受理はC17の出力まで流す。python3 fields.py newlangc…
import re,sys,subprocess
sys.path.insert(0,'../f2495/relation-review')
import cp
from cp import P,R,G,good,bad,w,Q
C={}
for n,s in cp.C.items():
    t=re.sub(r'let R \{ m, l, o \} = (\w+);',r'let m = \1@m; let l = \1@l; let o = \1@o;',s); t=re.sub(r'let O \{ x, k \} = (\w+);',r'let k = \1@k;',t)
    t=re.sub(r'let m = x@m; let l = x@l; let o = x@o;','let m = t@x@m; let l = t@x@l; let o = t@x@o;',t)
    if t!=s: C['cp-'+n]=t
def fix(x): return (x[0]+'let l9 = b@l; ','l9') if isinstance(x,tuple) and x[1]=='l9' else x
def pair(n,ok,no): ok,no=fix(ok),fix(no); C[n+'/ok']=P(*ok) if isinstance(ok,tuple) else P(ok); C[n+'/bad']=P(*no) if isinstance(no,tuple) else P(no)
def loopw(x): return f'loop (j = usize(0)) {{ if (j < i) {{ {x}continue(j + usize(1)); }} else {{ break unit; }} }}; '
B=f'let b = {good}; '; D=f'let b = {bad}; '; g=f'let g = {G}; '
rd='let l = b@l; '
pair('read-write',B+rd+w('b@l','w'),B+w('b@l','w')+rd)
pair('read-write-reread',B+rd+w('b@l','w')+'let q = b@l; ',(B+rd+w('b@l','w')+'let q = b@l; ','q'))
pair('stale',D+g+w('b@l','g')+rd,D+rd+g+w('b@l','g'))
pair('guard-old',f'let b = {bad}; '+rd+'let r1 = usize(8) - off; if (l <= r1) { unit } else { return u8(0); }; '+w('b@l','i'),(f'let b = {bad}; '+rd+'let r1 = usize(8) - off; if (l <= r1) { unit } else { return u8(0); }; '+w('b@l','i + usize(1)').replace('i + usize(1)','i')+'let q = b@l; let z = i; if (z < usize(9)) { unit } else { return u8(0); }; ','q'))
pair('guard-then-write',(D+'if (off < usize(9)) { unit } else { return u8(0); }; let l0 = b@l; let r0 = usize(8) - off; if (l0 <= r0) { unit } else { return u8(0); }; let q = b@l; '+w('b@l','i'),'q'),(D+'if (off < usize(9)) { unit } else { return u8(0); }; let l0 = b@l; let r0 = usize(8) - off; if (l0 <= r0) { unit } else { return u8(0); }; '+w('b@l','usize(8)')+'let q = b@l; ','q'))
pair('guard-direct',(D+'if (off < usize(9)) { unit } else { return u8(0); }; let l0 = b@l; let r0 = usize(8) - off; if (l0 <= r0) { unit } else { return u8(0); }; ','l9'),(D+'if (off < usize(9)) { unit } else { return u8(0); }; let l0 = b@l; let r0 = usize(8) - off; if (l0 <= r0) { unit } else { return u8(0); }; '+w('b@l','usize(8)'),'l9'))
pair('guard-direct-whole',(D+'if (off < usize(9)) { unit } else { return u8(0); }; let l0 = b@l; let r0 = usize(8) - off; if (l0 <= r0) { unit } else { return u8(0); }; '+w('b@m','i'),'l9'),(D+'if (off < usize(9)) { unit } else { return u8(0); }; let l0 = b@l; let r0 = usize(8) - off; if (l0 <= r0) { unit } else { return u8(0); }; '+w('b',R%(('usize(8)',)*3)),'l9'))
for nm,wr in [('arm','if (c) { %sunit } else { unit }; '),('loop',None),('arm-ret','if (c) { %sunit } else { return u8(0); }; ')]:
    W=lambda x: loopw(x) if wr is None else wr%x
    pair('guard-'+nm,(D+'if (off < usize(9)) { unit } else { return u8(0); }; let l0 = b@l; let r0 = usize(8) - off; if (l0 <= r0) { unit } else { return u8(0); }; '+W(w('b@m','i')),'l9'),(D+'if (off < usize(9)) { unit } else { return u8(0); }; let l0 = b@l; let r0 = usize(8) - off; if (l0 <= r0) { unit } else { return u8(0); }; '+W(w('b@l','usize(8)')),'l9'))
    pair('old-'+nm,B+rd+W(w('b@l','w')),B+W(w('b@l','w'))+rd)
    pair('gone-'+nm,D+g+W(w('b@l','w'))+w('b@l','g')+rd,D+rd+g+W(w('b@l','g')))
pair('loop-read-before',D+g+'let l = loop (j = usize(0), y = g) { if (j < i) { let z = b@l; continue(j + usize(1), y); } else { break y; } }; ',B+'let l = loop (j = usize(0), y = b@l) { if (j < i) { let z = b@l; '+w('b@l','w')+'continue(j + usize(1), z); } else { break y; } }; ')
pair('loop-guard-inside',D+'loop (j = usize(0)) { if (j < w) { let l = b@l; let r1 = usize(8) - off; if (l <= r1) { if (i < l) { return read(element(s, off + i)); } else { unit } } else { unit }; '+w('b@l','w')+'continue(j + usize(1)); } else { break unit; } }; let l = usize(0); ',D+'if (off < usize(9)) { unit } else { return u8(0); }; let l0 = b@l; let r0 = usize(8) - off; if (l0 <= r0) { unit } else { return u8(0); }; loop (j = usize(0)) { if (j < w) { let l = b@l; if (i < l) { return read(element(s, off + i)); } else { unit }; '+w('b@l','w')+'continue(j + usize(1)); } else { break unit; } }; let l = usize(0); ')
pair('issued',(B+'let q = b@l; ','q'),(f'let b = {R%("w","usize(8) - off","w")}; let q = b@l + usize(1); ' .replace('b@l + usize(1)','b@m'),'q'))
pair('two-fields',f'let b = {R%("w",G,"w")}; let a2 = b@m; let l = b@l; ',f'let b = {R%(G,"w","w")}; let a2 = b@m; let l = b@l; ')
C['call-write-read/bad']=Q(f'let b = {good}; let q = b@l; loan_write(b) {{ |z| put(z, w) }}; let l = b@l; ')
C['call-write-read/ok']=Q(f'let b = {good}; let l = b@l; loan_write(b) {{ |z| put(z, w) }}; let q = b@l; ')
C['param/bad']=Q(f'let b = {bad}; let q = b@l; if (q <= off) {{ unit }} else {{ return u8(0); }}; loan_write(b) {{ |z| put(z, w) }}; let l = b@l; ')
if __name__=='__main__':
    for n,s in C.items():
        r=[]
        for k in sys.argv[1:]:
            q=subprocess.run([k,'--check','/dev/stdin'],input=s,capture_output=True,text=True); t=q.stdout+q.stderr
            if q.returncode==0:
                e=subprocess.run([k,'/dev/stdin'],input=s,capture_output=True,text=True); r.append('OK' if e.returncode==0 else 'OK, C17: '+(e.stdout+e.stderr)[-90:].strip())
            else: r.append('CRASH' if q.returncode<0 else t[t.find('['):t.find(']')+1])
        print(('!!! ' if n.endswith('/bad') and any(x[:2]=='OK' for x in r) else ' x  ' if n.endswith('/ok') and r[0]!='OK' else '    ')+n,'|',' || '.join(r))
