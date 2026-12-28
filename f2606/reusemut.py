# 0cfbafd1 の「使い回さない場合」を1つずつ外す
exec(open('/tmp/w/newmut.py').read().split("M=[('何もしない'")[0])
M=[('何もしない',[]),
('広い印でも使い回す',[(C,'    if (!known.wide && !known.answers)\n','    if (!known.answers)\n'),(C,'    if (!known.wide && !early->fewer','    if (!early->fewer')]),
('答えがあってもそのまま使い回す',[(C,'    if (!known.wide && !known.answers)\n','    if (!known.wide)\n')]),
('数を渡さない検査の断りも使い回す',[(C,'!early->fewer && !f->summary','!f->summary')]),
('再帰の輪でも',[(C,' && !f->summary &&\n',' &&\n')]),
('持ち主を2通りでも',[(C,'        !nl_owner_choice_signature(c, f->parameters, f->count, f->result))\n        registration->refused','        true)\n        registration->refused')]),
('上限で止まった断りも',[(C,'        early->status != NL_CHECK_RESOURCE_LIMIT &&\n','')]),
('仕事の量を足さない',[(C,'    registration->proofs.used += before->proofs.used;\n','')])]
import sys
for n,E in [M[int(i)] for i in sys.argv[1:]] or M:
    for g in(F,C,I): shutil.copyfile(S+'/'+g,D+'/'+g)
    ok=True
    for f,a,b in E:
        s=open(D+'/'+f).read(); ok&=s.count(a)==1; open(D+'/'+f,'w').write(s.replace(a,b))
    if not ok: print(n,'当てはまらない'); continue
    q=subprocess.run(['ninja','-C',D+'/b','newlangc'],capture_output=True,text=True)
    if q.returncode: print(n,'組めない',re.findall('error:.*',q.stdout)[:2]); continue
    k=D+'/b/newlangc'; b='/tmp/c/main-l60000/newlangc'; R=[]
    en=dict(os.environ,NLMIX='/tmp/w/tmix')
    R.append(subprocess.run(['python3','/home/user/NewLang_Evidence/f2606/heavy.py','5000','600',b,k],capture_output=True,text=True,env=en).stdout.split('\n')[-2])
    R.append(subprocess.run(['python3','/home/user/NewLang_Evidence/f2596/samewords.py','7700001','600',b,k],capture_output=True,text=True).stdout.split('\n')[-2])
    a=subprocess.run(['python3','/tmp/w/all4.py','/tmp/mu9x','b','0','2'],capture_output=True,text=True,env=dict(os.environ,M=b)).stdout.split('\n')
    print(n,'|',*R,'| 公開の半分',a[-2],a[:2],flush=True)
