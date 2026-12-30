"""Count source changes without emitting source, comments or names from the attachment."""
import argparse
import difflib
import json
from pathlib import Path
import re

LEX=re.compile(r'/\*.*?\*/|//[^\n]*|"(?:[^"\\]|\\.)*"|\'(?:(?:[^\'\\])|\\.)*\'|'
               r'[A-Za-z_]\w*|(?:0[xX][0-9a-fA-F]+|\d+)|==|!=|<=|>=|&&|\|\||[^\s]',re.S)
COMMENTS=re.compile(r'/\*.*?\*/|//[^\n]*|"(?:[^"\\]|\\.)*"|\'(?:(?:[^\'\\])|\\.)*\'',re.S)

def tokens(text):
    return [token for token in LEX.findall(text) if not token.startswith(("/*","//"))]

def without_comments(text):
    return COMMENTS.sub(lambda m: ("\n"*m[0].count("\n")) if m[0].startswith(("/*","//")) else m[0],text)

def function_bodies(text,ext):
    source=tokens(text)
    out={}
    for i,t in enumerate(source):
        if t!="{" or not i: continue
        # Function definitions, not blocks. Both fixed source grammars use named function declarations.
        if ext=="nl":
            if source[i-1] not in ("unit","bool","i32","Prepared") and source[i-1] in (";",")","else","}"):
                continue
            brace=next((j for j in range(i-1,-1,-1) if source[j] in ("{","}",";","fn")),None)
            if brace is None or source[brace]!="fn": continue
            name=source[brace+1]
        else:
            if source[i-1]!=")":continue
            depth=1
            j=i-2
            while j>=0 and depth:
                depth+=(source[j]==")")-(source[j]=="(")
                j-=1
            if j<0 or source[j] in {"if","while","switch","for"}:continue
            name=source[j]
        if name in out:continue
        depth=1
        end=i+1
        while end<len(source) and depth:
            depth+=(source[end]=="{")-(source[end]=="}")
            end+=1
        assert depth==0
        out[name]=source[i+1:end-1]
    return out

def delta(a,b):
    return [(op,j-i,l-k) for op,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if op!="equal"]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("candidates", type=Path)
    options = parser.parse_args()
    summary={}
    for level in (1,2,3):
        for arm,ext in (("c","c"),("pank","nl")):
            old=(options.fixture/"stages"/str(level)/f"base.{ext}").read_text()
            new=(options.candidates/f"stage-{level}.{ext}").read_text()
            blocks=delta(tokens(old),tokens(new))
            stripped=[without_comments(t) for t in (old,new)]
            active_lines=[[line.strip() for line in t.splitlines() if line.strip()] for t in stripped]
            changed=delta(*active_lines)
            a,b=function_bodies(old,ext),function_bodies(new,ext)
            assert "update_pair" in a and "update_pair" in b
            approved_names=set(a)
            summary[f"{level}-{arm}"] = {
                "nonblank_code_lines_before":len(active_lines[0]),"nonblank_code_lines_after":len(active_lines[1]),
                "code_line_diff_removed":sum(x[1] for x in changed),"code_line_diff_added":sum(x[2] for x in changed),
                "token_diff_removed":sum(x[1] for x in blocks),"token_diff_added":sum(x[2] for x in blocks),
                "function_count_before":len(a),"function_count_after":len(b),
                "function_set_preserved":set(a)==set(b),
                "existing_function_bodies_changed":sum(a[key]!=b[key] for key in approved_names&b.keys()),
                "entry_body_changed":a["update_pair"]!=b["update_pair"],
            }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
