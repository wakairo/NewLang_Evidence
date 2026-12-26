"""変更で足した行にある、参照・移動・渡しの数（../promises/sites.py を使う）。
使い方: added.py 差分のある所   差分は changes.py の出力。足りない宣言は下の STUB で補う"""
import subprocess,sys,pathlib,tempfile
H=pathlib.Path(sys.argv[1]); S=pathlib.Path(__file__).parent/"../promises/sites.py"
STUB={"z12":"#include <stdio.h>\ntypedef unsigned z_crc_t;\n#define FAR\n#define local static\n",
"c27":"#include <stdlib.h>\ntypedef int CURLcode; struct dynbuf{char*p;}; void curlx_dyn_init(struct dynbuf*,size_t); int curlx_dyn_addn(struct dynbuf*,const void*,size_t); char*curlx_dyn_ptr(struct dynbuf*); char*curlx_strdup(const char*); void*curlx_malloc(size_t); void Curl_hexbyte(unsigned char*,unsigned char);\n",
"c43":"#include <string.h>\n#include <stdbool.h>\nstruct Curl_ssl{size_t(*version)(char*,size_t);}; extern struct Curl_ssl Curl_ssl_multi,*Curl_ssl,*available_backends[]; int multissl_init(void*); int msnprintf(char*,size_t,const char*,...); int curl_msnprintf(char*,size_t,const char*,...); void curlx_strcopy(char*,size_t,const char*,size_t);\n#define CURLMIN(a,b) ((a)<(b)?(a):(b))\n"}
FN={"z12":["write_table"],"c27":["auth_digest_string_quoted"],"c43":["multissl_version","Curl_multissl_version"]}
for d in("z12","c27","c43a","c43"):
    for p in sorted((H/d).glob("*.diff")):
        L=p.read_text().split("\n")[3:]; k=d[:3]
        if all(l[:1]=="+" for l in L if l) or not any(l[:1]=="+" for l in L): continue
        new=[(l[:1]=="+",l[1:]) for l in L if l[:1]!="-"]; pre=STUB[k]; n0=pre.count("\n")
        if any("#ifdef" in l for _,l in new): new=[(a,"" if l.startswith("#") else l) for a,l in new]
        with tempfile.NamedTemporaryFile("w",suffix=".c") as f:
            f.write(pre+"\n".join(l for _,l in new)+"\n"); f.flush()
            for fn in FN[k][::-1] if d=="c43a" else FN[k][:1]:
                r=subprocess.run([sys.executable,S,f.name,fn,"--","-std=gnu99"],capture_output=True,text=True)
                if r.returncode==0: break
        if r.returncode: print(d,p.stem,"×",r.stderr.strip()[-150:]); continue
        add={n0+i+1 for i,(a,_) in enumerate(new) if a}
        s=[x.split("\t") for x in r.stdout.splitlines()]; s=[x for x in s if x[2]!="->"]
        print(d,p.stem,"足した行の確認",sum(int(x[1]) in add for x in s),"関数全体",len(s),sep="\t")
