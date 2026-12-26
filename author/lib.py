GOOD=[];BAD=[];HDR=[]
def G(i,t,v,drv,h=None,c=None): GOOD.append((i,t,v,drv,h,c))
def B(i,t,v): BAD.append((i,t,v))
def BH(i,t,v): HDR.append((i,t,v))
