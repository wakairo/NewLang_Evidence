import sys
s=sys.stdin.read()
for o,n in ((  """            if (a == i64(-9223372036854775808) && b == i64(-1)) {
                Eval::Failed(Fault { code: fault_overflow(), at: at })
            } else { Eval::Value(a / b) }""","""            if (b == i64(-1)) { if (a == i64(-9223372036854775808)) {
                Eval::Failed(Fault { code: fault_overflow(), at: at })
            } else { Eval::Value(i64(0) - a) } } else { Eval::Value(a / b) }"""),("""        if (a == i64(-9223372036854775808) && b == i64(-1)) {
            return Result<i64,Fault>::Err(Fault::Overflow(at));
        } else { };
""","""        if (b == i64(-1)) {
            if (a == i64(-9223372036854775808)) { return Result<i64,Fault>::Err(Fault::Overflow(at)); } else { };
            return Result<i64,Fault>::Ok(i64(0) - a);
        } else { };
""")): s=s.replace(o,n)
sys.stdout.write(s)
