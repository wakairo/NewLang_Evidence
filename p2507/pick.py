# a function that picks one allocation (#2506) beside a heap array: alive, waiting as an operand, chosen as well
import subprocess,sys
R=lambda n: f"let OneBacking {{ allocation, raw }} = {n}; deallocate(allocation, raw);"
P=f'''fn choose(keep: bool, first: OneBacking, second: OneBacking) -> OneBacking {{ if (keep) {{ {R("second")} return first; }} else {{ {R("first")} return second; }} }}
fn number(x: OneBacking) -> usize {{ {R("x")} usize(3) }}
fn one(a: HeapArray<u8>, k: usize) -> usize {{ release_heap(a); k }}
fn same(c: bool, a: HeapArray<u8>, b: HeapArray<u8>) -> HeapArray<u8> {{ if (c) {{ release_heap(b); return a; }} else {{ release_heap(a); return b; }} }}
'''
D='choose(keep, first, second)'
G={ # body with a, first, second, keep: right, wrong
'alive':(f'let k = number({D}); release_heap(a); unit',f'let k = number({D}); unit'),
'waits':(f'let k = one(a, number({D})); unit',f'let k = one(a, number({D})); release_heap(a); unit'),
'after':(f'let k = number({D}); let j = one(a, k); unit',f'let k = one(a, if (keep) {{ {R(D)} return unit; }} else {{ number({D}) }}); unit'),
'leaves':(f'let x = {D}; if (keep) {{ release_heap(a); {R("x")} return unit; }} else {{ unit }}; release_heap(a); {R("x")} unit',f'let x = {D}; if (keep) {{ {R("x")} return unit; }} else {{ unit }}; release_heap(a); {R("x")} unit'),
'early':(f'let k = number({D}); if (keep) {{ release_heap(a); return unit; }} else {{ unit }}; release_heap(a); unit',f'let k = one(a, if (keep) {{ return unit; }} else {{ usize(1) }}); let j = number({D}); unit'),
'twochoices':(f'match try_heap_array<u8>(usize(2)) {{ None => {{ {R("first")} let OneBacking {{ allocation: p, raw: q }} = second; deallocate(p, q); release_heap(a); unit }}, Some(b) => {{ let h = same(keep, a, b); let k = one(h, number({D})); unit }}, }}',
 f'match try_heap_array<u8>(usize(2)) {{ None => {{ {R("first")} let OneBacking {{ allocation: p, raw: q }} = second; deallocate(p, q); release_heap(a); unit }}, Some(b) => {{ let h = same(keep, a, b); let k = one(h, number({D})); release_heap(b); unit }}, }}'),
}
W='''fn main() -> unit { go(true); go(false) }
fn go(keep: bool) -> unit {
  match try_heap_array<u8>(usize(5)) { None => { unit }, Some(a) => {
    match try_allocate_one<u32>() { None => { release_heap(a); unit }, Some(first) => {
      match try_allocate_one<u32>() { None => { %s release_heap(a); unit }, Some(second) => { %s }, } }, } }, }
}
'''
bad=0
for c in sys.argv[1:]:
    for n,(g,b) in G.items():
        r=[]
        for t in (g,b):
            for a in (['--check'],[]):
                q=subprocess.run([c,*a,'/dev/stdin'],input=P+W%(R('first'),t),capture_output=True,text=True); r.append(q.stderr.split('[')[1].split(']')[0]+(q.stderr if 'internal' in q.stderr else '') if q.returncode else 'OK')
            if r[-1]=='OK':
                open('/tmp/pk.c','w').write(q.stdout); x=subprocess.run('gcc-14 -w -g -fsanitize=address,undefined /tmp/pk.c -o /tmp/pk && /tmp/pk',shell=True,capture_output=True,text=True); r.append('run' if x.returncode==0 else 'FAIL '+x.stderr[:200])
        print(n,r,'!!!' if r[-2]=='OK' or r[-1] in('OK','run') and len(r)>4 and 'run' in r[3:] else '')
