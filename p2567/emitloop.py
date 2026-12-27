import sys,subprocess,tempfile,collections,itertools,re; sys.path.insert(0,'/tmp/w/l')
from loopsum import make
from concurrent.futures import ThreadPoolExecutor
P=[(a,b,c) for a in (0,1,2,5,100,127) for b in (0,1,3,16,127) for c in (0,2,9,126)]
def one(s):
    src,bad=make(s); ty='i8' if 'a: i8' in src else 'u8'
    if subprocess.run([sys.argv[1],'--check','/dev/stdin'],input=src,capture_output=True,text=True).returncode: return 'refused'
    src=src[:src.index('fn main')]+'fn main() -> unit { '+' '.join(f'let r{i} = f({ty}({a}), {ty}({b}), {ty}({c}));' for i,(a,b,c) in enumerate(P[s%7::17]))+' unit }\n'
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(src); q=subprocess.run([sys.argv[1],'--emit-c17-to',d+'/a.c',d+'/a.nl'],capture_output=True,text=True)
        if q.returncode: return 'NO C '+(re.search(r'\[([\w-]+)\]',q.stderr) or [0,q.stderr[:80]])[1]+f' {s}'
        if subprocess.run(['gcc-14','-w','-std=c17','-fsanitize=undefined','-fno-sanitize-recover=all',d+'/a.c','-o',d+'/a'],capture_output=True).returncode: return 'CC'
        try: return f'run {subprocess.run([d+"/a"],capture_output=True,timeout=5).returncode}'
        except subprocess.TimeoutExpired: return 'endless'
if __name__=="__main__":
  with ThreadPoolExecutor(4) as ex: print(collections.Counter(ex.map(one,range(int(sys.argv[2]),int(sys.argv[3])))))
