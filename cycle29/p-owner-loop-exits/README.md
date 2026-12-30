# 第29回 Track P　所有中身を持つ直和のMATCHとループ退出

公開h06（Return／Continue）とh17（Break／Continue）は、m1修復版も両入口で `CUSTODY-MATCH-CONTINUATION`。後続候補は `c35dbc9cb741cd3676987991e98ae2c247879393`（tree `90155ab0ac3ee22c8a38624ccb7b3f98986794b8`、親 `654214f6d691bfb984c4766334d7213289b2ca25`）。 [指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8215553853) · [公開原本](https://github.com/wakairo/NewLang_Evidence/tree/75054a6e84854054a91eb7cb97f6f9033a369ffb/advisor-probes/compiler-0a4864c9/held-out/own)

通常CHECKが端の場所を捨てるときは、その範囲に生きたplaceがない。投影した実退出stateは投影前のplaceの範囲を保持する。元のpackage・Domain・allocation・backingの終了を照合し、rootが消えた場合は、この投影の終了済みplaceに当たることも要求する。C17では、既存の実退出投影の照合で所有MATCHの実腕を越え、現在の認証済みループへ戻る。整数に関する事実の利用範囲は既存のまま。

元の2本は両入口で成功。成功時3回の確保・終了、1回目・2回目・3回目の確保失敗を機械的に照合した。成功腕の所有者終了を一つずつ除くと、両入口で `P5-SCOPE-OBLIGATION`、既存出力を保全。再現は `python3 replay.py NEWLANGC COMPILER/tests/p2507/trace.c /usr/bin/gcc-14`。Clang同梱の23.1.3でも測定し、`--sanitize` でASan＋UBSanを有効にする。通常のholdingスイートへこの正負対照を登録した。
