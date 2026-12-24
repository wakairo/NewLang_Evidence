import sys,os
os.environ['DOM']='1'; os.environ['READ']='1'
sys.argv=['x','proto','','']
import cause as C, fuzz56 as F
dom={i:'life' for i in range(99)}
for a,t,sel in [(0,2,(0,1)),(0,1,(0,1)),(0,0,(0,1)),(0,0,(1,0)),(0,2,(1,0)),(1,2,(0,1)),(0,1,(0,2)),(0,1,(1,0))]:
  for init in (0,1):
    p=[('link',a,'next',('n',t))]+([('link',(set(sel)-{a}).pop(),'next',('n',t))] if init else [])+[('selp','q1',True)+sel,('getp','l2','q1'),('fol','x3','l2')]
    print('link %d.next->%d'%(a,t),'other field',['None','same target'][init],'choose',sel,C.chk(F.emit(p,dom,{})),'oracle',F.oracle(p,dom))
