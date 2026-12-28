import sys;sys.argv=['t','G',sys.argv[1]]
exec(open('tmp/t.py').read().replace("__name__=='__main__'","0"))
for z in (65526,65527,65528,65535):
  b=b'A'+z.to_bytes(2,'big')+b'x'*z+b'A\0\1y'
  r,o=call(b,200000);print('first size',z,'second starts at',z+8,'answer',r,o[-9:].hex(),'model',model(b,200000,None)[0])
