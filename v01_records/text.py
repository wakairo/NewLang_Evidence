"""Text (#2698): three insides of one growing text. usage: text.py NEWLANGC [CC]
used = how many are in use; left = how many more fit; stale = left is not set again by grow."""
import sys,subprocess,os
N=sys.argv[1]; CC=sys.argv[2] if len(sys.argv)>2 else None
def text(kind):
    f='used' if kind=='used' else 'left'
    size='read(t@used)' if kind=='used' else '{ let n = len(array_span(t@data)); let l = read(t@left); if (l <= n) { n - l } else { usize(0) } }'
    push=('let at = read(t@used); if (at < len(out)) { store(element(out, at), x); store(t@used, at + usize(1)); true } else { false }' if kind=='used' else
          'let l = read(t@left); if (l >= usize(1) && l <= len(out)) { store(element(out, len(out) - l), x); store(t@left, l - usize(1)); true } else { false }')
    again={'used':'','left':'let l = read(t@left); let more = n - len(array_span(t@data)); if (l <= usize(1000)) { if (more <= usize(1000)) { store(t@left, l + more) } else { unit } } else { unit }; ','stale':''}[kind]
    return f'''struct Text {{ data: HeapArray<u8>, {f}: usize }}
fn size(t: ref<read,Text>) -> usize {{ {size} }}
fn push(t: ref<write,Text>, x: u8) -> bool {{ let out = array_span(t@data); {push} }}
fn grow(t: ref<write,Text>, n: usize) -> bool {{
    match try_heap_array<u8>(n) {{
        None => {{ false }},
        Some(big) => {{
            let fits = loan_write(big) {{ |w|
                let to = array_span(w); let from = array_span(t@data);
                if (len(from) <= len(to)) {{ copy_elements(subspan(to, usize(0), len(from)), from); true }} else {{ false }}
            }};
            if (fits && n >= len(array_span(t@data))) {{ {again}release_heap(replace(t@data, big)); true }} else {{ release_heap(big); false }}
        }},
    }}
}}
fn start(d: HeapArray<u8>) -> Text {{ let n = loan_read(d) {{ |r| len(array_span(r)) }}; Text {{ data: d, {f}: {'usize(0)' if kind=='used' else 'n'} }} }}
'''
def main(steps,want,extra=''):
    return '''export(c) fn go(n: usize) -> usize { match try_heap_array<u8>(usize(4)) { None => { usize(99) }, Some(d) => { let t = start(d);
 let a = loan_write(t) { |w| push(w, u8(7)) }; let s0 = loan_read(t) { |r| size(r) }; let b = loan_write(t) { |w| grow(w, n) }; let s = loan_read(t) { |r| size(r) }; '''+extra+''' let Text { data, %s } = t; release_heap(data); if (b) { s + usize(10) } else { s } }, } }
'''
for k in('used','left','stale'):
    s=text(k)+main(0,0)%('used' if k=='used' else 'left'); open(k+'.nl','w').write(s)
    r=subprocess.run([N,'--check',k+'.nl'],capture_output=True,text=True); print(k,'check',r.returncode,(r.stderr+r.stdout)[:160].replace('\n',' '))
# what the caller may rely on without the body: the answer of size before and after grow
for k in('used','left','stale'):
    s=text(k)+(main(0,0,'assert(s <= usize(4) || s0 > usize(4));'))%('used' if k=='used' else 'left')
    r=subprocess.run([N,'--audit-summaries',k+'.nl'],capture_output=True,text=True)
    import json
    for l in r.stdout.split('\n'):
        if l.startswith('{') and '"grow"' in l and '"definition"' in l: print(k,l[:1500]); break
