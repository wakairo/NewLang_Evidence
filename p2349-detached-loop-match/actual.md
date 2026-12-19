## P REPAIR ACTUAL · #2351 の二つの CHECK 停止を分離

実 main `a8ea3f70f108ccea3bf71bfd73c75f541f0b086a`（tree `be1143bc41ec3fbdbc01ad4d789fa6342e70324f`）と CURRENT_SPEC の Pank Minus 0.7、Draft #2351 `f91e3859c5237c650b3db5c7393f1b6ac5b7fafd`（tree `e0b65277263124c31658f82dfa89c1d8a2420612`、旧 synthetic `4008f0c4355cb19716e15a56572cfd6b08c3be91`、Required run `50491114580`）を照合し、旧 compiler と原証拠を保全しました。

C の差し戻し・補記・補正、F の公開 FAST/FINAL を個別 GET。編集前に局所 Array の束縛だけで止まる入口と、共有済みの意味条件で残る通常 match の入口を自作対照で比較します。局所 Array は実測とコードで依存を確認し、独立なら別の既存不足として残します。案Aは P 本体と別に取り掛かりました。独立 R の原本・oracle・raw は独立 R で保持します。

[C 差し戻し](https://github.com/wakairo/NewLang_Compiler/issues/2349#issuecomment-7867625816) · [C 補記](https://github.com/wakairo/NewLang_Compiler/issues/2349#issuecomment-7867650849) · [C 補正](https://github.com/wakairo/NewLang_Compiler/issues/2349#issuecomment-7867685427) · [F FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2345#issuecomment-7867691601)
