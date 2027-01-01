"""choose の要約に欠陥を1つずつ入れる。python3 mutch.py src を持つフォルダ 作業場所"""
import sys,os,shutil,subprocess,re
from concurrent.futures import ThreadPoolExecutor
S,W=sys.argv[1:3]; H=os.path.dirname(os.path.abspath(__file__)); F='function_summary_internal.h'
M=[('要約の合流で片方だけの印を残す',F,'r.from = r.from && o->from ? r.from | o->from : 0;','r.from = r.from | o->from;'),
('要約の合流で長さの印を残す',F,'r.length_from && o->length_from ? r.length_from | o->length_from : 0;','r.length_from | o->length_from;'),
('腕の合流で片方だけの印を残す','integer_guard.c','const uint32_t from = a.scalar_bounds.from && b.scalar_bounds.from\n','const uint32_t from = a.scalar_bounds.from || b.scalar_bounds.from\n'),
('くり返しで印を確かめず、消さない','control.c','if (a->scalar_bounds.from &&\n','if (false && a->scalar_bounds.from &&\n'),
('使い回しで印を消さない','semantic_check.c','    a->parts[part - 1].view.scalar_bounds.from = 0;\n',''),
('渡す物が分からない時も使う','told_call_internal.h','if (i >= count || !origins[i].value)\n            return;','if (i >= count || !origins[i].value)\n            continue;'),
('別の変種の中身を使う',F,': sum->variant == variant ? sum->sum_payload\n                                     : 0;',': sum->sum_payload;'),
('最初の引数だけ見る','told_call_internal.h','        if (!joined.type)\n            joined = *o;\n        else\n','        if (!joined.type)\n            joined = *o;\n        else if (false)\n')]
def go(i):
    n,f,a,b=M[i]; d=f'{W}/c{i}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(S,d,ignore=shutil.ignore_patterns('.git')); p=f'{d}/src/{f}'; s=open(p).read()
    if s.count(a)!=1: return n,'置換元',s.count(a)
    s=s.replace(a,b); open(p,'w').write(s)
    if f=='control.c': q=f'{d}/src/semantic_check.c'; t=open(q).read(); z='    value->scalar_bounds.from = 0; /* an iteration can have another one */\n'; assert z in t; open(q,'w').write(t.replace(z,''))
    subprocess.run(['cmake','-S',d,'-B',d+'/b','-G','Ninja','-DCMAKE_C_COMPILER=gcc-14','-DNEWLANG_FRONTEND_ONLY=ON','-DBUILD_TESTING=OFF','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_C_FLAGS=-Wno-error'],capture_output=True)
    q=subprocess.run(['ninja','-j2','-C',d+'/b','newlangc'],capture_output=True,text=True); k=d+'/b/newlangc'
    if q.returncode: return n,'組めない',q.stdout[-200:]
    t=subprocess.run(['python3','-B',d+'/tests/p2596/origins.py',k,'gcc-14','none'],capture_output=True,text=True)
    g=subprocess.run(['python3',H+'/origin.py',k],capture_output=True,text=True).stdout
    o=subprocess.run(['python3',H+'/origsum.py',k,'4'],capture_output=True,text=True).stdout; m=re.search(r'0 誤受理 (\d+)',o); l=subprocess.run(['python3',H+'/told33.py',k],capture_output=True,text=True).stdout
    shutil.rmtree(d,True); return n,'試験','落ちる' if t.returncode else '気付かない','origsum 誤受理',m[1] if m else 0,'told33 悪受理',re.findall(r"'悪受理': (\d+)",l) or 0,'嘘の印',g.count('嘘')
with ThreadPoolExecutor(2) as p:
    for r in p.map(go,range(len(M))): print(*r,flush=True)
