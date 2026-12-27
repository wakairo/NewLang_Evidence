"""1つのファイルから、段ごとの版と、誤りを入れた版を作る。#if／#elif／#else／#endif だけ。入れ子も可。
  variant.py FILE STAGE [BUG]"""
import re, sys


def variant(text, stage, bug=""):
    out, stack = [], []  # stack：[今の枝を出すか, どれかの枝を出したか]
    for l in text.splitlines():
        m = re.match(r"#(if|elif|else|endif)\b(.*)", l)
        if not m:
            if all(s[0] for s in stack):
                out.append(l)
            continue
        k = m[1]
        on = k == "else" or k != "endif" and bool(eval(m[2], {"STAGE": stage, "BUG": bug}))
        if k == "if":
            stack.append([on, on])
        elif k == "endif":
            stack.pop()
        else:
            on = on and not stack[-1][1]
            stack[-1] = [on, on or stack[-1][1]]
    assert not stack
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    print(variant(open(sys.argv[1]).read(), int(sys.argv[2]), *sys.argv[3:4]), end="")
