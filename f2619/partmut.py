"""parted の印を付ける所を1つずつ外し、partfuzz.py が気付くかを見る。python3 partmut.py 組んだ版 worktree 作業用の写し"""
import sys,subprocess,re,os
K,S,D=sys.argv[1:4]; F='src/semantic_check.c'; H=os.path.dirname(os.path.abspath(__file__))
M=[('どこでも付けない','        *check->parted = true;\n    return differs;','        *check->parted = false;\n    return differs;'),
('使い回した答えの印を足さない','        if (caller->parted)\n            *caller->parted |= found->parted;\n',''),
('答えに印を書かない','        key->parted = *caller->parted;\n',''),
('持ち主を返す所','           part(check,\n                owner_package(check->context, check->function_result)','           (check,\n                owner_package(check->context, check->function_result)'),
('ifで両方がreturnする所','         part(\n             check,\n             different_objects(c, post[0], post[1],\n                               check->function_place_floor)','         (\n             check,\n             different_objects(c, post[0], post[1],\n                               check->function_place_floor)'),
('ifの合流','        part(check,\n             owner || different_objects(','        (check,\n             owner || different_objects('),
('関数の出口','    if (!part(check, differ) || !paths)','    if (!differ || !paths)'),
('matchの合流','    if (part(check, differ) && open_paths(check)) {','    if (differ && open_paths(check)) {'),
('matchの種類','        if (part(check, value.variant && variants[i] != value.variant) && paths)','        if (value.variant && variants[i] != value.variant && paths)')]
src=open(S+'/'+F).read()
for n,a,b in M:
    if src.count(a)!=1: print(n,'当てはまらない',src.count(a)); continue
    open(D+'/'+F,'w').write(src.replace(a,b)); q=subprocess.run(['ninja','-C',D+'/b','newlangc'],capture_output=True,text=True)
    if q.returncode: print(n,'組めない',re.findall('error:.*',q.stdout)[:2]); continue
    print(n,subprocess.run(['python3',H+'/partfuzz.py',K,D+'/b/newlangc','1','2500'],capture_output=True,text=True).stdout.split('\n')[-3],flush=True)
