import sys; sys.path.insert(0, __import__('os').path.dirname(__file__)); X,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.argv=['x']
from fuzz import *
import fuzz
with ProcessPoolExecutor(4) as ex:
    R=list(ex.map(fuzz.one,[(X,s,True) for s in range(A,B,10)],chunksize=8))
print([s for k,s,_ in R if k.startswith('main')],collections.Counter(k for k,_,_ in R))
