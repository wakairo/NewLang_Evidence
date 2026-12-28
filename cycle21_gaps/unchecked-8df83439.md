# `unchecked.py` の今の答え（main 8df83439、2026-12-28）

```text
## ok
direct                   受理
key-known                2:64-2:97: error(semantic)[UNCHECKED-SOURCE-ORIGIN]: requires the exact source-issued local read operation
key-checked-twin         受理
link-then-key            2:64-2:97: error(semantic)[UNCHECKED-SOURCE-ORIGIN]: requires the exact source-issued local read operation
walk                     6:59-6:92: error(semantic)[UNCHECKED-SOURCE-ORIGIN]: requires the exact source-issued local read operation
has                      6:34-6:67: error(semantic)[UNCHECKED-SOURCE-ORIGIN]: requires the exact source-issued local read operation
ref-param                受理
## bad
ended                    2:64-2:97: error(semantic)[UNCHECKED-SOURCE-ORIGIN]: requires the exact source-issued local read operation
ended-direct             17:56-17:89: error(semantic)[P3-STALE-POINTER]: pointer/ref does not refer to a current live incarnation
other-domain             2:64-2:97: error(semantic)[UNCHECKED-SOURCE-ORIGIN]: requires the exact source-issued local read operation
other-domain-walk        6:59-6:92: error(semantic)[UNCHECKED-SOURCE-ORIGIN]: requires the exact source-issued local read operation
ended-walk               6:59-6:92: error(semantic)[UNCHECKED-SOURCE-ORIGIN]: requires the exact source-issued local read operation
launder-ptr              2:69-2:102: error(semantic)[UNCHECKED-SOURCE-ORIGIN]: requires the exact source-issued local read operation
launder-callee           2:1-2:54: error(precision)[P8-SIGNATURE-PRECISION]: signature needs unsupported body analysis
launder-callee-known     2:1-2:54: error(precision)[P8-SIGNATURE-PRECISION]: signature needs unsupported body analysis
then-checked             2:66-2:99: error(semantic)[UNCHECKED-SOURCE-ORIGIN]: requires the exact source-issued local read operation
then-write               2:66-2:99: error(semantic)[UNCHECKED-SOURCE-ORIGIN]: requires the exact source-issued local read operation
write-mode               2:64-2:98: error(syntax)[UNCHECKED-READ-MODE]: contextual unchecked permits only explicit read mode
then-destroy-known       18:150-18:151: error(semantic)[P3-STALE-POINTER]: pointer/ref does not refer to a current live incarnation
escape                   17:73-17:128: error(semantic)[P8-EXIT-DEPENDENCY]: surviving state depends on the ending loan scope
destroy-while-ref        17:164-17:165: error(semantic)[P3-REF-CONFLICT]: operation conflicts with a live reference capability
payload-ref-then-reset   17:144-17:168: error(semantic)[ALLOCATED-DOMAIN-MISMATCH]: pointer requires matching readable live domain
```
