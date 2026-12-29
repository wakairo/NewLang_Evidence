# 第23回 C · 追跡CLI回帰の登録

#2630 の修正版 `0c37dfa9` で、CIの「Check GCC examples and compare all tracked .nl files once per compiler」が `ValueError: review .nl inventory change` を出した。 `tests/p2557/owner-continue` の8本が台帳に無く、同じrunのCTestはGCC 940/940、ASan a1 93/93だった。 [GCCの初回ログ](https://github.com/wakairo/NewLang_Compiler/actions/runs/52465752870/job/162305219846) · [ASan a1の初回ログ](https://github.com/wakairo/NewLang_Compiler/actions/runs/52465752870/job/162305219844)

`94e8be91308d6ed5e53081be3d53783b27ec96e5` で台帳8行だけを追加。コンパイラおよびテストソースは `0c37dfa9` から同一。GCC14 Release frontend-only の通常CLIを使い、`python3 ci/minimum/corpus.py NEWLANGC` で追跡全3,017件の終了状態・先頭診断を照合した。 [Fの最新対象](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8177310635)
