# usize = 6 bits, PTRDIFF_MAX = 31, exhaustively
U,P=63,31; R=range(U+1); bad=0
def ok(x):
    global bad
    if not x: bad+=1
for n in range(P+1):
  ok(n+1<=U and n+P+1<=U)
  for i in R:
    for c in R:
      if c<=i+1 and i<n:              # count from 1
        ok(c+1<=U and i+1<=U and c+1<=i+1+1)
      if c<=i and i<n: ok(c<n and c+1<=i+1)
  for lo in R:
    for hi in range(lo+1,n+1):
      for mid in (lo+(hi-lo)//2,(lo+hi)//2):
        ok(lo+hi<=U and mid<n and mid+1<=hi and lo<=mid<=n)
for a in R:
  for y in range(1,U+1):
    for x in range(a//y): ok(x*y+y<=a and all(x*y+r<a for r in range(y)))
print("violations",bad)
# controls: must break
print("P=U breaks len+1", 63+1>U, "| P=U breaks lo+hi", 62+63>U)
