import subprocess,glob,sys
from concurrent.futures import ThreadPoolExecutor
fs=sorted(glob.glob('/home/user/NewLang_Compiler/tests/**/*.nl',recursive=True))+glob.glob('/home/user/w/p/**/*.nl',recursive=True)
def one(f):
    try: p=subprocess.run([sys.argv[1],f],capture_output=True,timeout=100)
    except subprocess.TimeoutExpired: return f,'timeout'
    return (f,p.stderr[:400]) if b'Sanitizer' in p.stderr or b'runtime error' in p.stderr or p.returncode<0 else None
with ThreadPoolExecutor(4) as p: r=[x for x in p.map(one,fs) if x]
print(len(fs),len(r)); [print(x) for x in r[:8]]
