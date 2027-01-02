"""ptr を渡す呼出しを何段つなげると落ちるか（スタック8MB）。使い方: depth.py"""
import subprocess,resource
def ck(b,t,s=8192):
    f=lambda: resource.setrlimit(resource.RLIMIT_STACK,(s*1024,resource.RLIM_INFINITY))
    q=subprocess.run([b,'--check','/dev/stdin'],input=t,capture_output=True,text=True,preexec_fn=f,timeout=60); return q.returncode
for rt,last in (('ptr<u8>','p'),('unit','')):
  def s2(N): return "".join(f"fn f{i}(p: ptr<u8>) -> {rt} {{ f{i+1}(p) }}\n" for i in range(N-1))+f"fn f{N-1}(p: ptr<u8>) -> {rt} {{ {last} }}\nfn main() -> unit {{ unit }}\n"
  for b in ('/tmp/r071','/tmp/c92','/tmp/s3j'):
    c=[(n,ck(b,s2(n))) for n in range(100,132,1)]
    cr=[n for n,r in c if r<0]; print(rt,b,'crash',(cr[0],cr[-1]) if cr else None,'rc129',ck(b,s2(129)),'1024:',ck(b,s2(1000)),'64MB:',ck(b,s2(128),65536),ck(b,s2(129),65536))
