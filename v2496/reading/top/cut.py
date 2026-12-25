"""curlの書き方（関数の本体は1桁目の "{" で始まり "}" で終わる）に頼って、関数や型を1つ切り出す"""
import re


def cut(text, name):
    lines = text.split("\n")
    for start, l in enumerate(lines):
        if not re.match(rf"(typedef )?struct {name} \{{|([A-Za-z][\w \*]*\b)?{name}\(", l):
            continue
        body = start if l.endswith("{") else next(i for i in range(start, len(lines)) if lines[i].startswith("{") or lines[i].endswith(";"))
        if lines[body].endswith(";"):
            continue  # 宣言だけ
        end = next(i for i in range(body, len(lines)) if lines[i].startswith("}"))
        if lines[start].startswith(name):
            start -= 1  # 戻り値の型が前の行にある
        if lines[start - 1].strip().endswith("*/"):
            start = next(i for i in range(start - 1, -1, -1) if lines[i].lstrip().startswith("/*"))
        return "\n".join(lines[start:end + 1]) + "\n"
    raise ValueError(name)
