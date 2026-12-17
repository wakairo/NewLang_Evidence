## R 補助対照 — 観測前の固定

元の独立 Track R が初回実測と FINAL の後に設計した対照です。元 FIRST の01は字句貸出、02は C17 発行で止まり、正例の契約モード比較は未到達でした。補助対照は 2026-12-17T06:39:09Z に別領域で固定しました。対象は同じ修復 HEAD `9d48de463a7220e63347696bc581576e067d7063`、tree `b284c574de1bd59f342551b5867f8b91126eb3ac`、コンパイラ SHA-256 `f4d47f17c58cb5f0639f8fdf53211d3219c3edcb135aad015fd44aa92db28589`。元の45分枠と同じ構成を使用します。補助対照の実行件数はこの時点で0です。 [補助対照 RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797469897) · [固定 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7796279472) · [元の FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797502347)

### 補助原本

#### 01-scalar-div.nl

```newlang
fn ratio(requested: u8) -> u8 {
    let denominator = if (requested == u8(0)) {
        u8(7)
    } else {
        requested
    };
    assert(denominator != u8(0));
    let actual = denominator;
    u8(97) / actual
}

fn main() -> unit {
    let zero = ratio(u8(0));
    assert(zero == u8(13));
    let five = ratio(u8(5));
    assert(five == u8(19));
    let eleven = ratio(u8(11));
    assert(eleven == u8(8));
    unit
}
```

#### 02-scalar-add-sub.nl

```newlang
fn shift_count(route: u8) -> u8 {
    let value = if (route == u8(0)) {
        u8(13)
    } else {
        u8(246)
    };
    assert(value <= u8(246));
    let raised = value + u8(9);
    assert(raised >= u8(22));
    let actual = raised;
    actual - u8(22)
}

fn main() -> unit {
    let low = shift_count(u8(0));
    assert(low == u8(0));
    let high = shift_count(u8(1));
    assert(high == u8(233));
    unit
}
```

#### 03-scalar-other.nl

```newlang
fn ratio(requested: u8) -> u8 {
    let denominator = if (requested == u8(0)) {
        u8(7)
    } else {
        requested
    };
    assert(denominator != u8(0));
    let actual = requested;
    u8(97) / actual
}

fn main() -> unit {
    let zero = ratio(u8(0));
    assert(zero == u8(13));
    let five = ratio(u8(5));
    assert(five == u8(19));
    let eleven = ratio(u8(11));
    assert(eleven == u8(8));
    unit
}
```

### ORACLE.md — 補助対照の期待

同じ独立 Track R が元の初回実測・FINAL の後に、凍結仕様から設計した補助対照。元の FIRST の原本と未到達判定を参照先として保全する。通常の `fn main() -> unit` と単一の `u8 -> u8` helper を各 unit に置く。

| 原本 | 前提と期待 |
| --- | --- |
| `01-scalar-div.nl` | 全 `requested` を、0なら7、それ以外ならその値にして `denominator` とする。従って `denominator != 0` は全呼出しで真。同じ評価済み値を `actual` に Copy して `floor(97/actual)` を返す。入力0・5・11で13・19・8。 |
| `02-scalar-add-sub.nl` | 全 `route` で `value` は13か246。 `value ≤ 246` により +9 は22か255。 `raised ≥ 22` を同じ評価済み値の Copy に移して −22。入力0・1で0・233。両契約は全呼出しで真。 |
| `03-scalar-other.nl` | 01 の `actual` の初期化だけを `requested` に替えた静的負対照。入力0では `denominator=7` で契約は真、除数 `actual=0` は別値。CHECK・C17 発行を拒否し、成果物 stdout は0 bytes と予測する。native は対象外。 |

01・02 は既定 check、明示 check、明示 assume のすべてで、CHECK と C17 発行、strict O0/O2 の元 unit と観測 C のビルド、正常実行を予測する。既定と明示 check の観測値は同じ。check の生成 C には helper 由来の契約評価・失敗経路が01で1件、02で2件現れ、assume では省略されると予測する。凍結仕様は真の前提の等価な最適化を許し、assume の検査省略を必須にはしない。生成コードの形と規範上の正しさを区別する。分岐から別途同じ事実を証明する解析も許されるため、この対照だけで assertion が唯一の証明だったとは判断しない。

