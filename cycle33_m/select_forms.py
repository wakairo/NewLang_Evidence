"""§18.1e が Deferred とする形を、HeapArray の持ち主と、ptr の持ち主で並べる（#2657）。
使い方: select_forms.py NEWLANGC。--check とCの生成だけを見る。"""
import subprocess,sys,re,tempfile,os
N=sys.argv[1]; D=tempfile.mkdtemp()
OWN='''struct O { at: ptr<u8>, alloc: Allocation, life: LifetimeDomain }
fn mk(g: OneBacking, v: u8) -> O { let OneBacking { allocation: al, raw: rw } = g; let se = into_slot<u8>(rw); let li = lifetime_domain(); let pt = loan_read(li) { |s| initialize(se, v, s) }; O { at: pt, alloc: al, life: li } }
fn fin(o: O) -> unit { let O { at, alloc, life } = o; let e = loan_exclusive_read(life) { |z| destroy(at, z) }; let r = erase_slot<u8>(e); finalize_domain(life); deallocate(alloc, r) }
'''
K={'HeapArray':dict(pre='struct O { d: HeapArray<u8>, n: u8 }\nfn mk(g: HeapArray<u8>, v: u8) -> O { O { d: g, n: v } }\nfn fin(o: O) -> unit { let O { d, n } = o; release_heap(d) }\n',new='try_heap_array<u8>(usize(2))',
  re='let O { d, n } = a; O { d: d, n: n }',chg='loan_write(a@d) { |r| let s = array_span(r); if (len(s) > usize(0)) { store(element(s, usize(0)), u8(9)) } else { unit } }; a',
  mix=None),
'ptr':dict(pre=OWN,new='try_allocate_one<u8>()',re='let O { at, alloc, life } = a; O { at: at, alloc: alloc, life: life }',
  chg='let O { at, alloc, life } = a; loan_read(life) { |s| store(ref_from_ptr(write, at, s), u8(9)) }; O { at: at, alloc: alloc, life: life }',
  mix='let O { at: pa, alloc: aa, life: la } = a; let O { at: pb, alloc: ab, life: lb } = b; fin(O { at: pa, alloc: ab, life: la }); O { at: pb, alloc: aa, life: lb }')}
def prog(k,choose,extra='',call='choose(p, a, b)'):
    d=K[k]; return d['pre']+extra+f'''fn choose(p: bool, a: O, b: O) -> O {{ {choose} }}
export(c) fn go(p: bool) -> unit {{ match {d['new']} {{ None => {{ unit }}, Some(g) => {{ let a = mk(g, u8(1)); match {d['new']} {{ None => {{ fin(a); unit }}, Some(h) => {{ let b = mk(h, u8(2)); let k = {call}; let m = u8(1); fin(k); unit }}, }} }}, }} }}
'''
def forms(k):
    d=K[k]; S='sum T { X, Y }\n'
    yield '今選んでいる形',prog(k,'if (p) { fin(b); a } else { fin(a); b }')
    yield 'return で返す',prog(k,'if (p) { fin(b); return a; } else { fin(a); return b; }')
    yield '片方だけ return',prog(k,'if (p) { fin(b); return a; } else { unit }; fin(a); b')
    yield '腕の中で組み直す',prog(k,'if (p) { fin(b); '+d['re']+' } else { fin(a); b }')
    yield '腕の中で中身を変える',prog(k,'if (p) { fin(b); '+d['chg']+' } else { fin(a); b }')
    yield '腕の中で新しく作る',prog(k,'if (p) { fin(b); a } else { match '+d['new']+' { None => { fin(a); b }, Some(g) => { fin(a); fin(b); mk(g, u8(3)) }, } }')
    yield 'match の腕で選ぶ',prog(k,'let t = if (p) { T::X } else { T::Y }; match t { X => { fin(b); a }, Y => { fin(a); b }, }',S)
    yield 'loop の break で選ぶ',prog(k,'loop (i = u8(0)) { if (p) { fin(b); break a; } else { fin(a); break b; } }')
    yield 'loop の仮引数で運ぶ',prog(k,'fin(b); loop (x = a, i = u8(0)) { if (i < u8(2)) { continue(x, i + u8(1)); } else { break x; } }')
    if d['mix']: yield '別の元を混ぜて組む（断るのが正しい）',prog(k,'if (p) { fin(b); a } else { '+d['mix']+' }')
def ask(s):
    f=os.path.join(D,'x.nl'); open(f,'w').write(s); o=[]
    for a in(['--check'],['--emit-c-library',os.path.join(D,'x')]):
        r=subprocess.run([N,*a,f],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]: (.{0,90})',r.stderr+r.stdout); o.append('通る' if r.returncode==0 else m[1]+(' '+m[2] if len(sys.argv)>2 else '') if m else f'exit {r.returncode}')
    return ' / '.join(o)
for k in K:
    print('##',k)
    for n,s in forms(k): print('-',n,'：',ask(s))
