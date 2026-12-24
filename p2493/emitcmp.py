import csv,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
D='/home/user/w/t81/nl/'; import glob
fs=[D+r['id']+'.nl' for r in csv.DictReader(open('/home/user/w/t81/out/int1.tsv'),delimiter='\t') if r['expected']=='safe'][:]
sys.path.insert(0,'gen'); sys.argv=['x']
import close93 as c,random
for i in range(300000,300200):
    f=f'/tmp/s/ec{i}.nl'; open(f,'w').write(c.text(c.gen(random.Random(i)))); fs.append(f)
def one(f):
    o=[subprocess.run([f'l/{b}/newlangc',f],capture_output=True) for b in ('eager','eagerrep')]
    b=subprocess.run(['b1/newlangc',f],capture_output=True)
    return (o[0].returncode,o[0].stdout==o[1].stdout and o[0].returncode==o[1].returncode, b.stdout==o[0].stdout,b.returncode==o[0].returncode)
import collections; print(collections.Counter(ThreadPoolExecutor(3).map(one,fs)))
