import subprocess,re
import sys; N=sys.argv[1]  # usage: s30-cut.py NEWLANGC, with S30.pank of archive/cycle18-r-originals as /tmp/m21/S30.nl
s=open('/tmp/m21/S30.nl').read()
def go(n,t):
    open('/tmp/m21/x.nl','w').write(t); r=subprocess.run([N,'--check','/tmp/m21/x.nl'],capture_output=True,text=True); print(n,r.returncode,(r.stdout+r.stderr)[:200].strip())
go('orig',s)
go('noappend',s.replace('let glued = fields == usize(0) || append(t, glue);','let glued = true;'))
go('nosub',s.replace('!append(t, subspan(line, start, end - start))','!append(t, line)'))
go('onlysub',s.replace('!glued || !append(t, subspan(line, start, end - start))','!append(t, subspan(line, start, end - start))'))
go('two_calls',s.replace('let glued = fields == usize(0) || append(t, glue);','let glued = append(t, glue);'))
go('two_calls_if',s.replace('let glued = fields == usize(0) || append(t, glue);','if (!append(t, glue)) { break Option<usize>::None; } else { }; let glued = true;'))
go('glue_only',s.replace('if (!glued || !append(t, subspan(line, start, end - start))) {','if (!glued) {'))
go('or_noappend',s.replace('let glued = fields == usize(0) || append(t, glue);','let glued = fields == usize(0) || len(glue) > usize(3);'))
go('no_reserve_in_append',s.replace('''    if (!reserve(t, len(piece))) {
        return false;
    } else { };
    let data''','    let data'))
go('assert_help',s.replace('            break Option<usize>::Some(fields + usize(1));','            assert(fields <= start); break Option<usize>::Some(fields + usize(1));'))
