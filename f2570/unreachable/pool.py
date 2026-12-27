import sys,glob,collections; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from alive import one
from concurrent.futures import ProcessPoolExecutor
F=sorted(sum((glob.glob(x) for x in sys.argv[2:]),[]))
def go(f):
    try: return f,one(sys.argv[1],open(f,errors='replace').read())
    except Exception as e: return f,('ERR',repr(e)[:80],[])
if __name__=='__main__':
    C=collections.Counter()
    with ProcessPoolExecutor(4) as ex:
        for f,(k,r,o) in ex.map(go,F,chunksize=8):
            C[k]+=1; C['def死・call生']+=bool(o)
            if k in('!!!','ERR') or o: print(f,k,r,o)
    print(C)
