import sys,itertools,subprocess; sys.path.insert(0,'/tmp/v36'); import m3c
from concurrent.futures import ThreadPoolExecutor
P='p: ptr<N>, r: ptr<N>, q: ptr<N>, c: bool, e: bool, s: ref<read,LifetimeDomain>'; O=m3c.O
v={'r':f'{O}::Some(r)','p':f'{O}::Some(p)','n':f'{O}::None'}
node=lambda x:'{ let w = ref_from_ptr(write, q, s); store(w, N { k: u8(5), next: %s }) }; '%v[x]
link=lambda x:'{ let w = ref_from_ptr(write, q, s); store(w@next, %s) }; '%v[x]
def ops():
  base={f'{k}{x}':f(x) for k,f in(('N',node),('L',link)) for x in 'rpn'}
  for n in(2,3):
    for o in itertools.product(base,repeat=n):
      if len({x[0] for x in o})<2: continue
      for cnd in itertools.product((0,1),repeat=n):
        yield ' '.join(a+('?' if c else '') for a,c in zip(o,cnd)),''.join((f'if ({"ce"[i%2]}) {{ {base[a]}unit }} else {{ unit }}; ' if c else base[a]) for i,(a,c) in enumerate(zip(o,cnd)))
X={n:m3c.S+f'fn g({P}) -> unit {{ {b}unit }}\n'+m3c.go('g(a, b, d, c, e, s)') for n,b in ops()}
def truth(n):  # can d.next be b (k=200) at the end, with d.next = b before
  bad=False
  for c,e in itertools.product((0,1),repeat=2):
    cur='r'
    for i,o in enumerate(n.split()):
      if not o.endswith('?') or (c,e)[i%2]: cur=o[1]
    bad|=cur=='r'
  return bad
B=['/tmp/v36/st','/tmp/v36/stb','/tmp/v36/m3/alone']
if __name__=='__main__':
  L=list(X); R=list(ThreadPoolExecutor(3).map(lambda n:[subprocess.run([b,'--check','/dev/stdin'],input=X[n],capture_output=True,text=True).returncode for b in B],L))
  print(len(L),'wrong',sum(map(truth,L)))
  for i,b in enumerate(B): a=[n for n,r in zip(L,R) if r[i]==0]; w=[n for n in a if truth(n)]; print(b,'accepted',len(a),'WRONG',len(w),w[:6])
