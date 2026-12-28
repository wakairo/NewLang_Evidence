"""名前の無い場所（引き受けた ref の先）を、別の物とみなす所が残っていないか（PR 2622 の 356bddf3）。python3 aside.py newlangc worktree [x]
r = 引き受けた ref、w = 書ける ref、両方とも a を指しうる。悪 = 断るのが正しい（n=1 の時、実際に同じ物）。良 = 同じ形で、書く先と読む先が確かに別、または書いた後に知識を使わない"""
import sys,re,subprocess,tempfile
K,T=sys.argv[1:3]; ns={}
exec(open(T+'/tests/p2557/unchecked.py').read().split('# The number of `unchecked`')[0].replace('newlangc, cc, sanitizer, *others = sys.argv[1:]','newlangc=cc=sanitizer="none"; others=[]').replace('newlangc, cc, sanitizer = sys.argv[1:4]','newlangc=cc=sanitizer="none"'),ns)
program,lent,P,R,STABLE=[ns[x] for x in 'program lent P R STABLE'.split()]
W="let w = ref_from_ptr(write, a, s); store(w@k, u8(1)); "
C="let i = read({r}); if (i < u8(2)) {{ {w}; u8(1) - read({r}) }} else {{ u8(0) }}"
c=lambda r,w:C.format(r=r,w=w)
F={}
def bad(n,f,u): F['悪 '+n]=program(f,P+lent(R+W+u+' u8(0)'))
def good(n,f,u): F['良 '+n]=program(f,P+lent(R+W+u+' u8(0)'))
put='fn put(w: ref<write,u8>, r: ref<read,u8>) -> u8 { '+c('r','store(w, u8(9))')+' }\n'
whole='fn putl(w: ref<write,L>, r: ref<read,L>) -> u8 { '+c('r@k','store(w@k, u8(9))')+' }\n'
# 引数の持ち方
bad('じかに',put,'let j = put(w@k, r@k);')
bad('丸ごと',whole,'let j = putl(w, r);')
bad('丸ごと書き替え','fn rp(w: ref<write,L>, r: ref<read,L>) -> u8 { '+c('r@k','let o = replace(w, L { next: Option<ptr<L>>::None, k: u8(9) })')+' }\n','let j = rp(w, r);')
bad('欄と丸ごと','fn mx(w: ref<write,u8>, r: ref<read,L>) -> u8 { '+c('r@k','store(w, u8(9))')+' }\n','let j = mx(w@k, r);')
bad('丸ごとと欄','fn mx(w: ref<write,L>, r: ref<read,u8>) -> u8 { '+c('r','store(w@k, u8(9))')+' }\n','let j = mx(w, r@k);')
bad('structに入れた ref','struct H { q: ref<read,L>, }\nfn mh(w: ref<write,L>, h: H) -> u8 { let r = h.q; '+c('r@k','store(w@k, u8(9))')+' }\n','let j = mh(w, H { q: r });')
bad('structに入れた ref 分解','struct H { q: ref<read,L>, }\nfn mh(w: ref<write,L>, h: H) -> u8 { let H { q } = h; '+c('q@k','store(w@k, u8(9))')+' }\n','let j = mh(w, H { q: r });')
bad('Optionに入れた ref','fn mo(w: ref<write,L>, h: Option<ref<read,L>>) -> u8 { match h { Some(q) => { '+c('q@k','store(w@k, u8(9))')+' }, None => { u8(0) }, } }\n','let j = mo(w, Option<ref<read,L>>::Some(r));')
bad('関数が返した ref','fn me(q: ref<read,L>) -> ref<read,L> { q }\n'+whole,'let r2 = me(r); let j = putl(w, r2);')
bad('関数が返した欄の ref','fn me(q: ref<read,L>) -> ref<read,u8> { q@k }\n'+put,'let r2 = me(r); let j = put(w@k, r2);')
bad('選んだ ref','fn me(q: ref<read,L>, z: ref<read,L>, n: usize) -> ref<read,L> { if (n < usize(5)) { q } else { z } }\n'+whole,'let z = ref_from_ptr(read, a, s); let r2 = me(r, z, n); let j = putl(w, r2);')
bad('選んだ ref 関数の外',whole,'let z = ref_from_ptr(read, b, s); let r2 = if (n < usize(5)) { r } else { z }; let j = putl(w, r2);')
bad('3段',whole+'fn p2(w: ref<write,L>, r: ref<read,L>) -> u8 { putl(w, r) }\nfn p3(r: ref<read,L>, w: ref<write,L>) -> u8 { p2(w, r) }\n','let j = p3(r, w);')
bad('3つの引数',"fn p3(w: ref<write,u8>, v: ref<read,u8>, r: ref<read,u8>) -> u8 { "+c('r','store(w, u8(9))')+" }\n",'let v = ref_from_ptr(read, b, s); let j = p3(w@k, v@k, r@k);')
bad('ref から作り直した ref',whole,'let t = ref_from_ptr(read, ptr_from_ref(r), s); let j = putl(w, t);')
bad('2回目の unchecked',whole,'let r2 = unchecked ref_from_ptr(read, p, s); let j = putl(w, r2);')
# 知識は呼ぶ側に、書くのは要約の中
bad('呼ぶ側が覚える','fn put1(w: ref<write,u8>) -> unit { store(w, u8(9)) }\n','let i = read(r@k); if (i < u8(2)) { put1(w@k); let j = u8(1) - read(r@k); unit } else { unit };')
bad('呼ぶ側が覚える 丸ごと','fn put1(w: ref<write,L>) -> unit { store(w@k, u8(9)) }\n','let i = read(r@k); if (i < u8(2)) { put1(w); let j = u8(1) - read(r@k); unit } else { unit };')
bad('読むのも要約','fn put1(w: ref<write,L>) -> unit { store(w@k, u8(9)) }\nfn get(q: ref<read,L>) -> u8 { read(q@k) }\n','let i = get(r); if (i < u8(2)) { put1(w); let j = u8(1) - get(r); unit } else { unit };')
bad('assertで覚える','fn put1(w: ref<write,L>) -> unit { store(w@k, u8(9)) }\n','if (read(r@k) < u8(2)) { put1(w); assert(read(r@k) < u8(2)); let j = u8(1) - read(r@k); unit } else { unit };'.replace('assert(read(r@k) < u8(2)); ',''))
bad('写しと引く','fn put1(w: ref<write,L>) -> unit { store(w@k, u8(9)) }\n','let i = read(r@k); put1(w); let j = i - read(r@k);')
bad('つなぎの種類','fn cut(w: ref<write,L>, q: ptr<L>) -> unit { store(w@next, Option<ptr<L>>::Some(q)) }\n','match read(r@next) { None => { cut(w, b); let j = match read(r@next) { None => { u8(1) }, Some(z) => { u8(0) }, }; let q2 = u8(3) / j; unit }, Some(z) => { unit }, };')
bad('つなぎの種類 関数の中','fn cut(w: ref<write,L>, r: ref<read,L>, q: ptr<L>) -> u8 { match read(r@next) { None => { store(w@next, Option<ptr<L>>::Some(q)); let j = match read(r@next) { None => { u8(1) }, Some(z) => { u8(0) }, }; u8(3) / j }, Some(z) => { u8(0) }, } }\n','let j = cut(w, r, b);')
# 書く関数が ptr を受け取る（引数の ptr と ref が同じ物）
ptrw='fn pw(o: ptr<L>, r: ref<read,L>, '+STABLE+') -> u8 { let w = ref_from_ptr(write, o, s); '+c('r@k','store(w@k, u8(9))')+' }\n'
F['悪 ptrで書く']=program(ptrw,P+lent(R+'let j = pw(a, r, s); u8(0)'))
F['悪 ptrで書く 証明ずみの ref']=program(ptrw,lent('let r = ref_from_ptr(read, a, s); let w = ref_from_ptr(write, a, s); store(w@k, u8(1)); let j = pw(a, r, s); u8(0)'))
F['悪 ptrで書く 2段']=program(ptrw+'fn pw2(o: ptr<L>, r: ref<read,L>, '+STABLE+') -> u8 { pw(o, r, s) }\n',P+lent(R+'let j = pw2(a, r, s); u8(0)'))
F['悪 書く関数の中で unchecked']=program('fn pu(w: ref<write,L>, o: ptr<L>, '+STABLE+') -> u8 { let r = unchecked ref_from_ptr(read, o, s); '+c('r@k','store(w@k, u8(9))')+' }\n',P+lent(W+'let j = pu(w, p, s); u8(0)'))
F['悪 書く関数の中で unchecked 渡す']=program(whole+'fn pu(w: ref<write,L>, o: ptr<L>, '+STABLE+') -> u8 { let r = unchecked ref_from_ptr(read, o, s); putl(w, r) }\n',P+lent(W+'let j = pu(w, p, s); u8(0)'))
F['悪 両方とも ptr']=program('fn pp(x: ptr<L>, o: ptr<L>, '+STABLE+') -> u8 { let w = ref_from_ptr(write, x, s); let r = unchecked ref_from_ptr(read, o, s); '+c('r@k','store(w@k, u8(9))')+' }\n',P+lent(W+'let j = pp(a, p, s); u8(0)'))
F['悪 両方とも ptr 渡す']=program(whole+'fn pp(x: ptr<L>, o: ptr<L>, '+STABLE+') -> u8 { let w = ref_from_ptr(write, x, s); let r = unchecked ref_from_ptr(read, o, s); putl(w, r) }\n',P+lent(W+'let j = pp(a, p, s); u8(0)'))
F['悪 両方とも ptr どちらも証明ずみ']=program(whole+'fn pp(x: ptr<L>, o: ptr<L>, '+STABLE+') -> u8 { let w = ref_from_ptr(write, x, s); let r = ref_from_ptr(read, o, s); putl(w, r) }\n',lent(W+'let j = pp(a, a, s); u8(0)'))
F['悪 くり返しの中の unchecked']=program(whole,P+lent(W+'loop (i = u8(0)) { if (i < u8(3)) { let r = unchecked ref_from_ptr(read, p, s); let j = putl(w, r); store(w@k, u8(1)); continue(i + u8(1)); } else { break i; } }'))
# 良
good('続けて読む','fn get(q: ref<read,L>) -> u8 { read(q@k) }\n','let i = get(r); let i2 = get(r);')
good('写し合い','fn cp(w: ref<write,u8>, r: ref<read,u8>) -> unit { store(w, read(r)) }\n','cp(w@k, r@k);')
good('別の物に書く','fn cp(w: ref<write,u8>, r: ref<read,u8>) -> unit { store(w, read(r)) }\n','cp(w@k, r@k); let i = read(w@k);')
good('違う型の欄','fn cp(w: ref<write,L>, r: ref<read,u8>, q: ptr<L>) -> unit { store(w@next, Option<ptr<L>>::Some(q)) }\n','cp(w, r@k, b);')
# 貸出しの外へ持ち出した ptr（loan が終わった後、a か b を終わらせてから使う）
Z='let z = loan_read(d) { |s| '+R+'ptr_from_ref(r) }; '
USE=lent('let q = ref_from_ptr(read, z, s); read(q@k)')
F['良 持ち出した ptr 両方とも生きている']=program('',P+Z+USE)
F['悪 持ち出した ptr 終わった後']=program('',P+Z+USE,ended=True)
F['悪 持ち出した ptr 終わった後 関数']=program('fn bk(p: ptr<L>, '+STABLE+') -> ptr<L> { let r = unchecked ref_from_ptr(read, p, s); ptr_from_ref(r) }\n',P+'let z = loan_read(d) { |s| bk(p, s) }; '+USE,ended=True)
F['悪 くり返しで持ち出した ptr']=program('',P+'let z = loan_read(d) { |s| loop (i = u8(0), c = p) { let r = unchecked ref_from_ptr(read, c, s); if (i < u8(3)) { continue(i + u8(1), ptr_from_ref(r)); } else { break c; } } }; '+USE,ended=True)
def one(t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(t); h.flush(); q=subprocess.run([K,'--check',h.name],capture_output=True,text=True); e=subprocess.run([K,h.name],capture_output=True,text=True)
    m=re.search(r'error\(([^)]*)\)\[([^\]]+)\]: (.*)',q.stderr); return q.returncode,(m.groups() if m else ''),len(re.findall('vouches',e.stdout)),e.returncode
n=0; t={}
for k,v in F.items():
    rc,m,rec,ec=one(v); x=k[0]+('受理' if rc==0 else '断る'); t[x]=t.get(x,0)+1
    if k[0]=='悪' and rc==0: n+=1; print('!!! 誤受理',k,'記録',rec)
    elif len(sys.argv)>3 or (rc==0)!=(ec==0) or (rc and m and ('syntax' in m[0] or m[0]=='semantic' or 'P10' in m[1])): print(k,rc,m,rec)
print(len(F),'本 誤受理',n,t)
