import sys; import fuzz56 as f, csv, os, hashlib
from multiprocessing import Pool
rows=[int(r['seed']) for r in csv.DictReader(open('manifest-4000.tsv'),delimiter='\t') if r['expected']=='oracle-cap']
def g(s):
    p,d=f.make(s); k=f.oracle(p,d,cap=4000000)
    src=f.emit(p,d,f.concrete(p,d) if k==set() else {})
    return s,k,src
if __name__=='__main__':
    os.makedirs('restored',exist_ok=True)
    with Pool(4) as P: r=P.map(g,rows,chunksize=1)
    with open('restored.tsv','w') as o:
        o.write('seed\texpected\toracle_kinds\tsource_bytes\tsource_sha256\n')
        for s,k,src in r:
            b=src.encode(); open(f'restored/{s}.nl','wb').write(b)
            o.write('\t'.join([str(s),'oracle-cap' if k is None else 'check-reject' if k else 'safe','+'.join(sorted(k or [])),str(len(b)),hashlib.sha256(b).hexdigest()])+'\n')
