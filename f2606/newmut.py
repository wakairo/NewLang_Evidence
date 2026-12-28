# 段Cの新しい所の欠陥。上限を6万に下げた版で main（同じ上限）と比べる
import subprocess,shutil,os,re,sys
S='/tmp/c/p1-s60000'; D='/tmp/mu9'; F='src/function_summary_internal.h'; C='src/semantic_check.c'; I='src/integer_guard.c'
if not os.path.isdir(D): subprocess.run(f'cp -r {S} {D}; cmake -S {D} -B {D}/b -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14 -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF >/dev/null',shell=True)
SP='        if (all->specialized ||\n            (wide'
M=[('何もしない',[]),
('見分けをしない',[(C,'    if (may_specialize(check->context))\n        return true;\n','    if (may_specialize(check->context) && !check)\n        return true;\n')]),
('見分けも守りも無い',[(C,'    if (may_specialize(check->context))\n        return true;\n','    if (may_specialize(check->context) && !check)\n        return true;\n'),(C,SP,'        if ((wide')]),
('特別な時の断りも使い回す（見分け無し）',[(C,'    if (may_specialize(check->context))\n        return true;\n','    if (may_specialize(check->context) && !check)\n        return true;\n'),(C,'!wide && !all->specialized)','!wide)')]),
('枝の数を退避する（直す前）',[(F,'nl_checked_first_fragment(check->artifact)','check->artifact')]),
('仕事の量を戻さない',[(F,'    first->proof_work = work;\n','    (void)work;\n')]),
('要約の問いの上限を外さない',[(F,'    first->proof_limit = limit;\n','    (void)limit;\n')]),
('room を外さない',[(F,'    first->proof_room = NULL;\n','')]),
('呼び先があっても断りを使い回す',[(C,'unit->early_alone = calls == CALLS_NONE;','unit->early_alone = true;')]),
('前の版の無条件(量を上書き)',[(C,'if (early && !callees_known(registration, function_id))','if (early && (!callees_known(registration, function_id) || early))'),(C,'proofs.used += unit->early_failure.proofs.used','proofs = unit->early_failure.proofs')]),
('呼び先を見ずに使い回す',[(C,'if (early && !callees_known(registration, function_id))','if (early && (!callees_known(registration, function_id) || early))')]),
('広い印を見ない',[(C,'check->answers->of[i + 1] || c->functions[i].wide','check->answers->of[i + 1] != NULL')]),
('答えを見ない',[(C,'found |= check->answers->of[i + 1] || c->functions[i].wide','found |= c->functions[i].wide')]),
('直に呼ぶ物だけ見る',[(C,'                stack[depth++] = i;\n                found |=','                found |=')]),
('仕事の量を足さない',[(C,'        registration->proofs.used += unit->early_failure.proofs.used;\n','')]),
('試しの後の検査も1通りだけ',[(C,'c->summaries->telling;','(c->summaries->telling || !c->summaries->telling);')]),
('使い切っても事実を無いと言い切る',[(I,'            l->incomplete = true;\n            break;\n','            break;\n')]),
]
for n,E in [M[int(i)] for i in sys.argv[1:]] or M:
    for g in(F,C,I): shutil.copyfile(S+'/'+g,D+'/'+g)
    ok=True
    for f,a,b in E:
        s=open(D+'/'+f).read(); ok&=s.count(a)==1; open(D+'/'+f,'w').write(s.replace(a,b))
    if not ok: print(n,'当てはまらない'); continue
    q=subprocess.run(['ninja','-C',D+'/b','newlangc'],capture_output=True,text=True)
    if q.returncode: print(n,'組めない',re.findall('error:.*',q.stdout)[:2]); continue
    k=D+'/b/newlangc'; b='/tmp/c/main-l60000/newlangc'
    h=subprocess.run(['python3','/home/user/NewLang_Evidence/f2606/heavy.py','5000','1200',b,k],capture_output=True,text=True,env=dict(os.environ,NLMIX='/tmp/w/tmix')).stdout.split('\n')[-2]
    a=subprocess.run(['python3','/tmp/w/all4.py','/tmp/mu9x','b','0','2'],capture_output=True,text=True,env=dict(os.environ,M=b)).stdout.split('\n')
    open('/tmp/w/nm-last.txt','a').write(n+'\n'+'\n'.join(a)+'\n'); print(n,'| 乱数',h,'| 公開の半分',a[-2],a[:2],flush=True)
