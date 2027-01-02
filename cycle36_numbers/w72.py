# how many of the 104 programs pass when the caller knows no more of step2 than one word
import subprocess,sys,collections
from concurrent.futures import ThreadPoolExecutor
L=[l.split('\t') for l in open('/tmp/t36e/archive/cycle36-sets/rest-LIST.tsv').read().split('\n')[1:] if l]; S=[l[0] for l in L if l[1].startswith('7-2')]
import re
ANY='fn stepN(a: usize, d: usize) -> usize { let r = d; %s r }'
F='fn stepN(a: usize, d: usize) -> usize { %s }'
W={'the body':F%'if (a > usize(0)) { a - usize(1) } else { a }','nothing':F%'d',
 'its range only':F%'if (d < usize(18446744073709551615)) { d } else { usize(0) }',
 'r <= a':F%'if (d <= a) { d } else { a }',
 'a <= r + 1':F%'let l = if (a > usize(0)) { a - usize(1) } else { usize(0) }; if (d >= l) { d } else { l }',
 'a - 1 <= r <= a':F%'let l = if (a > usize(0)) { a - usize(1) } else { usize(0) }; let r = if (d <= a) { d } else { a }; if (r >= l) { r } else { l }',
 'by exit: r = a - 1 where a > 0, or r = 0':F%'if (a > usize(0)) { a - usize(1) } else { usize(0) }',
 'by exit, without the condition: r = a - 1, or r = a':F%'if (d > usize(3)) { assert(a > usize(0)); a - usize(1) } else { a }',
 'by exit, without the condition: r = a - 1, or r = 0':F%'if (d > usize(3)) { assert(a > usize(0)); a - usize(1) } else { usize(0) }',
 'r < a, or r = a':F%'if (d < a) { d } else { a }','r < a, or r = 0':F%'if (d < a) { d } else { usize(0) }'}
B=sys.argv[1]
T={f:open('/tmp/v36/rest/'+f).read() for f in S}
def make(t,w):
    m=re.search(r'fn (step\d)\(a: usize\) -> usize \{ if \(a > usize\(0\)\) \{ a - usize\(1\) \} else \{ a \} \}',t); n=m[1]
    u=re.sub(re.escape(n)+r'\((\w+)\)',n+r'(\1, d)',t.replace(m[0],'@@')); assert u.count(', d)')>=1,t
    if 'g0: usize) -> u8' in u: u=u.replace('g0: usize) -> u8','g0: usize, d: usize) -> u8').replace('f(usize(7), usize(0))','f(usize(7), usize(0), usize(1))')
    return u.replace('@@',w.replace('stepN',n))
for n,w in W.items():
    R=list(ThreadPoolExecutor(4).map(lambda f:subprocess.run([B,'--check','/dev/stdin'],input=make(T[f],w),capture_output=True,text=True),S))
    bad=[(f,r.stderr.split('\n')[0]) for f,r in zip(S,R) if r.returncode]
    print(f'{len(S)-len(bad):4} of {len(S)}  {n}',collections.Counter(b[1].split('[')[1].split(']')[0] for b in bad)); 
    if 0<len(bad)<12 or n=='r <= a': print('     ',bad[:3])
