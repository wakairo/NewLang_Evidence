cd /home/user/w/t81/archive/cycle8-next-set; python3 measure.py /home/user/w/b1/newlangc public.jsonl /home/user/w/t81/out/$1.tsv >/dev/null
python3 - $1 <<'P'
import csv,collections,sys
c=collections.Counter();e=collections.defaultdict(list)
for r in csv.DictReader(open(f'/home/user/w/t81/out/{sys.argv[1]}.tsv'),delimiter='\t'):
    if r['column']+r['expected'] in('Asafe','Bsafe'): c[(r['column'],r['class'],r['code'])]+=1; e[(r['column'],r['class'],r['code'])].append(r['id'])
    else: c[(r['column'],'unsafe',r['verdict'])]+=1
for k,v in sorted(c.items(),key=lambda x:(x[0][0],-x[1])): print(v,*k,*e[k][:6 if v<20 else 0])
P
