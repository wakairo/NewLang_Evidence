"""bytes.py NEWLANGC... -- what is known of the bytes of a Storage, over arms, rounds and early ways out (#2703)."""
import subprocess,sys,collections,itertools,re
from concurrent.futures import ThreadPoolExecutor
W='loan_read(raw) { |s| storage_write_byte(s, usize(0), byte(u8(1))); unit }; '
# bytes that were Defined are Unspecified again: a slot is made of them and erased
E0='let sl = into_slot<Counter>({a}); let {b} = erase_slot<Counter>(sl); '
RD='loan_read({r}) {{ |s| let v = storage_read_byte(s, usize(0)); let x = u8(v); unit }}; '
RL='loan_read(raw) { |s| let v = storage_read_byte(s, usize(0)); let x = u8(v); unit }; '
AT={'straight':(lambda o:o,1,1),'arm':(lambda o:f'if (c) {{ {o}unit }} else {{ unit }}; ',0,1),'both arms':(lambda o:f'if (c) {{ {o}unit }} else {{ {o}unit }}; ',1,1),
'match':(lambda o:f'match z {{ None => {{ unit }}, Some(q) => {{ {o}unit }}, }}; ',0,1),
'rounds':(lambda o:f'loop (i = usize(0)) {{ if (i < k) {{ {o}continue(i + usize(1)); }} else {{ break unit; }} }}; ',0,1),
'rounds of no number':(lambda o:f'loop () {{ if (c) {{ {o}continue(); }} else {{ break unit; }} }}; ',0,1),
'break first':(lambda o:f'loop (i = usize(0)) {{ if (c) {{ break unit; }} else {{ unit }}; {o}break unit; }}; ',0,1),
'break after':(lambda o:f'loop (i = usize(0)) {{ if (c) {{ {o}break unit; }} else {{ unit }}; break unit; }}; ',0,1),
'always in a round':(lambda o:f'loop (i = usize(0)) {{ {o}if (i < k) {{ continue(i + usize(1)); }} else {{ break unit; }} }}; ',1,1),
'read in the next round':(lambda o:f'loop (i = usize(0)) {{ if (i == usize(1)) {{ {RL}unit }} else {{ unit }}; if (i < k) {{ if (c) {{ {o}unit }} else {{ unit }}; continue(i + usize(1)); }} else {{ break unit; }} }}; ',0,1),
'inner loop':(lambda o:f'loop (i = usize(0)) {{ if (i < k) {{ loop (j = usize(0)) {{ if (j < i) {{ {o}continue(j + usize(1)); }} else {{ break unit; }} }}; continue(i + usize(1)); }} else {{ break unit; }} }}; ',0,1)}
def progs():
    for (n,(f,always,maybe)),before,op in itertools.product(AT.items(),('written','unwritten'),('write','erase','erase, write')):
        o={'write':W,'erase':None,'erase, write':None}[op]
        pre=W if before=='written' else ''
        if op!='write':
            if n!='straight': continue   # the erased Storage has another name
            body=pre+E0.format(a='raw',b='raw1')+('' if op=='erase' else W.replace('(raw)','(raw1)')); r='raw1'; good=before=='written' or op=='erase, write'   # a slot that is never initialized leaves the bytes
        else: body=pre+f(o); r='raw'; good=before=='written' or always
        t=f'struct Counter {{ amount: u32 }}\nfn work(c: bool, k: usize, z: Option<u8>) -> unit {{ match try_allocate_one<Counter>() {{ None => {{ unit }}, Some(grant) => {{ let OneBacking {{ allocation, raw }} = grant; {body}{RD.format(r=r)}deallocate(allocation, {r}); unit }}, }} }}\nexport(c) fn go(c: bool, k: usize) -> usize {{ work(c, k, if (c) {{ Option<u8>::None }} else {{ Option<u8>::Some(u8(1)) }}); usize(0) }}\nfn main() -> unit {{ unit }}\n'
        yield f'{n}/{before}/{op}',good,t
for b in sys.argv[1:]:
    for n,g,t in progs():
        q=subprocess.run([b,'--check','/dev/stdin'],input=t,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr)
        print('!!!!' if q.returncode==0 and not g else '    ','right' if g else 'WRONG',n,q.returncode,m and m[1],'' if q.returncode in(0,) else q.stderr[:110].split('error')[-1] if g else '')
