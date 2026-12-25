import re,os,sys
dirs={'zlib':['.'],'curl':['lib'],'cjson':['.'],'jansson':['src'],'expat':['.'],'libyaml':['src'],'libpng1.6':['.'],'jq':['src'],'lua5.4':['src']}
A=r'(?:\b(?:malloc|calloc|realloc|ZALLOC|MALLOC|REALLOC|CALLOC|Curl_saferealloc|strdup|Curl_memdup|jsonp_malloc|jsonp_realloc|yaml_malloc|yaml_realloc|png_malloc\w*|png_calloc|png_realloc_array|jv_mem_\w+|poolStoreString|luaM_\w+)|(?:->|\.)(?:allocate|reallocate|malloc_fcn|realloc_fcn))\s*\('
n=0
for d,subs in dirs.items():
  for sub in subs:
    r=os.path.join(d,sub)
    for f in sorted(os.listdir(r)):
      if not f.endswith('.c') or re.search('test|example|minigzip|xmlparse_',f): continue
      src=open(os.path.join(r,f),errors='replace').read()
      src=re.sub(r'/\*.*?\*/',lambda m:re.sub(r'[^\n]','',m[0]),src,flags=re.S)
      L=src.split('\n'); fn='?'
      for i,l in enumerate(L):
        m=re.match(r'^(?!\s|#|\}|\{|if|else|for|while|switch|return)[\w\s\*\(\),]*?\b(\w+)\s*\(',l)
        if m and not l.rstrip().endswith(';'): fn=m[1]
        if re.search(A,l) and not l.startswith('#'):
          j=' '.join(x.strip() for x in L[max(0,i-1):i+3])
          print(f'{d}/{f}:{i+1}:{fn}: {j[:210]}'); n+=1
print(n,file=sys.stderr)
