import sys
n,k=map(int,sys.argv[1:3]); heap=sys.argv[3]=='h'
O={1,2,n}
s='sum Own { '+', '.join(f"A{i}({'HeapArray<u8>' if i in O else 'u32'})" for i in range(1,n+1))+' }\n'
s+='fn empty(o: Own) -> u32 { match o {\n'+''.join(f" A{i}(p) => {{ {'release_heap(p); u32(1)' if i in O else 'if (p < u32(9)) { p + u32(1) } else { u32(0) }'} }},\n" for i in range(1,n+1))+' } }\n'
if not heap: s=s.replace('HeapArray<u8>','u32').replace('release_heap(p); ','')
s+='export(c) fn own(c: u32) -> u32 {\n'
for i in range(k):
  if heap: s+=f" if (c == u32({i})) {{ let a = match try_heap_array<u8>(usize(3)) {{ None => {{ return u32(9); }}, Some(g) => {{ g }}, }}; return empty(Own::A{i%2+1}(a)); }} else {{ unit }};\n"
  else: s+=f" if (c == u32({i})) {{ return empty(Own::A{i%2+1}(c)); }} else {{ unit }};\n"
s+=' u32(0)\n}\n'; print(s)
