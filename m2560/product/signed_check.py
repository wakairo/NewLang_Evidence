q=lambda a,y:(abs(a)//abs(y))*(1 if (a<0)==(y<0) else -1)
R=range(-128,128); n=bad=0
for y in range(0,128):
  for a in range(0,128):
    for x in range(0,128):
      if y==0 or x<=q(a,y):
        n+=1; bad+= not (0<=x*y<=a)
print('全部0以上',n,bad)
def cnt(f):
  k=0;ex=None
  for y in R:
    for a in R:
      for x in R:
        if f(x,y,a) and y!=0 and x<=q(a,y) and not (0<=x*y<=a): k+=1; ex=ex or (x,y,a)
  return k,ex
print('aの条件なし',cnt(lambda x,y,a:x>=0 and y>=0)); print('xなし',cnt(lambda x,y,a:a>=0 and y>=0)); print('yなし',cnt(lambda x,y,a:a>=0 and x>=0))
