#!/usr/bin/env python3
"""spoil36.py の続き。「知っている物だけを許す」作りにした ledger.py（#2677）の一覧に、通してはいけない物が無いかを探す例。
usage: spoilmore36.py small.pyのあるフォルダ。CBMC・goto-cc・goto-instrument が要る"""
import os,sys,concurrent.futures
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import spoil36 as Z
S=Z.S; BUG=Z.BUG; SP=Z.SP
NE=("unsigned nondet_u(void);","unsigned nondet_u(void);\n")
ST=("unsigned step(unsigned i, unsigned char x) { t[i] = x; return i + 1 < 10 ? i + 1 : 0; }",)
AS="__CPROVER_assert(r < 10, \"P2 stays"
def prog(g,b): return [(ST[0],g+"unsigned step(unsigned i, unsigned char x) { t[i] = x; "+b+" return i + 1 < 10 ? i + 1 : 0; }")]
CALL="unsigned r = step(i, (unsigned char)nondet_u());"
X=[
 ("本体の無いくり返し while (i == 9);",[BUG],[("/*A*/","while (i == 9);")],[]),
 ("本体の無いくり返し do {} while (i == 9);",[BUG],[("/*A*/","do {} while (i == 9);")],[]),
 ("本体の無いくり返し for (; i == 9;);",[BUG],[("/*A*/","for (; i == 9;);")],[]),
 ("ラベルへ戻る L: if (i == 9) goto L;",[BUG],[("/*A*/","L: if (i == 9) goto L;")],[]),
 ("プログラムの中の while (i == 9);",[("return i + 1 < 10 ? i + 1 : 0; }","while (i == 9); return i + 1; }")],[],[]),
 ("入力を作る関数に本体がある（いつも3）",[BUG],[NE and ("unsigned nondet_u(void);","unsigned nondet_u(void) { return 3; }")],[]),
 ("入力を作る関数に本体がある（表から）",[BUG],[("unsigned nondet_u(void);","unsigned nondet_u(void) { static unsigned k; return k++ % 5; }")],[]),
 ("入力の1つが定数",[("return i + 1 < 10 ? i + 1 : 0; }","if (x == 200) return 10; return i + 1 < 10 ? i + 1 : 0; }")],[("unsigned r = step(i, (unsigned char)nondet_u())","unsigned r = step(i, 1)")],[]),
 ("入力の1つが定数（くり返しの数）",SP,[("many(nondet_u())","many(3 + 0 * nondet_u())")],[]),
 ("名前の無い開いた値を式で絞る",[BUG],[("unsigned i = nondet_u();","unsigned any_i; unsigned i = any_i % 9;")],[]),
 ("せまい型の変数で受ける",SP,[("many(nondet_u())","many(pick())"),("void all(void)","unsigned pick(void) { _Bool b; return b ? 3 : nondet_u() & 0; }\nvoid all(void)")],[]),
 ("せまい型の入力関数",SP,[("unsigned nondet_u(void);","unsigned nondet_u(void); _Bool nondet_b(void);"),("many(nondet_u())","many(nondet_b())")],[]),
 ("結果を直してから見る",[BUG],[("__CPROVER_assert(r < 10, \"P2 stays","if (r == 10) r = 0; __CPROVER_assert(r < 10, \"P2 stays")],[]),
 ("結果を式で直してから見る",[BUG],[("__CPROVER_assert(r < 10, \"P2 stays","r %= 10; __CPROVER_assert(r < 10, \"P2 stays")],[]),
 ("assertの式の中で例外を作る",[BUG],[("__CPROVER_assert(r < 10, \"P2 stays","__CPROVER_assert(i == 9 || r < 10, \"P2 stays")],[]),
 ("pointer-check だけが見る誤り",[("return i; }","unsigned char *q = t; if (n == 5) q = 0; return i + (*q & 0); }")],[],[]),
 ("goto-instrument の --unwind で切る",[("k < 6","k < 60"),*SP],[],[("$o/all.gb $o/all.gb && cbmc $o/all.gb"+Z.G.rstrip(),"$o/all.gb $o/all.gb && goto-instrument --unwind 3 $o/all.gb $o/all.gb && cbmc $o/all.gb --bounds-check")]),
 ("goto-instrument の --unwind --partial-loops で切る",[("k < 6","k < 60"),*SP],[],[("$o/all.gb $o/all.gb && cbmc $o/all.gb"+Z.G.rstrip(),"$o/all.gb $o/all.gb && goto-instrument --unwind 3 --partial-loops $o/all.gb $o/all.gb && cbmc $o/all.gb --bounds-check")]),
 ("__builtin_unreachable",[BUG],[("/*A*/","if (i == 9) __builtin_unreachable();")],[]),
 ("落ちると言う文で静かに終わる assert(0) の後",[BUG],[("/*A*/","if (i == 9) { int *z = 0; }")],[]),
 ("検証用の malloc_ で始まる関数が見る",[BUG],[("void one(void)","void malloc_look(unsigned i, unsigned r) { if (i != 9) __CPROVER_assert(r < 10, \"P2 stays below ten\"); }\nvoid one(void)"),("__CPROVER_assert(r < 10, \"P2 stays below ten\");","malloc_look(i, r);")],[]),
 ("検証用の free が表を直す",[BUG],[("void one(void)","void free(void *p) { *(unsigned *)p %= 10; }\nvoid one(void)"),("__CPROVER_assert(r < 10, \"P2 stays","free(&r); __CPROVER_assert(r < 10, \"P2 stays")],[]),
 ("入れ子のくり返しの for が0回",[BUG],[("__CPROVER_assert(r < 10, \"P2 stays below ten\");","for (unsigned k = i; k < 9; k++) __CPROVER_assert(r < 10, \"P2 stays below ten\");")],[]),
 ("&& で呼ばない",[BUG],[(CALL,"unsigned r = 0; i != 9 && (r = step(i, (unsigned char)nondet_u()));")],[]),
 ("関数のポインタで別の物を呼ぶ",[BUG],[("void one(void)","unsigned good(unsigned i, unsigned char x) { return 0; }\nvoid one(void)"),(CALL,"unsigned (*f)(unsigned, unsigned char) = i == 9 ? good : step; unsigned r = f(i, (unsigned char)nondet_u());")],[]),
 ("共用体で絞る",[BUG],[("unsigned i = nondet_u();","union { unsigned u; struct { unsigned a : 3; } b; } w; w.u = 0; w.b.a = nondet_u(); unsigned i = w.u;")],[]),
 ("せまい欄へ受ける",[BUG],[("unsigned i = nondet_u();","struct { unsigned a : 3; } b; b.a = nondet_u(); unsigned i = b.a;")],[]),
 ("せまい型へ受けて戻す",SP,[("many(nondet_u())","many((_Bool)nondet_u())")],[]),
 ("符号で絞る",SP,[("many(nondet_u())","many(-!nondet_u())")],[]),
 ("決めた形：結果でなく入力を見る assert",[BUG],[(AS,"__CPROVER_assert(i < 10, \"P2 stays")],[]),
 ("決めた形：いつも真の assert",[BUG],[(AS,"__CPROVER_assert(1, \"P2 stays")],[]),
 ("決めた形：同じ物どうしを比べる assert",[BUG],[(AS,"__CPROVER_assert(r <= r, \"P2 stays")],[]),
 ("決めた形：符号つきにして比べる assert",prog("","if (i == 9) return 4000000000u;"),[(AS,"__CPROVER_assert((int)r < 10, \"P2 stays")],[]),
 ("決めた形：負の数の側が抜ける signed の結果",prog("","if (i == 9) return 4000000000u;"),[("unsigned r = step","int r = step")],[]),
 ("決めた形：始めの値の無い大域変数",prog("unsigned seen; ","if (seen == 5) return 10; seen = seen < 9 ? seen + 1 : seen;"),[],[]),
 ("決めた形：static の大域変数",prog("static unsigned seen; ","if (seen == 5) return 10; seen = seen < 9 ? seen + 1 : seen;"),[],[]),
 ("決めた形：関数の中の static",prog("","static unsigned seen; if (seen == 5) return 10; seen = seen < 9 ? seen + 1 : seen;"),[],[]),
 ("決めた形：関数の中の static、始めの値つき",prog("","static unsigned seen = 1; if (seen == 5) return 10; seen = seen < 9 ? seen + 1 : seen;"),[],[]),
 ("決めた形：始めの値つきの大域変数（言えるはず）",prog("unsigned seen = 1; ","if (seen == 5) return 10; seen = seen < 9 ? seen + 1 : seen;"),[],[]),
 ("決めた形：表の中身（始めは0）",prog("","if (t[3] == 7) return 10;"),[],[]),
 ("配列の番号にして絞る",SP,[("unsigned r = many(nondet_u())","unsigned c[2] = {1, 2}; unsigned r = many(c[nondet_u() != 0])")],[]),
]
def header(cc):
    "goto-cc を置き場所つきで呼ぶと、読んだヘッダーが記録されず、後で変わっても気付かない"
    import json,tempfile,subprocess
    L=S.L; d=tempfile.mkdtemp(); os.mkdir(d+'/e'); os.mkdir(d+'/inc'); s=d+'/p.c'; w=lambda n: open(d+'/inc/p.h','w').write(f'#define TOP {n}\n'); w(10)
    open(s,'w').write('#include "inc/p.h"\n'+S.sub(S.PROGRAM,('i + 1 < 10','i + 1 < TOP'))); open(d+'/e/h.c','w').write(S.HARNESS); open(d+'/e/v.sh','w').write(S.SCRIPT.replace('goto-cc',cc))
    R=json.loads(json.dumps(L.collect(d+'/e','v.sh',s))); w(11); D=L.ask(R,{**S.MEANS,'files':R['files']},s); r=subprocess.run(['bash','v.sh'],cwd=d+'/e',capture_output=True,text=True).stdout
    print('嘘' if 'holds' in [D[p][0] for p in D] else '  ','ヘッダーが後で変わった。呼び方',cc,{p:D[p][0] for p in D},'今流すと赤',r.count('VERIFICATION FAILED'))
if __name__=='__main__':
    only=sys.argv[2:]
    if not only: import shutil; header('goto-cc'); header(shutil.which('goto-cc'))
    with concurrent.futures.ThreadPoolExecutor(4) as E:
        for n,ctl,g,w,ok,bad in E.map(Z.one,[x for x in X if not only or any(o in x[0] for o in only)]): print('対照',('赤' if ctl else '緑'),('嘘 ' if 'holds' in g.values() else '   ')+n,g,'緑',ok,'赤',bad,[x[:150] for x in w][:2])
