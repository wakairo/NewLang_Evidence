import sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
sys.argv=[sys.argv[0]]
P=lambda D,g:(t2.P+D) if 'opt(' in g else D
exec(open('/tmp/p18/t5.py').read().split("main=open(")[0]); A=dict(T)
exec(open('/tmp/p18/t4.py').read().split("exec(open(")[0]); A.update(T)
src=open('/tmp/p18/t3.py').read().split("if __name__")[0]; exec(src); A.update(T)
import tgt2
A.update({'tgt '+k:v for k,v in tgt2.C.items()})
OC='sum E { A(usize), B(usize) }\nfn h(p: ref<write,E>) -> unit { store(p, E::B(usize(1))) }'
A.update({
'held payload':(OC,'let e = E::A(usize(1)); loan_write(e) { |x| h(x) };','let e = E::A(usize(1)); loan_write(e) { |x| match x { A(w) => { h(x); let q = read(w); unit }, B(w) => { unit }, } };'),
'held payload, unused after':(OC,'let e = E::A(usize(1)); loan_write(e) { |x| h(x) };','let e = E::A(usize(1)); loan_write(e) { |x| match x { A(w) => { h(x) }, B(w) => { unit }, } };'),
'joined ref':('fn h(p: ref<write,usize>) -> unit { store(p, usize(9)) }','let a = usize(1); let b = usize(1); loan_write(a) { |x| loan_write(b) { |y| let z = if (n < usize(1)) { x } else { y }; h(z) } }; let r = usize(3);'+IX,'let a = usize(1); let b = usize(1); loan_write(a) { |x| loan_write(b) { |y| let z = if (n < usize(1)) { x } else { y }; h(z) } }; let r = a;'+IX),
'heap span':(t3.ST,t3.C3+'loan_write(c) { |z| h(subspan(array_span(z), usize(0), usize(1))) }; '+t3.R1('c'),t3.C3+'if (n <= usize(3)) { loan_write(c) { |z| h(subspan(array_span(z), usize(0), n)) } } else { unit }; '+t3.R1('c')),
'heavy fact':('fn h(x: usize) -> usize { '+'let y = x % usize(64); '+''.join('if (y == usize(%d)) { return x; } else { unit }; '%i for i in range(20))+'x }','if (n < usize(3)) { let r = h(n);'+IX+' unit } else { unit };','if (n < usize(30)) { let r = h(n);'+IX+' unit } else { unit };'),
})
if __name__=='__main__':
  N=int(open('/tmp/p18/mutn').read())
  seen={}
  def pr(n):
    D,g,b=A[n]; out=[]
    b0=[run('/tmp/p18/nloff',f(P(D,g),*q)) for q in Q(g,b)]
    if [x[0]==0 for x in b0]!=[1,0,0,0]: return n,'NOT A PAIR '+str([x[0] for x in b0])+(b0[0][1] or 'both ok')[:140],[]
    if [run('/tmp/p18/nl_h',f(P(D,g),*q)) for q in Q(g,b)]!=b0: out.append('DIFF')
    for i in range(1,N+1):
        a=False
        for k,q in enumerate(Q(g,b)):
            if k==0: continue
            for xc in ({},{'XC':'0'}):
                p=subprocess.run(['/tmp/p18/nl_m3','--check','/dev/stdin'],input=f(P(D,g),*q),capture_output=True,text=True,env={**os.environ,**xc,'XF':str(i)}); a|=p.returncode==0
        if a: out.append(i)
    return n,'',out
  with ThreadPoolExecutor(4) as e:
    for n,x,o in e.map(pr,A):
        print(n,x,o)
        for i in o: seen.setdefault(i,n)
  names=dict(l.rstrip('\n').split('\t') for l in open('/tmp/p18/mutnames3.txt'))
  print('\nNO EXAMPLE'); [print(i,names[str(i)]) for i in range(1,N+1) if i not in seen]
