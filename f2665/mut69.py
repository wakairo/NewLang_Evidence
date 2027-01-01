"""PR 2669 に欠陥を1つずつ入れる。python3 mut69.py worktree 作業場所 [番号…]  出す物：Fの集合での誤受理の数と、リポジトリの試験が落ちるか"""
import sys,subprocess,shutil,os
from concurrent.futures import ThreadPoolExecutor
S,W=sys.argv[1:3]; H=os.path.dirname(os.path.abspath(__file__)); C='src/semantic_check.c'; G='src/c17_copy_call_internal.h'
M=[('kept_owner が中身を見ない',C,'        if (!same_current_place(old, c->places[i]))\n            return false;\n    }\n    return true;','        (void)old;\n    }\n    return true;'),
('違う人を同じ人とみなす',C,'            one &= first->owner.allocation == edge->owner.allocation;','            one |= first->owner.allocation == edge->owner.allocation;'),
('残りの世界でDomainを終えない',C,'            edge->rest->domains[edge->owner.domain - 1].live = false;\n',''),
('残りの世界で根を忘れない',C,'            nl_raw_forget_root(edge->rest, edge->owner.root);\n',''),
('中身は最初の腕だけ',C,'        const NLValueId referent =\n            join_selected_member(check, edges, count, 0, span);','        const NLValueId referent =\n            join_selected_member(check, edges, 1, 0, span);'),
('中身は最後の腕だけ',C,'        const NLValueId referent =\n            join_selected_member(check, edges, count, 0, span);','        const NLValueId referent =\n            join_selected_member(check, edges + count - 1, 1, 0, span);'),
('余分な欄は最初の腕だけ',C,'                : join_selected_member(check, edges, count, i + 1, span);','                : join_selected_member(check, edges, 1, i + 1, span);'),
('直和の中身は最初の腕だけ',C,'            if (proof)\n                known[used++]','            if (proof && !used)\n                known[used++]'),
('直和の札は最初の腕だけ',C,'        tags |= edges[i].tags;\n    for (size_t v','        tags |= i ? 0 : edges[i].tags;\n    for (size_t v'),
('組の対応を見ない',C,'    check->status = nl_owner_package_relations(c, members, target, payload,\n                                               span, &check->diagnostic);\n','    (void)target;\n'),
('Deferredを断らない',C,'            edges->deferred = true;\n            goto none;\n','            edges->deferred = false;\n'),
('元のDomainを忘れる',C,'            supplied == 1 && changed ? 0 : origin;','            (0 * origin) * (size_t)(supplied + changed);'),
('match の残りを比べない',C,'                                       0, &same),\n              span) ||\n        !same)\n        goto done;\n    same = false;','                                       0, &same),\n              span))\n        goto done;\n    same = false;'),
('match で二人を許す',C,'        (edges[0].payload && edges[1].payload && !edges->given))\n','        false)\n'),
('置いた場所の世代',C,'    link.incarnation = c->places[link.place - 1].incarnation;\n',''),
('Cの側が選ばれた物を見ない',G,'        !copy_call_selected_custody(f, parts.choice, parts.arms))','        !copy_call_selected_custody(f, parts.choice, parts.arms) && false)'),
('Cの側が終わりを見ない',G,'            !copy_call_closed_owner(post, payload, other->fragment->context,\n                                    prefix))','            false)'),
('終わりの確かめで根の生死を見ない',C,'    return !root.live && root.incarnation >= exit.incarnation &&','    return root.incarnation >= exit.incarnation &&'),
('渡された確保の相手を取り違える',C,'        c->values[allocation - 1].allocation_region || !region ||','        !region ||'),
('同じ値で札を見ない',C,'(!old.variant || old.variant != value.variant || old.sum_payload ||','(!old.variant || old.sum_payload ||'),
('同じ値で中身を見ない',C,'old.variant != value.variant || old.sum_payload ||\n             value.sum_payload))','old.variant != value.variant))'),
('同じ値を1つの腕だけで決める',C,'        if (results[i].value != given &&\n','        if (false && results[i].value != given &&\n'),
('変えた中身を合流しない',C,'        if (edges->changed &&\n            !join_owner_contents','        if (false && edges->changed &&\n            !join_owner_contents'),
('戻した直和の中身を場所に残す',C,'        c->values[payload - 1].owner_place = 0;\n    }\n}\n\n/* Bring','    }\n}\n\n/* Bring'),
('持ち主の無い札の中身を比べない',C,'        for (size_t i = 0; same && i < 2; ++i)\n            same = nl_custody_same_copy_payload(','        for (size_t i = 0; false && i < 2; ++i)\n            same = nl_custody_same_copy_payload('),
('持ち主の無い札の違いを見ない',C,'    if (!same && empty->variant) {','    if (!same) {'),
('Cの側が変わらない match を無条件で通す',G,'           (owned || !match->normal_frame_unchanged)) ||','           false) ||'),
('作り直した根を同じとみなす',C,'    if (first ? one && rooted : edges->given != 0) {','    if (first ? one : edges->given != 0) {')]
only=[int(x) for x in sys.argv[3:]] or range(len(M))
def go(i):
    n,f,a,b=M[i]; s=open(f'{S}/{f}').read()
    if s.count(a)!=1: return i,n,f'置き場所が {s.count(a)}'
    d=f'{W}/m{i}'; shutil.rmtree(d,True); shutil.copytree(S,d,ignore=shutil.ignore_patterns('.git')); open(f'{d}/{f}','w').write(s.replace(a,b))
    q=subprocess.run(['cmake','-S',d,'-B',d+'/b','-G','Ninja','-DCMAKE_C_COMPILER=gcc-14','-DNEWLANG_FRONTEND_ONLY=ON','-DBUILD_TESTING=OFF','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_C_FLAGS=-Wno-error'],capture_output=True,text=True); q=subprocess.run(['ninja','-j2','-C',d+'/b','newlangc'],capture_output=True,text=True)
    if q.returncode: return i,n,'組めない '+q.stdout[-300:]
    k=d+'/b/newlangc'; o=[]
    for t in ('run','told33','lift33','sel69','inplace69','emptysum69','givenknown69','giveback69','parts69','wide'):
        z=subprocess.run(['python3',f'{H}/wide69.py','777','250',S+'-b/newlangc',k] if t=='wide' else ['python3',f'{H}/{t}.py',k],capture_output=True,text=True).stdout; bad=[l for l in z.split('\n') if '誤受理' in l]; br=[l for l in z.split('\n') if '壊れた' in l]; o.append(f'{t} 誤受理{len(bad)} 壊れた{len(br)} 食い違い{z.count("食い違い")} 異常{z.count("異常")} 赤{z.count("!!!")} {" ".join(l.strip()[:60] for l in z.split(chr(10)) if "!!!" in l)[:140]}')
    t=subprocess.run(['python3','-B',d+'/tests/p2657/selected.py',k,'gcc-14','none'],capture_output=True,text=True); h=subprocess.run(['python3','-B',d+'/tests/p2557/holding.py',k,'gcc-14','none'],capture_output=True,text=True)
    shutil.rmtree(d,True); return i,n,' ／ '.join(o)+f' ／ 試験 selected {t.returncode} holding {h.returncode}'
with ThreadPoolExecutor(2) as p:
    for r in p.map(go,only): print(*r,flush=True)
