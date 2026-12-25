"""Time a program with 1, 2, 4, ... choices of which allocation to hand back. usage: choices.py BASE CANDIDATE"""
import subprocess,re,sys,time,os,resource
H="struct Node { next: Option<ptr<Node>>, payload: u8, }\n"
D=lambda v:f"let OneBacking {{ allocation, raw }} = {v}; deallocate(allocation, raw);"
P="(keep: bool, first: OneBacking, second: OneBacking) -> OneBacking"
R0=f"fn choose{P} {{ if (keep) {{ {D('second')} return first; }} else {{ {D('first')} return second; }} }}\n"
COND="usize(1) < usize(2)"
def carried(n,step):
    def rest(i):
        if i==n: return D(f'p{n}')+" unit"
        return f"match try_allocate_one<Node>() {{ None => {{ {D('p%d'%i)} unit }}, Some(n{i}) => {{ {step(i)} {rest(i+1)} }}, }}"
    return f"match try_allocate_one<Node>() {{ None => {{ unit }}, Some(p0) => {{ {rest(0)} }}, }}"
call=lambda i:f"let p{i+1} = choose({COND}, p{i}, n{i});"
inline=lambda i:f"let p{i+1} = if ({COND}) {{ {D('n%d'%i)} p{i} }} else {{ {D('p%d'%i)} n{i} }};"
one=lambda step:carried(1,step)
SHAPES={
 'result chosen again, by function':lambda n:H+R0+f"fn main() -> unit {{ {carried(n,call)} }}\n",
 'result chosen again, by if':lambda n:H+f"fn main() -> unit {{ {carried(n,inline)} }}\n",
 'released before the next, by function':lambda n:H+R0+"fn main() -> unit { "+' '.join(one(call)+';' for _ in range(n))+" unit }\n",
 'released before the next, by if':lambda n:H+"fn main() -> unit { "+' '.join(one(inline)+';' for _ in range(n))+" unit }\n",
 'released inside a function called n times':lambda n:H+R0+f"fn step() -> unit {{ {one(call)} }}\nfn main() -> unit {{ "+"step(); "*n+"unit }\n",
}
