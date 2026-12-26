"""Puts one fault at a time in C1 and checks that upstream's tests or differ.c sees it.  usage: faults.py <C0 dir> <work dir>"""
import os,subprocess,sys
here=os.path.dirname(os.path.abspath(__file__)); c0,out=sys.argv[1:3]
F=[("last_len > 3)","last_len > 2)"),("in.pos += last_len - 3","in.pos += last_len - 2"),("newlines = 0;\n        }","}"),
("['|'] = 1","['|'] = 0"),("['~'] = 1","['~'] = 0,  ['\"'] = 1"),("u == 0x7f","u == 0x7e"),("u < 0x20 ||","u < 0x1f ||"),
("|| *pos == '\\t'))","))"),("(prefix) + 2)","(prefix) + 1)"),("in->pos < 4)","in->pos < 3)"),
("if (header->name_len == 0)\n            return MALFORMED;\n",""),("may_continue && is_blank","is_blank"),
("if (*num_headers == max_headers)\n            return MALFORMED;\n",""),("*num_headers == max_headers","*num_headers + 1 == max_headers"),
("if (*msg_len != 0 && **msg != ' ')\n        return MALFORMED;\n",""),("sizeof(size_t) * 2","sizeof(size_t) * 2 - 1"),
("d._hex_count = 0;\n",""),("if (d._hex_count == 0)","if (0)"),("else if (d.consume_trailer)","else if (1)"),
("if (dst != src)\n        memmove(buf + dst, buf + src, len - src);",""),("d.bytes_left_in_chunk * 16 + digit","d.bytes_left_in_chunk * 10 + digit"),
("*decoder = d;",""),("if (*method_len == 0 || *path_len == 0)\n        return MALFORMED;\n",""),
("return INCOMPLETE;\n    *token = in","return MALFORMED;\n    *token = in"),
("ret = len - src; /*","ret = 0; /*"),("else if (c != '\\r')\n                d._state = CHUNKED_IN_TRAILERS_LINE_MIDDLE","else\n                d._state = CHUNKED_IN_TRAILERS_LINE_MIDDLE")]
src=open(here+'/picohttpparser.c').read()
O="-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -w".split()
fn="phr_parse_request phr_parse_response phr_parse_headers phr_decode_chunked phr_decode_chunked_is_in_data".split()
R=lambda p:[f'-D{f}={p}{f}' for f in fn]
def cc(*a): subprocess.run(['gcc-14',*O,'-I'+here,*a],check=True)
cc('-I'+c0,*R('c0_'),'-c',c0+'/picohttpparser.c','-o',out+'/f0.o'); cc('-c',here+'/differ.c','-o',out+'/fd.o')
cc('-I'+c0,'-c',c0+'/test.c','-o',out+'/ft.o'); cc('-I'+c0,'-c',c0+'/picotest/picotest.c','-o',out+'/fp.o')
seen=[0,0]
for a,b in F:
    assert src.count(a)>=1,a
    open(out+'/m.c','w').write(src.replace(a,b,1))
    cc('-c',out+'/m.c','-o',out+'/m.o'); cc(out+'/m.o',out+'/ft.o',out+'/fp.o','-o',out+'/mu')
    cc(*R('c1_'),'-c',out+'/m.c','-o',out+'/mr.o'); cc(out+'/mr.o',out+'/f0.o',out+'/fd.o','-o',out+'/md')
    def bad(c):
        try: return subprocess.run(c,capture_output=True,timeout=60).returncode!=0
        except subprocess.TimeoutExpired: return True
    u,d=bad([out+'/mu']),bad([out+'/md','200000']); seen[0]+=u; seen[1]+=d
    print('upstream','sees' if u else '-   ','differ','sees' if d else 'MISSES',repr(b[:60]) if b else 'removed: '+repr(a[:60]),sep='\t')
print(len(F),'faults; upstream sees',seen[0],'; differ sees',seen[1])
