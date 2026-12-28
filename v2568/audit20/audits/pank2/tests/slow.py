import sys;sys.argv=['t','B',sys.argv[1]]
import time;exec(open('tmp/t.py').read().replace("__name__=='__main__'","0"))
b=b'A\xff\xff'+b'x'*65535+b'R\0\0'*20000
s=time.time();r=call(b,100000);print(r[0],r[1][:6].hex(),len(b),'bytes',time.time()-s,'s')
