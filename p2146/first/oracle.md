# FIRST fixed before the first execution

Base 86f87d8581077db72fdc768fc6af1fabe8f42932, Draft17.46. The ordinary `ref<write,u8>` Copy retains the same scoped target by §§4.2, 11.2, 13.8, 17.1/17.4, 18.2/18.7–8. A local name for that Copy in an already-selected lexical loan or its already-admitted direct writer must preserve the original child, scope, and change. Neither name authorizes an additional write. No generic ref, external call, or ref result is selected here.

| Source | Intended old, current, sibling | Unchanged compiler prediction |
| --- | --- | --- |
| `direct-0.nl` | 46, 179, 233 | CHECK 0, C17 0, one Change, native 0 |
| `direct-1.nl` | 91, 0, 219 | CHECK 0, C17 0, one Change, native 0 |
| `caller-copy-0/1.nl` | same as corresponding direct source | First refusal at CHECK or C17 due to direct-binder requirement. Expected CHECK 3 most likely. |
| `formal-copy-0/1.nl` | same as corresponding direct source | First refusal at CHECK or C17 due to direct-formal requirement. Expected CHECK 3 most likely. |
| `both-copy-0/1.nl` | same as corresponding direct source | First refusal at CHECK or C17. |
| `read-only-copy.nl` | no admitted write | CHECK rejects read-only Copy in the writer argument. |
| `scope-escape.nl` | no admitted write | CHECK rejects at the loan exit or use of the ended loan package. |

The predicted Check failure is a precision boundary for the in-scope Copy sources and a semantic rejection for the two negatives. On CLI failure expect zero stdout and an existing named output byte-for-byte intact. An eventual positive must observe precisely the returned displaced byte, original field after one Change, unchanged sibling and a closed loan, for each declaration index.
