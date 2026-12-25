#!/usr/bin/env python3
# もしもの測定。NEWLANGC=... を渡し、compare.py の NEWLANGC の代わりに使う。写しの関数の引数にだけ restrict を付ける。
# Pankでは範囲が重なってよいので、このまま採ってはいけない（overlap.nl）
import os,re,subprocess,sys
g=subprocess.run([os.environ['NEWLANGC'],sys.argv[1]],capture_output=True,text=True,check=True).stdout
m=re.search(r'^static void (nl_fn_\d+)\(const nl_read_span_type_\d+ (nl_local_\d+), const nl_write_span_type_\d+ (nl_local_\d+)\)\n\{\n.*?^\}\n',g,re.M|re.S)
if m:
    f=m.group(0); r,w=m.group(2),m.group(3)
    b=f.replace('{\n','{\n    const uint8_t *restrict const rp = %s.data; uint8_t *restrict const wp = %s.data;\n'%(r,w),1)
    b=re.sub(r'(nl_actual_\d+_0)\.data',lambda k:('rp' if re.search(k.group(1)+r' = '+r+';',f) else 'wp'),b)
    h=f.split('\n')[0]; ty=re.findall(r'nl_\w+_type_\d+',h); nm=m.group(1)
    b=b.split('\n',3)[3]
    inner='static void %s_r(const uint8_t *restrict const rp, uint8_t *restrict const wp, const %s %s, const %s %s)\n{\n'%(nm,ty[0],r,ty[1],w)+b
    b=inner+h+'\n{\n    %s_r(%s.data, %s.data, %s, %s);\n}\n'%(nm,r,w,r,w)
    g=g.replace(f,b)
sys.stdout.write(g)
