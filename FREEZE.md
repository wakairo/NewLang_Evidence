# 第24回 #2634 Track F 独立対照

対象は `7a11122e321a6ed8373ad5b79b982cbb5d1f960c`／tree `861bccd6e8197e08a99f7b7752fb24f8f2f7790d`。基線は `a7d6f11abb83f458a0806242932b3217d4a47478`。Pank Minus 0.7＋errata §16.3.7、§18.1a、§§27.3・27.5–9・34.9。普通のCHECKとC17、GCC O0/O2でのassertと実割付・解放を照合する。negativeは拒否地点と既存／未作成の出力保全を検査する。候補での実行前に固定する。

実rootはフィールド順を変えたKind、Copy引数二つに挟まれた実owner、二つのContinue、BreakとReturn、確保失敗の三位置を照合する。rawは別置の割付を二つのBreakが更新する場合と、片方だけが初期化しない場合を対比する。別元、捕捉したaffine availability、次周のCopy、Returnの未処理、通常fall-throughを別に切り分ける。

[第24回ループRELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8182756835)
