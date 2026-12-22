# 3回目のサイクルの基線（Track C）

main `e39871c649e3e5f8b8540242664f070107b38fd9` のDebug build（frontendだけ）で、提言（NewLang_Compiler #2136 issuecomment-7944806850、#2429 issuecomment-7944779500）の観測を再現した。

- `r*`、`p*`：正例。`r*-direct`、`r1-if-assert`、`r7-index-assert` が対の左側。`n*`：拒否すべき例。`l-*`：反復の中の確保を、直接書く形とhelperに出す形。
- `results.txt`：CHECK、C17、native（O0／O2）の終了コードと最初の診断。`run.sh` で再実行できる。
- 確保が失敗する経路は実行していない。
