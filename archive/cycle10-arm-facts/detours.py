# As it was run for PR 2504: the carried value takes one more step (8 kinds) before it is compared. HIDDEN = the unpacked private halves.
import json,re,subprocess,collections,sys
from concurrent.futures import ThreadPoolExecutor
F='/home/user/NewLang_Evidence/archive/cycle10-arm-facts/'
S=[z for f in(F+'public.jsonl','HIDDEN/arm-facts.jsonl',F+'defs-public.jsonl','HIDDEN/defs-hidden.jsonl') for z in map(json.loads,open(f)) if re.search(r'^ if \(n ',z['source'],re.M) and 'loop (' not in z['source'] and 'x: u64' not in z['source'] or 0]
c='c' ; M={'copy':'let k0 = n;','join-same':'let k0 = if (n == usize(3)) { n } else { n };','divide':'let k0 = n / usize(1);','remainder':'let k0 = n % usize(1000);','join-zero':'let k0 = if (n < usize(900)) { n } else { usize(0) };','option':'let o0 = Option<usize>::Some(n); let k0 = match o0 { None => { usize(0) }, Some(k9) => { k9 }, };','add':'let k0 = if (n < usize(900)) { n + usize(0) } else { usize(0) };','assert':'assert(n < usize(900)); let k0 = n;'}
def ck(n,t): return subprocess.run([f'/tmp/s/{n}/newlangc','--check','/dev/stdin'],input=t,capture_output=True,text=True).returncode==0
J=[(m,z['expected'],re.sub(r'^ if \(n ',f' {x}\n if (k0 ',z['source'],count=1,flags=re.M)) for z in S if 1 for m,x in M.items()]
with ThreadPoolExecutor(3) as p: R=list(p.map(lambda j:(j[0],j[1],ck('b2',j[2]),ck('b3',j[2])),J))
C=collections.Counter(R)
for m in M: print(m,'safe: main',sum(v for k,v in C.items() if k[0]==m and k[1]=='safe' and k[2]),'cand',sum(v for k,v in C.items() if k[0]==m and k[1]=='safe' and k[3]),'| unsafe accepted: main',sum(v for k,v in C.items() if k[0]==m and k[1]!='safe' and k[2]),'cand',sum(v for k,v in C.items() if k[0]==m and k[1]!='safe' and k[3]),'of',sum(v for k,v in C.items() if k[0]==m and k[1]!='safe'))
