"""段1と段2の監査（#2596）の見逃しを探す。本体の検査が断った呼出しで、前提が全部成り立つと言った物を出す。
要約をもう使っている関数（unused が null）は、前からの呼ぶ側の確かめ（not_compared）も見る。
usage: [EVERY=n] [NEWLANG_PREMISE_WITHOUT=n] stage35.py newlangc 集合…   集合：premise rights loose neg lift return loop:種:本数 shared:種:本数 dir:フォルダ py:モジュール"""
import sys,json,subprocess,collections,os,tempfile,glob
from concurrent.futures import ThreadPoolExecutor
K=sys.argv[1]; WHICH=sys.argv[2:]; sys.argv=['x']; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def load(w):
    import importlib
    if w=='premise': m=importlib.import_module('premise35'); return [(f'{r[0]}/{r[1]}/{r[2]}',r[3]+r[4]) for r in m.L]
    if w=='rights': m=importlib.import_module('rights35'); return [(f'{r[0]}/{r[1]}/{r[2]}',r[3]) for r in m.L]
    if w=='neg': m=importlib.import_module('neg34'); return [(f'{r[0]}/{r[1]}',r[2]) for r in m.L]
    k,*a=w.split(':')
    if k in('loop','shared'): m=importlib.import_module(k+'34'); return [(f'{k}{a[0]}+{i}',m.prog(int(a[0])+i)) for i in range(int(a[1]))]
    if k=='rand': m=importlib.import_module('premrand35'); return [(f'rand{a[0]}+{i}',m.prog(int(a[0])+i)) for i in range(int(a[1]))]
    if k=='nest': m=importlib.import_module('premnest35'); return [(f'nest{a[0]}+{i}',m.prog(int(a[0])+i)) for i in range(int(a[1]))]
    if k=='fin': m=importlib.import_module('premfin35'); return [(f'fin{a[0]}+{i}',m.prog(int(a[0])+i)) for i in range(int(a[1]))]
    if k=='rec': m=importlib.import_module('premrec35'); return [(f'rec{a[0]}+{i}',m.prog(int(a[0])+i)) for i in range(int(a[1]))]
    if k=='end': m=importlib.import_module('ending35'); return [(f'end{a[0]}+{i}',m.prog(int(a[0])+i)[0]) for i in range(int(a[1]))]
    if k=='own': m=importlib.import_module('premown35'); return [(f'own{a[0]}+{i}',m.prog(int(a[0])+i)) for i in range(int(a[1]))]
    if k=='heap': m=importlib.import_module('premheap35'); return [(f'heap{a[0]}+{i}',m.prog(int(a[0])+i)) for i in range(int(a[1]))]
    if k=='dir': return [(f,open(f).read()) for f in sorted(glob.glob(a[0]+'/**/*.nl',recursive=True))]
    if k=='py': return [(f'{r[0]}/{r[1]}/{r[2]}',r[3]+r[4]) for r in importlib.import_module(a[0]).L]
def one(t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(t[1]); f.flush()
        try: q=subprocess.run([K,'--audit-summaries',f.name],capture_output=True,text=True,timeout=60)
        except subprocess.TimeoutExpired: return t,-9,[],''
    L=[]
    for l in q.stdout.split('\n'):
        try: L.append(json.loads(l)) if l else 0
        except ValueError: L.append({'bad':l})
    return t,q.returncode,L,q.stderr.split('\n')[0]
if __name__=='__main__':
    dead_mark=[]; miss=collections.Counter(); ex={}; rc=collections.Counter(); top=collections.Counter(); why=collections.Counter(); weak=[]; cnt=collections.Counter(); leak=[]; cwhy=collections.Counter(); cmiss=collections.Counter(); cex={}; lie=[]; lied=collections.Counter(); outside=[]; soft=collections.Counter()
    for w in WHICH:
        P=load(w)[::int(os.environ.get('EVERY',1))]
        with ThreadPoolExecutor(4) as E:
            for t,r,L,e in E.map(one,P):
                rc[r]+=1; top[e.split('[')[1].split(']')[0] if '[' in e else e[:40]]+=1; opened=False; U={x['function']:x.get('unused') for x in L if 'assumed' in x}
                low=[]; IN=[x for x in L if 'inside' in x]; cnt['inside']+=len(IN); cnt['運べた']+=sum(x['not_carried'] is None for x in IN); cnt['運んだ前提あり']+=sum(x['not_carried'] is None and x['carried']>0 for x in IN)
                for x in IN:
                    if x.get('carried_unreached'): cnt['動かない腕だけの前提']+=1; dead_mark.append((t[0],x['inside'],x['callee'],x['carried_unreached']))
                    if x.get('carried_lacks') or x.get('carried_changed'): leak.append((t[0],x['inside'],x['callee'],x.get('carried_lacks'),x.get('carried_changed')))
                    if x['not_carried']: cwhy[x['not_carried']]+=1
                    elif not x['passed']: cmiss[(x.get('category'),x.get('refused'))]+=1; cex.setdefault(x.get('refused'),(t[0],x['inside'],x['callee']))
                for x in L:
                    if 'bad' in x: weak.append((t[0],'JSONでない',x['bad'][:80]))
                    if x.get('asks_more'): weak.append((t[0],x['weakened'],x['asks_more'],x.get('refused')))
                    if 'call' in x and 'passed' in x:
                        y=x.get('by_premises','前提の行が無い') or (None if U.get(x['call']) else x.get('not_compared'))
                        if y: why[y]+=1; opened=True
                        if x.get('SUMMARY-WRONG') and not y: lie.append((t[0],x['call'],x['SUMMARY-WRONG']))
                        if x.get('SUMMARY-WRONG') and y: lied[y]+=1
                        if not x['passed']: low.append((x['from'],x['call'],y,x.get('refused')))
                # 入口は、中で断られた呼出しが開いていれば、見逃しではない
                for a,b,y,code in low:
                    if not y and not (a=='' and any(m[2] for m in low)): miss[code]+=1; ex.setdefault(code,[]).append((t[0],b))
                if r and '悪' in t[0].split('/') and not opened: outside.append((t[0],e.split('error')[-1][:110]))
    print('終了',dict(rc),top.most_common(14)); print('前提が全部成り立つのに本体が断った呼出し',dict(miss)); [print('  ',k,v[:4]) for k,v in ex.items()]
    print('前提が全部成り立つのに、要約が本体と食い違った呼出し',len(lie),lie[:5],'開いた中での食い違い',dict(lied))
    print('書き漏れ',len(weak),weak[:6]); print('悪で、どの呼出しも開かなかった物',len(outside)); [print('  ',*o) for o in outside[:60]]
    print('開いた理由',why.most_common(40))
    if cnt['inside']:
        print('段2',dict(cnt)); print('  漏れ（carried_lacks、carried_changed）',len(leak),leak[:5]); print('  動かない腕の印',len(dead_mark),dead_mark[:3]); print('  運べたのに本体が断った',dict(cmiss),cex); print('  運べない理由',cwhy.most_common(20))
