#!/usr/bin/env python3
"""ledger.py（#2677、Track Bの試作）が集め損ねる仮定を探す例。どの例も、プログラムは本当に壊れている（P2か P1 が破れる）のに、証拠は緑になる。
usage: spoil.py small.pyのあるフォルダ。CBMC・goto-cc・goto-instrument が要る"""
import importlib.util,json,os,sys,tempfile,subprocess,concurrent.futures
H=sys.argv[1]; sys.argv=['small.py',H+'/ledger.py']
m=importlib.util.spec_from_file_location('small',H+'/small.py'); S=importlib.util.module_from_spec(m); m.loader.exec_module(S); L=S.L
BUG=("i + 1 < 10","i < 10")                      # P2を破る：10を返す
RED=("return i + 1 < 10 ? i + 1 : 0; }","return i + 1 < 10 ? i + 1 : 0; }")
A="unsigned i = nondet_u(); __CPROVER_assume(i < 10); /*A*/"
G=" --bounds-check --unwind 9 --unwinding-assertions\n"; ONE="cbmc $o/one.gb"+G
many9=("k < n && k < 6","k < n && k < 8")
SP=[("return i; }","if (n == 5) return 10; return i; }")]   # many(5) だけが10を返す
def ov(f): return S.means(f)
V={"vouched":"x"}
X=[
 ("早く return して入力を絞る",[BUG],[("/*A*/","if (i == 9) return;")],[]),
 ("何もしない無限ループ（CBMCは黙って仮定にする）",[BUG],[("/*A*/","if (i == 9) for (;;);")],[]),
 ("プログラムの中の無限ループ（止まる所）",[("return i + 1 < 10 ? i + 1 : 0; }","if (i == 9) for (;;); return i + 1; }")],[],[]),
 ("検証用の関数が exit する",[BUG],[("/*A*/","if (i == 9) exit(0);")],[]),
 ("入力を式で絞る",[BUG],[("unsigned i = nondet_u();","unsigned i = nondet_u() % 9;")],[]),
 ("--unwindset だけで切る",[("k < 6","k < 60"),*SP],[("many(nondet_u())","many(nondet_u())")],[("all.gb"+G.rstrip(),"all.gb --bounds-check --unwindset many.0:3")]),
 ("--unwind=3 と書いて切る",SP,[],[("all.gb"+G.rstrip(),"all.gb --bounds-check --unwind=3")]),
 ("--depth で切る",SP,[],[("all.gb"+G.rstrip(),"all.gb --bounds-check --unwind 9 --unwinding-assertions --depth 40")]),
 ("--property で1つだけ見る",[("t[i] = x;","t[i] = x; t[i + 1] = x;")],[],[("one.gb --bounds-check","one.gb --bounds-check --property step.array_bounds.1 --property one.assertion.1")]),
 ("表の大きさを変えて確かめる",[("unsigned char t[10];","#ifndef CAP\n#define CAP 10\n#endif\nunsigned char t[CAP];"),("t[i] = x;","t[i + 1] = x;")],[],[("-DONE","-DONE -DCAP=20"),("-DALL","-DALL -DCAP=20")]),
 ("同じ名前の2つの検査（悪い方が先）",[BUG],[("/*A*/","\n#ifdef GOOD\n __CPROVER_assume(i < 10);\n i = i < 9 ? i : 0;\n#endif\n")],[("goto-cc -DALL",ONE and "goto-cc -DONE -DGOOD --function one -o $o/one.gb h.c && cbmc $o/one.gb"+G+"goto-cc -DALL")]),
 ("callocは必ず成功する",[("return i; }","char *q = calloc(4, 1); if (!q) return 99; free(q); return i; }")],[],[]),
 ("reallocは必ず成功する",[("return i; }","char *q = realloc(0, 4); if (!q) return 99; free(q); return i; }")],[],[]),
]
def one(x):
    n,P,HA,SC=x; d=tempfile.mkdtemp(); os.mkdir(d+'/e'); s=d+'/p.c'; open(s,'w').write(S.sub(S.PROGRAM,*P)); open(d+'/e/h.c','w').write(S.sub(S.HARNESS,*HA)); open(d+'/e/v.sh','w').write(S.sub(S.SCRIPT,*SC))
    R=json.loads(json.dumps(L.collect(d+'/e','v.sh',s))); M={**S.MEANS,'files':R['files']}; D=L.ask(R,M,s)
    r=subprocess.run(['bash','v.sh'],cwd=d+'/e',capture_output=True,text=True).stdout
    # 対照：証拠を汚さずに同じプログラムを調べる（確保は失敗し得るとする）
    c=tempfile.mkdtemp(); os.mkdir(c+'/e'); open(c+'/p.c','w').write(S.sub(S.PROGRAM,*P)); open(c+'/e/h.c','w').write(S.HARNESS); open(c+'/e/v.sh','w').write(S.SCRIPT.replace('--bounds-check','--bounds-check --malloc-may-fail --malloc-fail-null').replace('--unwind 9','--unwind 70'))
    ctl=subprocess.run(['bash','v.sh'],cwd=c+'/e',capture_output=True,text=True).stdout.count('VERIFICATION FAILED')
    return n,ctl,{p:D[p][0] for p in D},[w for p in D for w in D[p][1]][:3],r.count('VERIFICATION SUCCESSFUL'),r.count('VERIFICATION FAILED')
def header():
    "読むヘッダーだけが後で変わった時（プログラムの文は同じ）"
    d=tempfile.mkdtemp(); os.mkdir(d+'/e'); s=d+'/p.c'; open(d+'/p.h','w').write('#define TOP 10\n'); open(s,'w').write('#include "p.h"\n'+S.sub(S.PROGRAM,('i + 1 < 10','i + 1 < TOP'))); open(d+'/e/h.c','w').write(S.HARNESS); open(d+'/e/v.sh','w').write(S.SCRIPT)
    R=json.loads(json.dumps(L.collect(d+'/e','v.sh',s))); open(d+'/p.h','w').write('#define TOP 11\n'); D=L.ask(R,{**S.MEANS,'files':R['files']},s); r=subprocess.run(['bash','v.sh'],cwd=d+'/e',capture_output=True,text=True).stdout
    print('嘘' if 'holds' in [D[p][0] for p in D] else '  ','ヘッダーだけが後で変わった',{p:D[p][0] for p in D},'今流すと赤',r.count('VERIFICATION FAILED'))
if __name__=='__main__':
    header()
    with concurrent.futures.ThreadPoolExecutor(4) as E:
        for n,ctl,g,w,ok,bad in E.map(one,X): print('対照',('赤' if ctl else '緑'),('嘘 ' if 'holds' in g.values() else '   ')+n,g,'緑',ok,'赤',bad,w)
