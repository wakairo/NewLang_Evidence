"""result.json から本数を出す。--detail で1本ごと（最後の版の後まで公開しない）。
--without S19,S20 で、その正しい例と、それを元にした悪い例を除く（#2597 の裁定。候補の結果の前に追加）。"""
import json,sys,re,pathlib,statistics as st
R=pathlib.Path(__file__).resolve().parent.parent
r=json.load(open(sys.argv[1])); det='--detail' in sys.argv
REC={'L2','L3','L5','S12','S13','S15','S16','S25','S26'}
EX=set(sys.argv[sys.argv.index('--without')+1].split(',')) if '--without' in sys.argv else set()
FAM={'範囲の外':r'BOUNDS|SHIFT','桁あふれ':r'PRECISION','0割り':r'INTEGER-ARITHMETIC|DIVI|REMAIN','漏れ':r'OBLIGATION|AVAILABILITY','二重の解放':r'CONSUME','終わった後の使用':r'CONSUME|STALE','入替えた後の古い範囲':r'IN-USE|STALE'}
r=[x for x in r if x['id'] not in EX and not (x['id'][0]=='B' and x['want']['src'] in EX)]
G=[x for x in r if x['id'][0]!='B']; B=[x for x in r if x['id'][0]=='B']
def reached(x):
    e=x['check']['err'] or x.get('emit',{}).get('err',''); w=x['want']
    m=re.search(r'\[([A-Z0-9-]+)\]',e)
    if not m or not re.search(FAM[w['kind']],m.group(1)): return False
    # 最初の診断と、それに付いた「この呼出し」の注記の行だけを見る。漏れは、出口（ブロックの終わり）で出るので2行後まで認める
    sp=[(int(a),int(b)) for a,b in re.findall(r'\.nl:(\d+):\d+-(\d+):\d+',e)]
    ext=2 if w['kind']=='漏れ' else 0
    return any(a-ext<=w['line']<=b for a,b in sp)
ps=lambda xs:f"{sum(bool(x.get('pass')) for x in xs)}/{len(xs)}"
L=[x for x in G if x['id'][0]=='L'];S=[x for x in G if x['id'][0]=='S']
print('正しい例',ps(G),'大',ps(L),'小中',ps(S),'再帰',ps([x for x in G if x['id'] in REC]),'再帰を除く',ps([x for x in G if x['id'] not in REC]))
ref=[x for x in B if x['check']['rc']==3 or x.get('emit',{}).get('rc') not in(0,None)]
acc=[x for x in B if x.get('emit',{}).get('rc')==0]
print('悪い例 断った',len(ref),'誤受理',len(acc),[x['id'] for x in acc] if det else '','診断に届いた',sum(reached(x) for x in ref),'ほか',len(B)-len(ref)-len(acc))
for k,t in(('L','大きい'),('r','再帰'),('m','何度も呼ぶ')):
    q=[x for x in B if x['want'][k]=='○']; print('  ',t,len(q),'断った',sum(x in ref for x in q),'届いた',sum(reached(x) for x in q))
def t(xs,k):
    v=[x[k]['s'] for x in xs if k in x]; m=[x[k]['mb'] for x in xs if k in x]
    return f"n={len(v)} 中央{st.median(v):.3f}s 最大{max(v):.2f}s 最大{max(m):.0f}MB" if v else '-'
acc_g=[x for x in G if x['check']['rc']==0]; rej_g=[x for x in G if x['check']['rc']!=0]
print('受理 検査',t(acc_g,'check'),'| Cまで',t(acc_g,'emit')); print('拒否 検査（正しい例）',t(rej_g,'check'),'| 悪い例',t(ref,'check'))
val=asm=un=0
for p in sorted(f for f in (R/'good').glob('*.nl') if f.name[:3].rstrip('_') not in EX):
    fn=''
    for l in p.read_text().split('\n'):
        m=re.match(r'(?:export\(c\) )?fn (\w+)',l); fn=m.group(1) if m else fn
        c=len(re.findall(r'\bassert\(',l))
        if fn in('main','play','damage','fill_archive','run_checks') or fn.startswith('check_'): val+=c
        else: asm+=c
        un+=len(re.findall(r'\bunchecked\b(?! extern)',l))
print('assert 値の照合',val,'作者の前提',asm,'unchecked',un,'unchecked extern',sum(p.read_text().count('unchecked extern') for p in (R/'good').glob('*.nl') if p.name[:3].rstrip('_') not in EX))
if det:
    for x in G:
        if not x.get('pass'): print(x['id'],(x.get('emit',{}).get('err') or x['check']['err'])[:300],{k:v['rc'] for k,v in x.items() if k[:2] in('b_','r_')},x.get('count'),x.get('want'))
    for x in ref:
        if not reached(x): print('届かず',x['id'],x['want']['line'],x['check']['err'][:200])
