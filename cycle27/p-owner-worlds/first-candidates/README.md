# 第27回 所有者直和の先行候補

Compiler 基点は `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`。基線は同じ保存枝の `baseline/` にある。以下はこの観測で固定した私有 Compiler 候補の識別子。

| 範囲 | Commit | Tree | 実行ファイル SHA-256 |
|---|---|---|---|
| 同時保留と whole replace | `dfcf765875000346950dad134c30d3ecf0426c5f` | `c8d9eccba6798fd79139211980b7cf16da983731` | `5f953f82b217c375ec11fe23a5407a265b013f1635d4a8250e8915aa1d689399` |
| 直接 consuming match | `814708be91fd515ece890a2a943313bf0f3f2136` | `d556ef0d0a78fe97d8d7040932593fec1e1330fe` | `8dff485b1328726cf98f2b33aeafe4e4b7d861a368f71e1b36130f924aac4edb` |
| 旧06の取り出し | `71cd44c94becae2d8d181b2760cb8d7b6cc636f5` | `b2509d3e8995074643fa0252818dfc52c38944a4` | `02e190127558eb9c4e3f8222b6d818cca0a96a17f808339c003d1369f6c148f8` |
| 旧§18.1cの非実行腕 | `27ca85af6c424888c1c8405e9626b8cd9359be11` | `9e4fc74137336841ff07365ec12f5e35c5b59d2e` | `f23a8b4ec3295e95aa7af0ddce5ca02a2b7bcccc45faec0e058598c46c6bbbf2` |

直接 consuming match は同時保留・whole replace を親に含む。旧06、旧§18.1cは基点の独立差分。GCC 14.2 Release frontend で前二者、同 Debug frontend (`-O0 -g0`) で後二者を検査した。生成CはGCC14.2／Clang23.1.3、`-O0`／`-O2`、通常とASan/UBSanで実行し、確保の実バイト数、注入した失敗、解放順を照合した。nativeの観測は同時／逐次とwhole replace 184、直接match 80、旧06 48、旧§18.1c 40。直接match系と旧§18.1c単独は追跡入力それぞれ3,041/3,041。

直接match系の18組は ptr 11/18、HeapArray 17/18。規範上の両側が対象の17組は ptr 10/17、HeapArray 17/17。追跡06／10／09派生と旧§18.1cは通常CHECKと名前付きC17で0に到達。外から実行時に渡る条件付きの所有者返却と旧CHECK/C17差はこの時点で未達。公開助言の05、06、17は ptr 側の実出力がいずれも1バイトと確認した。最初の試走で HeapArray 側の4バイトを使ったオラクルを、ptrの固定型宣言に照らして訂正した。

旧§18.1cの非実行腕は宣言の型と責務のためにだけ、親から隔離した定義世界で検査した。非実行腕の領域と退出はC17の実行世界へ渡らない。対応する既知の空variantと、もとの実貸出しが保持するownerを区別した。型違いと領域を解放しない腕は対象診断で拒否し、名前付き出力を保全した。

`observations.tar.gz` はC17・診断の個票を収録する。独立Mによる追加入力の原本は含めず、共同検証から由来する実行の集計値だけを記載した。個別の独立F、Compilerの公開・採否、公開前FullはC管理。
