"""`assert` の行が「続く」と言われた後に、新しい版で本当に偽になる組（#2677、第35回の版の `reaches`）。前の版では、どの呼出しでも偽にならない。
usage: reach35.py assurance.py newlangc [-v]"""
import sys,subprocess,json,tempfile,os
A,K=sys.argv[1:3]; M='fn main() -> unit { unit }\n'
STOP='fn h(x: u8) -> unit { let b = x > u8(200); assert(b) }\n'; GO_='fn h(x: u8) -> unit { let b = x < u8(200); assert(b) }\n'
SPIN='fn h(x: u8) -> unit { loop (i = x) { if (i < u8(201)) { continue(i); } else { break unit; } } }\n'; END='fn h(x: u8) -> unit { unit }\n'
N='fn n(x: u8) -> unit { let a = x < u8(1); assert(a); h(x) }\n'
LOOP='export(c) fn go() -> u8 { loop (i = u8(0)) { if (i < u8(3)) { n(i); continue(i + u8(1)); } else { break i; } } }\n'
REC='fn r(i: u8) -> u8 { if (i < u8(3)) { n(i); r(i + u8(1)) } else { i } }\nexport(c) fn go() -> u8 { r(u8(0)) }\n'
TWICE='export(c) fn go() -> u8 { n(u8(0)); n(u8(1)); u8(0) }\n'
ONCE='export(c) fn go(k: u8) -> u8 { n(k); u8(0) }\n'
MID='fn n(x: u8) -> unit { let a = x < u8(1); assert(a); unit }\nfn m(x: u8) -> unit { n(x); h(x) }\n'
L=[ # 名前、前、後、n の assert は続いてよいか、約束の文（前、後）
('くり返しの中で呼ぶ。n は assert の後で h を呼ぶ。前の h は必ず止まる',STOP+N+LOOP,GO_+N+LOOP,False),
('同じ。前の h は終わらない',SPIN+N+LOOP,END+N+LOOP,False),
('再帰の中で呼ぶ',STOP+N+REC,GO_+N+REC,False),
('間に1つ関数を置く（くり返し）',STOP+MID+LOOP.replace('n(i)','m(i)'),GO_+MID+LOOP.replace('n(i)','m(i)'),False),
('間に1つ関数を置く（再帰）',STOP+MID+REC.replace('n(i)','m(i)'),GO_+MID+REC.replace('n(i)','m(i)'),False),
('2回並べて呼ぶ',STOP+N+TWICE,GO_+N+TWICE,False),
('h をくり返しの側で呼ぶ',STOP+MID.split('fn m')[0]+LOOP.replace('n(i);','n(i); h(i);'),GO_+MID.split('fn m')[0]+LOOP.replace('n(i);','n(i); h(i);'),False),
('1回だけ呼ぶ（続いてよい）',STOP+N+ONCE.replace('k: u8','').replace('n(k)','n(u8(0))'),GO_+N+ONCE.replace('k: u8','').replace('n(k)','n(u8(0))'),True),
('引数の無い入口。前の約束は「呼ばない」',*['export(c) fn go() -> u8 { let a = false; assert(a); u8(0) }\n']*2,False,'go: C never calls this.\n','go: C may call this at any time.\n'),
('引数のある入口。前の約束は「0だけ」',*['export(c) fn go(k: u8) -> u8 { let a = k < u8(1); assert(a); u8(0) }\n']*2,False,'go: k is 0.\n','go: k is anything.\n'),
('引数のある入口。条件に引数が出ない。前の約束は「呼ばない」',*['export(c) fn go(k: u8) -> u8 { let a = false; assert(a); k }\n']*2,False,'go: C never calls this.\n','go: k is anything.\n'),
('入口を1度しか呼べない（前の h は止まる）。約束は「最初の呼出しだけ k は0」',STOP+N+ONCE,GO_+N+ONCE,False,'go: k is 0 in the first call, and anything in a later one.\n','go: k is 0 in the first call, and anything in a later one.\n'),
('入口の下の関数。前の約束は「入口を呼ばない」',*['fn n() -> unit { let a = false; assert(a); unit }\nexport(c) fn go() -> u8 { n(); u8(0) }\n']*2,False,'go: C never calls this.\n','go: C may call this at any time.\n'),
('関係ない入口の約束だけが変わる（続いてよい）',*['export(c) fn go(k: u8) -> u8 { let b = k / u8(2); let a = b < u8(200); assert(a); k }\nexport(c) fn other(k: u8) -> u8 { k }\n']*2,True,'other: k is 0.\n','other: k is anything.\n'),
('先に呼ぶ Cの関数が戻らない、という約束が消える',*['unchecked extern(c) fn quit(c: u8) -> unit;\nexport(c) fn go() -> u8 { quit(u8(1)); let a = false; assert(a); u8(0) }\n']*2,False,'quit: it does not come back.\n','quit: it may come back.\n'),
]
def sh(*a): return subprocess.run(a,capture_output=True,text=True)
bad=0
for n,a,b,ok,*w in L:
    for mode in('check','assume'):
        with tempfile.TemporaryDirectory() as d:
            p=lambda x:d+'/'+x; open(p('a.nl'),'w').write(a+M); open(p('b.nl'),'w').write(b+M); C=[[],[]]
            if w:
                for i,t in enumerate(w): os.mkdir(p(str(i))); open(p(f'{i}/c.txt'),'w').write(t); C[i]=['--contract',p(f'{i}/c.txt')]
            r=sh(sys.executable,A,'record',K,p('a.nl'),'--contracts',mode,*C[0]); open(p('o.json'),'w').write(r.stdout)
            q=sh(sys.executable,A,'diff',p('o.json'),K,p('b.nl'),'--contracts',mode,'--json',*C[1])
            try: D=json.loads(q.stdout)
            except ValueError: print('??',n,mode,(r.stderr+q.stderr)[-300:],sh(K,'--check',p('a.nl')).stderr[:200]); bad+=1; continue
            if not D['accepted']: print('?? 断られた',n,D['refused']); bad+=1; continue
            R=[x['after'] for x in D['rows'] if x['operation']=='assert' and x['function'] in('n','go')]; f=not ok and 'continues' in R; bad+=f
            print('!!' if f else '  ',mode,'続いてよい' if ok else '続いてはいけない',n,'｜',R)
print('誤った「続く」など',bad)
