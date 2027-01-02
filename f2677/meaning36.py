"""保証の記録（#2677、cycle36/b の assurance.py）：欄の意味を替えたのに、読む関数 raw の「答え」が `same behaviour` のままになる形を探す。
usage: meaning36.py ASSURANCE_DIR NEWLANGC"""
import sys,os,tempfile; sys.path.insert(0,sys.argv[1]); import assurance as A
K=sys.argv[2]; T='struct Text { n: u8, cap: u8 }\n'; RAW='fn raw(t: ref<read,Text>) -> u8 { read(t@n) }\n'; M='fn main() -> unit { unit }\n'
MK='fn mk(n: u8, cap: u8) -> Text { Text { n: n, cap: cap } }\n'; SET='fn set(t: ref<write,Text>, v: u8) -> unit { store(t@n, v) }\n'; X='u8(4) - k % u8(5)'; U='k % u8(5)'
EX='unchecked extern(c) fn fix(a: ref<write,Text>) -> u8;\n'
def sub(s): return s.replace('$',U),s.replace('$',X)
CF='struct Conf { k: u8 }\n'+MK+'fn open(c: ref<read,Conf>) -> Text { mk(read(c@k), u8(4)) }\n'; CS=sub('fn setc(c: ref<write,Conf>, k: u8) -> unit { store(c@k, $) }\n')
C=[('自分で組み立てる（対照）',*sub('fn open(k: u8) -> Text { Text { n: $, cap: u8(4) } }\n'),None),
 ('作る関数へ渡す数だけを替える',*sub(MK+'fn open(k: u8) -> Text { mk($, u8(4)) }\n'),None),
 ('作る関数を2段はさむ',*sub(MK+'fn mid(n: u8) -> Text { mk(n, u8(4)) }\nfn open(k: u8) -> Text { mid($) }\n'),None),
 ('書く関数へ渡す数だけを替える',*sub(SET+'fn use(t: ref<write,Text>, k: u8) -> unit { set(t, $) }\n'),None),
 ('作って貸して書く関数へ渡す',*sub(MK+SET+'fn open(k: u8) -> Text { let t = mk(u8(0), u8(4)); loan_write(t) { |w| set(w, $) }; t }\n'),None),
 ('欄の ref を返す関数を通す',*sub('fn at(t: ref<write,Text>) -> ref<write,u8> { t@n }\nfn use(t: ref<write,Text>, k: u8) -> unit { let r = at(t); store(r, $) }\n'),None),
 ('欄の ref を、数を書く関数へ渡す（対照）',*sub('fn put(r: ref<write,u8>, v: u8) -> unit { store(r, v) }\nfn use(t: ref<write,Text>, k: u8) -> unit { put(t@n, $) }\n'),None),
 ('条件だけが替わる',SET+'fn use(t: ref<write,Text>, k: u8) -> unit { if (k < u8(5)) { set(t, k) } else { unit } }\n',SET+'fn use(t: ref<write,Text>, k: u8) -> unit { if (k < u8(9)) { set(t, k) } else { unit } }\n',None),
 ('作る関数を、ほかの同じ型の関数に替える',*[MK+'fn rev(n: u8, cap: u8) -> Text { Text { n: cap, cap: n } }\nfn open(k: u8) -> Text { %s(k, u8(4)) }\n'%f for f in('mk','rev')],None),
 ('変種：作る関数へ渡す数',*[s.replace('Text { n: n, cap: cap }','Text { n: n, cap: cap }') for s in sub(MK+'fn open(k: u8) -> Text { if (k < u8(9)) { mk($, u8(4)) } else { mk(u8(0), u8(4)) } }\n')],None),
 ('Cからの入口が、作る関数へ数を渡す。約束の文だけが替わる',*[MK+'export(c) fn in(k: u8) -> u8 { let t = mk(k, u8(4)); loan_read(t) { |r| raw(r) } }\n']*2,('in: k is the size','in: k is the room')),
 ('Cの関数が返す数を、作る関数へ渡す。約束の文だけが替わる',*['unchecked extern(c) fn len() -> u8;\n'+MK+'fn open() -> Text { mk(len(), u8(4)) }\n']*2,('len: the size','len: the room')),
 ('2つの入口。数をCに預けて、返してもらう',*sub('unchecked extern(c) fn give(x: u8) -> unit;\nunchecked extern(c) fn back() -> u8;\n'+MK+'export(c) fn first(k: u8) -> unit { give($) }\nexport(c) fn then() -> u8 { let t = mk(back(), u8(4)); loan_read(t) { |r| raw(r) } }\n'),None),
 ('別の型の欄を通る。main がつなぐ',*[CF+x+'fn all() -> u8 { let c = Conf { k: u8(0) }; loan_write(c) { |w| setc(w, u8(3)) }; let t = loan_read(c) { |r| open(r) }; loan_read(t) { |r| raw(r) } }\n' for x in CS],None),
 ('別の型の欄を通る。誰もつながない',*[CF+x for x in CS],None),
 ('別の型の欄を通る。Cからの入口がつなぐ',*[CF+x+'export(c) fn go() -> u8 { let c = Conf { k: u8(0) }; loan_write(c) { |w| setc(w, u8(3)) }; let t = loan_read(c) { |r| open(r) }; loan_read(t) { |r| raw(r) } }\n' for x in CS],None),
 ('別の型の欄を、作る関数と入口の間の関数が読む',*[CF+x+'fn step(k: u8) -> Conf { let c = Conf { k: u8(0) }; loan_write(c) { |w| setc(w, k) }; c }\nexport(c) fn go(k: u8) -> u8 { let c = step(k); let t = loan_read(c) { |r| open(r) }; loan_read(t) { |r| raw(r) } }\n' for x in CS],None),
 ('関係ない関数（対照、same behaviour が正しい）',*['fn apart(y: u8) -> u8 { y / u8(%d) }\n'%d for d in(2,3)],None)]
bad=0
with tempfile.TemporaryDirectory() as d:
    for t,a,b,c in C:
        R=[]
        for i,s in enumerate((a,b)):
            open(f'{d}/{i}.nl','w').write(T+RAW+s+M); H=[]
            if c: open(f'{d}/c{i}.txt','w').write(c[i]); H=[f'{d}/c{i}.txt']
            R.append(A.record(K,f'{d}/{i}.nl','check',H))
        if not all(r['accepted'] for r in R): print('   受理されない',t,[r.get('refused') for r in R if not r['accepted']][0][:1]); continue
        pin=dict(name='p',files=[dict(path='0.nl',sha256=A.sha(open(f'{d}/0.nl','rb').read()))],of=[dict(id=q['id'],pin=q['pin']) for q in R[0]['rows'] if q['function']=='raw' and q['guarantee']=='answer']); import json; open(f'{d}/p.json','w').write(json.dumps([pin])); D=A.diff(*R); P=A.proofs(R[0],D,R[1],f'{d}/p.json')[0]['after']
        r=next(r for r in D['rows'] if r['function']=='raw' and r['guarantee']=='answer'); ok=r['after']=='same behaviour'; w=ok and '正しい' not in t; bad+=w
        print('!!!' if w else '   ',t,'→',r['after'],r.get('meaning',''),'／人の証明',P)
print('見落とし',bad)
