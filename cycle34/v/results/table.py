import csv,re,collections
D='/mnt/project-files/track-v-cycle34-do-not-publish/'
K={'全入力と全確保結果（契約付き）':'全','全入力と全確保結果（受理条件付き）':'全','全入力と全確保結果（記載した移送条件付き）':'全','一部（不足範囲は本文）':'一部','提示証拠では未立証':'無','到達可能な反例':'反'}
V={'再確立の構成あり':'再','失効':'失','継続':'続'}
A={(r['回'],r['組'],r['言語'],r['性質']):(K[r['提示証拠の範囲']],V[r['変更後']]) for r in csv.DictReader(open(D+'grader-other-verdicts.tsv',encoding='utf-8-sig'),delimiter='\t')}
B={};n=None
for l in open(D+'grader-same-report.md'):
    x=re.match(r'## 回(\d)',l); n=x[1] if x else (None if l.startswith('## ') else n)
    c=[y.strip().replace('*','') if i else y.strip() for i,y in enumerate(l.strip().strip('|').split('|'))]
    if n and len(c)==8 and re.match(r'(C|Pank) (組\d|予備)$',c[0]):
        la,k=c[0].split(); k=k.replace('組','')
        for i in range(7):
            p=c[i+1].split('・'); B[n,k,la,f'P{i+1}']=(p[0],p[-1])
print(len(A),len(B),collections.Counter((A[k][0],B[k][0]) for k in A))
d=collections.defaultdict(list)
for k in sorted(A):
    if A[k][0]!=B[k][0]: d[k[0],k[1],k[2]].append(k[3])
for k,v in d.items(): print(k,v)
for la in('C','Pank'):
    print(la,'本番105項目 2名とも一部',sum(A[k][0]==B[k][0]=='一部' for k in A if k[2]==la and k[1]!='予備'),'別系統の一部',sum(A[k][0]=='一部' for k in A if k[2]==la and k[1]!='予備'),'2名とも全',sum(A[k][0]==B[k][0]=='全' for k in A if k[2]==la and k[1]!='予備'),'無',sum(A[k][0]=='無' for k in A if k[2]==la and k[1]!='予備'))
print('失効の判定',collections.Counter((A[k][1],B[k][1]) for k in A))
import json
X=json.load(open('/home/user/honban/honban/score.json')); T={2:{'P3'},4:{'P5','P6'},5:{'P5','P6','P7'}}
for la in('c','pank'):
    k=v=0; lost=[]
    for x in X:
        if x['lang']!=la: continue
        for p in [f'P{i}' for i in range(1,8)]:
            if x['carried'][p]=='green' and p not in T.get(x['round'],()):
                k+=1; r,s=B[str(x['round']),x['job'][0],'C' if la=='c' else 'Pank',p]
                if s=='同': v+=1
                else: lost.append((x['job'],x['round'],p,s))
    print(la,'緑のまま',k,'そのまま有効',v,lost)
