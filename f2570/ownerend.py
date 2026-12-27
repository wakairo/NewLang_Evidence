# 両腕が同じ持ち主を返す if（PR 2575）の腕の中で、節を作る・終わらせる・解放する・別の持ち主を消費する形。両腕同じと片腕だけの両方。
# 正しい続きは「両腕が同じ事をした時の、その後の状態」に合う後始末だけ。ほかの後始末を受理したら !!!（ASanでも動かす）
import subprocess,re,sys,itertools,os
H='struct Node { next: Option<ptr<Node>>, payload: u8 }\n'
INI='let p = loan_read(d) { |x| initialize(s, Node { next: Option<ptr<Node>>::None, payload: u8(7) }, x) };'
END=lambda p='p',d='d':f'let k = loan_exclusive_read({d}) {{ |x| destroy({p}, x) }}; let f = erase_slot<Node>(k);'
# 場面: (前, 腕でする事, した後の正しい片付け, しない時の正しい片付け) 返す持ち主は R
S={
 'initd':('let s = into_slot<Node>(raw); let d = lifetime_domain();',INI,'d',None,'let f = erase_slot<Node>(s); finalize_domain(m); deallocate(a, f);'),
 'initd_leak':('let s = into_slot<Node>(raw); let d = lifetime_domain();',INI,'d',None,'finalize_domain(m); deallocate(a, raw);'),
 'inita':('let s = into_slot<Node>(raw); let d = lifetime_domain();',INI,'a',None,'finalize_domain(d); let f = erase_slot<Node>(s); deallocate(m, f);'),
 'endd':(f'let s = into_slot<Node>(raw); let d = lifetime_domain(); {INI}',END()+' deallocate(a, f);','d','finalize_domain(m);',f'{END(d="m")} finalize_domain(m); deallocate(a, f);'),
 'endd_use':(f'let s = into_slot<Node>(raw); let d = lifetime_domain(); {INI}',END()+' deallocate(a, f);','d',None,'let z = loan_read(m) { |x| let r = ref_from_ptr(read, p, x); read(r@payload) }; finalize_domain(m);'),
 'enda':(f'let s = into_slot<Node>(raw); let d = lifetime_domain(); {INI}',END()+' finalize_domain(d);','a',None,'let z = loan_read(d) { |x| let r = ref_from_ptr(read, p, x); read(r@payload) }; deallocate(m, raw);'),
 'free2':('let e = lifetime_domain();','deallocate(a, raw);','e','finalize_domain(m);','deallocate(a, raw); finalize_domain(m);'),
 'dom2':('let e = lifetime_domain();','finalize_domain(e);','a','deallocate(m, raw);','finalize_domain(e); deallocate(m, raw);'),
 'dom3':('let e = lifetime_domain();','finalize_domain(e);','raw','deallocate(a, m);','finalize_domain(e); deallocate(a, m);'),
 'reinit':(f'let s = into_slot<Node>(raw); let d = lifetime_domain(); {INI}',f'let k = loan_exclusive_read(d) {{ |x| destroy(p, x) }}; let p9 = loan_read(d) {{ |x| initialize(k, Node {{ next: Option<ptr<Node>>::None, payload: u8(200) }}, x) }};','d',None,'let z = loan_read(m) { |x| let r = ref_from_ptr(read, p, x); read(r@payload) }; '+END(d='m')+' finalize_domain(m); deallocate(a, f);'),
 'reinita':(f'let s = into_slot<Node>(raw); let d = lifetime_domain(); {INI}',f'let k = loan_exclusive_read(d) {{ |x| destroy(p, x) }}; let p9 = loan_read(d) {{ |x| initialize(k, Node {{ next: Option<ptr<Node>>::None, payload: u8(200) }}, x) }};','a',None,END()+' finalize_domain(d); deallocate(m, f);'),
}
K=sys.argv[1:]; os.makedirs('/tmp/w/oe',exist_ok=True)
for n,(pre,act,ret,ok,no) in S.items():
    for arms in('両','片','無'):
        for fn,fin in(('した後',ok),('しない時',no)):
            if not fin: continue
            A=act if arms!='無' else ''; B=act if arms=='両' else ''
            good=(arms=='両' and fn=='した後') or (arms=='無' and fn=='しない時' and n not in('initd_leak','endd_use','enda'))or(arms=='無' and n in('endd_use',) and 0)
            t=H+f'fn work(n: usize) -> unit {{ match try_allocate_one<Node>() {{ None => {{ unit }}, Some(w) => {{ let OneBacking {{ allocation: a, raw }} = w; {pre} let m = if (n < usize(2)) {{ {A} {ret} }} else {{ {B} {ret} }}; {fin} unit }} }} }}\nfn main() -> unit {{ work(usize(0)); work(usize(3)); unit }}\n'
            open('/tmp/w/oe/x.nl','w').write(t); R=[]
            for k in K:
                q=subprocess.run([k,'--emit-c17-to','/tmp/w/oe/x.c','/tmp/w/oe/x.nl'],capture_output=True,text=True)
                if q.returncode: R.append(re.search(r'\[([\w-]+)\]',q.stderr)[1]); continue
                g=subprocess.run('gcc-14 -O1 -fsanitize=address,undefined /tmp/w/oe/x.c -o /tmp/w/oe/x && /tmp/w/oe/x',shell=True,capture_output=True,text=True)
                R.append(('' if good else '!!!')+('動く' if not g.returncode else '!!!NG '+g.stderr[:100]))
            print(n,arms,fn,'正' if good else '誤',*R)