[§§5.2・5.4](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L1052-L1149) · [§§8.1・8.4](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L1281-L1344) · [§20.4](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L4855-L4863) · [§34.1](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L8141-L8147) · [§34.7](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L8238-L8252) · [§34.12](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L8282-L8288)

### OBSERVATION.md — 補助対照の観測方法

元の LLVM 無効 Release 済み `newlangc` を SHA-256 で照合して共用する。元の45分枠は 2026-12-17 06:30:20–07:15:20 UTC。各原本について、通常 CLI の契約オプション省略・`--contracts=check`・`--contracts=assume` の順に、通常 CHECK と stdout への C17 発行を別々に実行し、終了状態、stdout、stderr の実バイト列を記録する。03 は静的観測までとする。

01・02 で発行に成功した場合、最初の stdout の C17 bytes を保全し、一切修正せず GCC の `-std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror` で O0 と O2 をビルドして、元の unit entry を各1回実行する。元 entry の期待は終了値0、stdout・stderr 各0 bytes。原 C17 を比較し、helper に属する assertion の条件と診断・trap 分岐を、unit entry の assertion と分けて記録する。

明示 assume でも算術値を観測できるよう、別ファイルの `PROBE.c.in` を使う。原 C17 を変更せず include し、観測用翻訳単位内だけ元の C `main` を別名にする。 `@ORIGINAL@` は保全した原 C17 への相対パスに置換する。 `@HELPER@` は、原 C17 の定義に現れる唯一の static な `uint8_t`（又は `unsigned char`）を一つ受け同型を返す関数の C 識別子に置換する。普通の unit entry がその helper を呼ぶことも生成 C 上で照合する。対応が一意に確認できない場合は観測用実行を未実行と記録する。各派生 C の bytes／SHA-256 を原 C17 と別に記録する。

観測用翻訳単位も同じ strict C17 O0/O2 でビルドし、各実行へ普通の C の argv から入力を渡す。01 は入力0・5・11で stdout がそれぞれ `13\n`、`19\n`、`8\n`。02 は入力0・1で `0\n`、`233\n`。各実行は終了値0・stderr 0 bytes。元 entry と観測用 native は各コマンド10秒で打ち切る。静的・発行・strict ビルドで止まる場合は観測できた層と後続の未実行を分ける。元 FIRST の負例・偽の契約は再実行しない。

#### PROBE.c.in

```c
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define main r2303_original_main
#include "@ORIGINAL@"
#undef main

int main(int argc, char **argv)
{
    if (argc != 2) {
        return 2;
    }
    char *end;
    unsigned long input = strtoul(argv[1], &end, 10);
    if (end == argv[1] || *end != '\0' || input > 255UL) {
        return 2;
    }
    unsigned int result = (unsigned int)@HELPER@((uint8_t)input);
    if (printf("%u\n", result) < 0) {
        return 3;
    }
    return 0;
}
```

### 公開ファイル一覧

```text
425	e7427e4f89ba2f39d2217834ee79c4fae116b27ee79055b01456ff0df9cca9e2	01-scalar-div.nl
418	a230850bf150436dae791863f013d48ab608d784eda87fd2b7dbd7dd2fb03e00	02-scalar-add-sub.nl
423	eac6955a1fb2a70a2b2abb8e806cf5e358d6afa1e77b4dacf6e29e34aca9d38c	03-scalar-other.nl
2781	73e71ec0ee1b5cb3cbbd40a452b25d805cfe035d5fc06160a3e2896430028afb	ORACLE.md
2164	7dd7fea1f8c8e8e491411617dc9d46c5338611f71026b80cf60694f5476fd46c	OBSERVATION.md
503	32d68c300658195c7483910046ada9ce9d01e6fa9a2b138d0b0e19618fff2224	PROBE.c.in
```

一覧は bytes、SHA-256、ファイル名の順で、区切りはタブです。原本は UTF-8、改行は LF、末尾に LF が1つあります。
