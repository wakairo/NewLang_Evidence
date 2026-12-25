# loop の入口の証明に、後で確かめた条件が混ざらないか。python3 entry.py newlangc…
import subprocess,sys
UP=False
def L(init): return f'loop (i = {init}) {{ if (d) {{ if ({"i < n" if UP else "usize(0) < i"}) {{ continue(i {"+" if UP else "-"} usize(1)); }} else {{ break i; }} }} else {{ break i; }} }}'
S='fn f(n: usize, m: usize, c: bool, d: bool) -> usize {\n'
M='\n}\nfn main() -> unit { unit }\n'  # 呼ばない。定数で呼ぶと、呼出しごとの検査が先に断って見えなくなる
G='if (m <= n) { n - v } else { usize(0) }'
def body(v,pre='',top='',use=f'let a = {G}; ',bad='let b = n - v; b'): return top+S+pre+v+'\n '+use+bad+M
C={}
def add(n,v,**k):
    C[n+'/ok']=body(v,bad='a',**k); C[n+'/bad']=body(v,**k)
    C[n+'/arms-bad']=body(v,use='',bad=f'if (m <= n) {{ n - v }} else {{ n - v }}',**k)
    C[n+'/first-bad']=body(v,use='',bad=f'let b = n - v; let a = {G}; a',**k)
def forms():
    add('plain','let v = '+L('m')+';')
    add('arm','let v = if (c) { '+L('m')+' } else { usize(0) };')
    add('arm-arm','let v = if (c) { if (d) { '+L('m')+' } else { usize(0) } } else { usize(0) };')
    add('match','let o = if (c) { Option<usize>::Some(m) } else { Option<usize>::None }; let v = match o { None => { usize(0) }, Some(k) => { '+L('m')+' }, };')
    add('block','let v = { let k = '+L('m')+'; k };')
    add('call','let v = g(m, d);',top='fn g(m: usize, d: bool) -> usize { '+L('m')+' }\n')
    add('call-n','let v = g(n, m, d);',top='fn g(n: usize, m: usize, d: bool) -> usize { '+L('m')+' }\n')
    add('call-arm','let v = if (c) { g(n, m, d) } else { usize(0) };',top='fn g(n: usize, m: usize, d: bool) -> usize { if (d) { '+L('m')+' } else { let k = '+L('m')+'; k } }\n')
    add('loop-in-loop','let v = loop (j = usize(0)) { let k = '+L('m')+'; if (c) { break k; } else { if (j < usize(3)) { continue(j + usize(1)); } else { break k; } } };')
    add('two-loops','let w = '+L('m')+'; let v = '+L('w')+';')
    add('two-loops-arm','let w = if (c) { '+L('m')+' } else { usize(0) }; let v = if (d) { '+L('w')+' } else { w };')
    add('field','let p = P { a: m, b: n }; let v = if (c) { '+L('p@a')+' } else { usize(0) };',top='struct P { a: usize, b: usize }\n')
    add('sum','let o = if (c) { let k = '+L('m')+'; Option<usize>::Some(k) } else { Option<usize>::None }; let v = match o { None => { usize(0) }, Some(k) => { k }, };')
    add('break-guard','let v = loop (i = m) { if (d) { if (usize(0) < i) { continue(i - usize(1)); } else { break i; } } else { if (c) { break i; } else { break usize(0); } } };')
forms(); D=C; C={}; UP=True  # 数え上げ：i <= n は、後で確かめる m <= n が無いと入口で成り立たない
forms(); D.update({'up-'+k:v for k,v in C.items()}); C=D
# the guard is inside the loop, or on another edge of it
C['inside-after/bad']=S+'loop (i = m) { if (d) { if (i <= n) { let a = n - i; if (usize(0) < i) { continue(i - usize(1)); } else { break a; } } else { break usize(0); } } else { let b = n - i; break b; } }'+M
C['inside-entry/bad']=S+'let v = loop (i = m, k = usize(0)) { let x = if (k <= n) { usize(1) } else { usize(0) }; if (d) { if (m <= n) { if (usize(0) < i) { continue(i - usize(1), k); } else { break n - i; } } else { break usize(0); } } else { break n - i; } }; v'+M
C['outer-loop-later/bad']=S+'loop (j = usize(0)) { let v = '+L('m')+'; if (m <= n) { let a = n - v; if (j < usize(3)) { continue(j + usize(1)); } else { break a; } } else { break n - v; } }'+M
C['return-later/bad']=S+'let v = if (c) { '+L('m')+' } else { usize(0) }; if (d) { if (m <= n) { return n - v; } else { return usize(0); } } else { unit }; n - v'+M
C['assert-later/bad']=S+'let v = if (c) { '+L('m')+' } else { usize(0) }; if (d) { assert(m <= n); return n - v; } else { unit }; n - v'+M
def run(k,s):
    q=subprocess.run([k,'--check','/dev/stdin'],input=s.encode(),capture_output=True,timeout=60); t=(q.stdout+q.stderr).decode(errors='replace')
    return 'OK' if q.returncode==0 else t[t.find('['):t.find(']')+1] or t[:80]
if __name__=='__main__':
    for n,s in C.items():
        r=[run(k,s) for k in sys.argv[1:]]; print('!!!' if n.endswith('bad') and 'OK' in r else '   ',n,r)
