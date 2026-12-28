exec(open('tmp/fix2.py').read().split("ed('A'")[0])
S5='/*@ assert layout(s); */ /*@ assert heads(s); */ /*@ assert nexts(s); */ /*@ assert times(s); */ /*@ assert tags(s); */'
for x,t in(('A','times'),('B','1')):
    st="    s->items[s->count] = (struct item){at, size, %s, *head};\n"%t
    ed(x,[(st,st+"    //@ assert tag(s->items[s->count].at, s->items[s->count].size) && tags(s);\n")])
ed('D',[("    if (it) it->times = it->times >","    if (it) it->times = it->times >")])
s="it->times > MOST / 2 ? MOST : it->times * 2;\n"
ed('D',[(s,s+"    "+S5+"\n")])
ed('B',[("            //@ ghost M++;\n            if (last)","            //@ assert last == \\null || last->times <= M;\n            //@ ghost M++;\n            if (last)")])
