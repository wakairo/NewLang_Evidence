"""results/ の2つの記録から、1本ごとの表 results/verdicts.tsv を作る。judge.py と同じ「届いた」の判定を使う。"""
import json,re,sys,io,contextlib,pathlib
R=pathlib.Path(__file__).resolve().parent.parent
sys.argv=['judge.py',str(R/'results/final-8df83439.json')]
ns={'__file__':str(R/'tools/judge.py')}
with contextlib.redirect_stdout(io.StringIO()): exec(compile((R/'tools/judge.py').read_text(),'judge.py','exec'),ns)
reached=ns['reached']
load=lambda n:{x['id']:x for x in json.load(open(R/'results'/n))}
b=load('start-64ecc574.json'); f=load('final-8df83439.json')
def diag(x):
    m=re.search(r'\.nl:(\d+):.*?\[([A-Z0-9-]+)\]',x['check']['err'] or x.get('emit',{}).get('err',''))
    return f"{m[1]} {m[2]}" if m else '-'
def verdict(x):
    if x['id'][0]!='B': return '通った' if x.get('pass') else '断られた'
    return '届いた' if reached(x) else '断ったが別の診断'
with open(R/'results/verdicts.tsv','w') as o:
    print('番号','file','期待の行','開始時','開始時の最初の診断','開始時 検査 秒','開始時 検査 MB','最後の版','最後の版の最初の診断','最後 検査 秒','最後 検査 MB','最後 Cまで 秒','最後 Cまで MB',sep='\t',file=o)
    for k in sorted(f,key=lambda k:('LSB'.index(k[0]),int(k[1:]))):
        B,F=b[k],f[k]; e=F.get('emit',{})
        print(k,F['file'],F['want']['line'] if k[0]=='B' else '-',verdict(B),diag(B),B['check']['s'],B['check']['mb'],verdict(F),diag(F),F['check']['s'],F['check']['mb'],e.get('s','-'),e.get('mb','-'),sep='\t',file=o)
