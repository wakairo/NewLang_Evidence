import sys; X,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.argv=['x']
from fuzz import *
import fuzz
with ProcessPoolExecutor(4) as ex:
    R=list(ex.map(fuzz.one,[(X,s,False) for s in range(A,B,9)],chunksize=16))
print(collections.Counter(k for k,_,_ in R)); print(next((x[2] for x in R if x[0]=='UNSOUND'),''))
