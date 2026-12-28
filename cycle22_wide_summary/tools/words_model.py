import ctypes,random,subprocess
subprocess.run(['gcc-14','-O1','-shared','-fPIC','-fsanitize=undefined','-fno-sanitize-recover=all','W.c','-o','w.so'],check=True)
f=ctypes.CDLL('./w.so').count;f.restype=ctypes.c_size_t;f.argtypes=[ctypes.c_char_p,ctypes.c_size_t]
K={b'red':1,b'blue':2,b'green':3,b'black':4}
def m(t):
    line=1;d=0
    while True:
        if b'\n' not in t: return line
        l,t=t.split(b'\n',1)
        if l not in K: return line
        k=K[l]
        if k==1: d+=1
        else:
            if d==0: return 0
            if k==2: d-=1
        line+=1
R=random.Random(1);n=0
for _ in range(20000):
    t=b''.join(R.choice([b'red']*4+[b'blue',b'blue',b'green',b'black',b'x'if R.random()<.1 else b'red'])+(b'\n' if R.random()<.97 else b'') for _ in range(R.randrange(12)))
    assert f(t,len(t))==m(t),t; n+=1
print(n,'ok')
