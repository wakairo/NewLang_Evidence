import glob
src=open('/tmp/ev/advisor-probes/compiler-569d7452/tools/fz.py').read()
i=src.index('S=[');j=src.index('\ndef mut')
S="S=[open(f).read() for f in glob.glob('/tmp/w/0a4864c9/tests/p2557/holding/*')+glob.glob('/tmp/ev/advisor-probes/compiler-c7881021/own/[01]*')+['/tmp/w/h/own/%s.nl'%k for k in ('h01_three_close_middle_first','h12_nested_match_two','h13_recursive_nesting','h18_open_if_flag_then_close_later')]]"
s=(src[:i]+S+src[j:]).replace('/tmp/b-new/newlangc','/tmp/w/0a4864c9/b/newlangc').replace('/tmp/new/','/tmp/w/0a4864c9/').replace('/tmp/p/fz','/tmp/w/fz').replace("ThreadPoolExecutor(4)","ThreadPoolExecutor(3)").replace("for k in '012'","for k in '0123'")
exec(compile(s,'fz','exec'))
