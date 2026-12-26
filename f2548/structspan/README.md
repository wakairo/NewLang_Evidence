# structの範囲を入口で受ける文案（#2546 issuecomment-8092260418）の審査（Track F）

- `detect.py`：無名の共用体と、終わりの大きさの無い配列を、Cコンパイラの警告をerrorにして止められるか。GCC 14.2 と Clang 18.1。
- `tu.h`、`entry.c`、`client.c`：生成物と使う側で、`#ifdef` により `struct` の大きさが違うと、範囲の外へ書く。`gcc -DLINKS -c entry.c`、`gcc -c client.c` をつないで ASan で動かす。`-DGUARD=20` は、生成するヘッダに照合を置いた形。
- `same_today.nl`、`same_today.c`：今の `span<write,usize>` でも、番地を数として渡せば二重に解放する。
