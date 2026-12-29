# `unchecked.py` の答え（main fb131b48、2026-12-29）

```text
## ok
direct                   受理
key-known                受理
key-checked-twin         受理
link-then-key            受理
walk                     受理
has                      受理
ref-param                受理
## bad
ended                    2:64-2:97: error(semantic)[P3-STALE-POINTER]: pointer/ref does not refer to a current live incarnation
ended-direct             17:56-17:89: error(semantic)[P3-STALE-POINTER]: pointer/ref does not refer to a current live incarnation
other-domain             2:64-2:97: error(semantic)[ALLOCATED-DOMAIN-MISMATCH]: pointer requires matching readable live domain
other-domain-walk        6:59-6:92: error(semantic)[ALLOCATED-DOMAIN-MISMATCH]: pointer requires matching readable live domain
ended-walk               6:59-6:92: error(semantic)[P3-STALE-POINTER]: pointer/ref does not refer to a current live incarnation
launder-ptr              2:105-2:120: error(precision)[UNCHECKED-REF-USE]: the promise behind this ref does not prove a pointer
launder-callee           2:37-2:52: error(precision)[UNCHECKED-REF-USE]: the promise behind this ref does not prove a pointer
launder-callee-known     2:37-2:52: error(precision)[UNCHECKED-REF-USE]: the promise behind this ref does not prove a pointer
then-checked             2:110-2:133: error(precision)[ALLOCATED-DOMAIN-MISMATCH]: every link target requires the matching live domain
then-write               2:110-2:134: error(precision)[P7-SINGULAR-REF-PRECISION]: operation requires a concrete referent; joined ref facts are retained
write-mode               2:64-2:98: error(syntax)[UNCHECKED-READ-MODE]: contextual unchecked permits only explicit read mode
then-destroy-known       18:150-18:151: error(semantic)[P3-STALE-POINTER]: pointer/ref does not refer to a current live incarnation
escape                   17:73-17:128: error(semantic)[P8-EXIT-DEPENDENCY]: surviving state depends on the ending loan scope
destroy-while-ref        17:164-17:165: error(semantic)[P3-REF-CONFLICT]: operation conflicts with a live reference capability
payload-ref-then-reset   17:144-17:168: error(semantic)[ALLOCATED-DOMAIN-MISMATCH]: pointer requires matching readable live domain
```
