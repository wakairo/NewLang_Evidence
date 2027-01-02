#!/usr/bin/env python3
"""効果の記録を1か所ずつ消した版を作る（#2703の突き合わせが、消した所に気付くかを見る）。表はこのフォルダの afterlink36・exitown36・stale36 などを使う。
usage: forget36.py コンパイラの木 出力先 [log]　→ 出力先/x0（元のまま）, x1…　log を付けると、note_stored の中の記録だけを消した版 log も作る
消す呼出し：note_effect、effect_note_path、note_stored。gcc-14 が要る"""
import re,subprocess,os,shutil,sys
from concurrent.futures import ThreadPoolExecutor
D='-DNL_REUSE_ANSWERS=1 -DNL_SUMMARY_ENTRIES=ENTRIES_NEEDED -DNL_SUMMARY_RETURN=RETURN_NEEDED'.split()
R,W=map(os.path.abspath,sys.argv[1:3]); s=R+'/src'; od=W+'/o'; os.makedirs(od,exist_ok=True)
S=[('x0',None)]
for f in('semantic_check.c','told_call_internal.h','function_summary_internal.h'):
    t=open(f'{s}/{f}').read()
    for m in re.finditer(r'\b(note_effect|effect_note_path|note_stored)\(',t):
        if 'static' in t[t.rfind('\n',0,m.start())+1:m.start()]: continue
        S.append((f'x{len(S)}',(f,m.start(),m[1]))); print(S[-1][0],f'{f}:{t[:m.start()].count(chr(10))+1}',m[1])
if 'log' in sys.argv[3:]: S.append(('log','log'))
def cc(d,i,o): subprocess.run(['gcc-14','-O1','-w','-std=c17','-D_GNU_SOURCE',*D,'-I'+d,f'-I{R}/include','-c',i,'-o',o],check=True)
def build(a):
    n,x=a; d=f'{W}/s{n}'; shutil.copytree(s,d,dirs_exist_ok=True)
    if x=='log':
        p=d+'/function_summary_internal.h'; t=open(p).read(); k='effect_note(&c->summaries->log, c, place, EFFECT_CHANGE, &stored);'; assert k in t; open(p,'w').write(t.replace(k,'(void)stored;',1))
    elif x:
        t=open(f'{d}/{x[0]}').read(); open(f'{d}/{x[0]}','w').write(t[:x[1]]+'X'+t[x[1]:]); h=open(d+'/semantic_check.c').read()
        open(d+'/semantic_check.c','w').write(''.join(f'#define X{k}(...) ((void)0)\n' for k in('note_effect','effect_note_path','note_stored'))+h)
    cc(d,d+'/semantic_check.c',d+'/sc.o'); subprocess.run(['gcc-14','-o',f'{W}/{n}',d+'/sc.o',*[f'{od}/{o}' for o in os.listdir(od)],'-lm'],check=True); shutil.rmtree(d)
with ThreadPoolExecutor(4) as e:
    list(e.map(lambda c:cc(s,f'{s}/{c}',f'{od}/{c}.o'),[c for c in os.listdir(s) if c.endswith('.c') and c!='semantic_check.c'])); list(e.map(build,S))
