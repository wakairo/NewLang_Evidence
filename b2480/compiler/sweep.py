"""verdict of every .nl of the tree: old compiler against the copy"""
import subprocess,sys,re,glob,concurrent.futures as cf
A,B,root=sys.argv[1:4]
fs=sorted(glob.glob(root+"/**/*.nl",recursive=True))
def v(nc,f):
    try: r=subprocess.run([nc,f],capture_output=True,text=True,errors="replace",timeout=20)
    except subprocess.TimeoutExpired: return "timeout"
    return (r.returncode, r.stdout if r.returncode==0 else re.sub(r"^.*?\.nl","",r.stderr))
def one(f): a,b=v(A,f),v(B,f); return f,a==b,a,b
n=d=0
with cf.ThreadPoolExecutor(4) as e:
    for f,same,a,b in e.map(one,fs):
        n+=1
        if not same: d+=1; print(f[len(root):],a[0] if a[0]==0 else a[1][:150],"=>",b[0] if b[0]==0 else b[1][:150])
print("files",n,"differ",d)
