set pagination off
python
import gdb
class F(gdb.FinishBreakpoint):
    def __init__(s,n,fr): super().__init__(fr,internal=True); s.n=n; s.silent=True
    def stop(s):
        try:
            if s.return_value is not None and not int(s.return_value): log.append(s.n)
        except Exception as e: pass
        return False
log=[]
class B(gdb.Breakpoint):
    def stop(s):
        fr=gdb.newest_frame()
        try: F(fr.name()+":"+str(fr.older().find_sal().line)+" "+",".join("%s=%s"%(a.sym.name,a.sym.value(fr)) for a in []),fr)
        except Exception as e: pass
        return False
import re,subprocess
src=open('/tmp/m/up/src/c17_copy_call_internal.h').read()
i=src.index('static bool copy_call_emit_loop_name')
for n in set(re.findall(r'^(?:static )?bool (copy_call_\w+)\(',src[:i],re.M)):
    b=B(n,internal=True); b.silent=True
end
run FILE > /dev/null
python
print("\n".join(log[-14:]))
end
