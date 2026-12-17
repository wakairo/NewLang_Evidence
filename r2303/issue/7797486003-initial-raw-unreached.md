## R RAW／未実行範囲 — #2305 修復 HEAD `9d48de4`

固定 HEAD `9d48de463a7220e63347696bc581576e067d7063`。通常 CHECK・発行・C17 ビルド・native の初回 27 コマンドを区別して記録しました。元の FIRST の著者と実行者は同じ独立 Track R です。 [固定 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7796279472) · [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797408023) · [最初の意味ある結果](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797431113)

| 原本 | 到達した層 | 未実行・未到達 |
| --- | --- | --- |
| 01 除算・評価順・同値 Copy | 既定 check・明示 check・明示 assume の CHECK と stdout 発行要求が、字句貸出で終了値3。 | assertion のモード差、非ゼロ除算、C17 成果物、strict C17・native は未到達。商7、置換順、最終値0は未観測。 |
| 02 加減算 | 3モードとも CHECK は終了値0。stdout 発行要求は終了値4、`V1-BACKEND-UNSUPPORTED`。 | C17 成果物、assertion 評価・trap の有無、strict C17・native、値 `0,236` は未観測。 |
| 03 別値の負例 | 3モードの CHECK・stdout 発行・既存出力への名前付き発行が終了値3。全発行の stdout は0 bytes。既存の名前付き出力は全モードで前後同一。 | 01 と同じ貸出箇所で停止。別値への fact の伝播と除数0の判定は未到達。strict C17・native は未実行。 |
| 04 偽の契約 | 既定 check の CHECK と C17 発行は終了値0。生成 C に条件評価・診断・`abort()` あり。strict O0/O2 の両ビルドは終了値0、両 native は SIGABRT。 | 明示モードの全段は対象外。assume での偽の契約は未実行。 |

03 の既存出力に置いた実バイト列は ASCII `R2303-FIRST` と LF の12 bytes。04 の O0/O2 の stdout は0 bytes、原 stderr は各26 bytes で同一です。測定記録の `exit-status -6` は subprocess が記録した SIGABRT を表します。今回の原ファイル168点を隔離領域に保全しました。以下の UTF-8 の原証拠は各モードのコマンド・終了状態・ストリーム、CLI ヘルプ、04 の生成 C、名前付き出力の実バイト列です。

### 公開ファイル一覧

```text
1837	8df990efa7069fc20ce9d4e8d18f87dcd031041009860b3d10135e47ee26c3e6	00-run.txt
137	917addcf14f2f1192023471a081fba9a4aab263146673be9b5d1e341cf447155	01-default-check-stderr.txt
2421	90fae37760b07d88cf88158b77b497a851596c20cfde798709716baf35c38645	01-execution.txt
137	2e46a530e72d4ce2cb75dcc0f2db53ee1cc027198693306c3d7dbd1a086ec403	02-default-emit-stdout-stderr.txt
2313	2b8d19b679ded48864598cbc33116c8d0bac87bb76a37b22579fab11313403c3	02-execution.txt
138	30e4ad13e15dd536e2a58b69b5103553f63e9197ad5b70c0e3f72907e43617a7	03-default-check-stderr.txt
4298	a3ebac0f469ae3ff105c9bf63e055e76f823bf948626c2e55f3db77bf442d7da	03-execution.txt
1246	254cefd03c699a605f3b2f94038d70401dccd517b11c831577275aa7862ea0a0	04-default-emit-stdout-stdout.txt
26	37d820cdf7d2bee766c89133cba58339153985a065230682f3f2dcf37a6375df	04-default-native-O0-stderr.txt
2369	6fa556494c5bc77914cebf9a13033ad89dde291ff3cf6ab9b88b6548d32cbd13	04-execution.txt
122	7c9c4ce5c162cc97d08214155461e50b4da989f4137eb58c5ad4960fe370d4fd	05-publication-review.txt
982	a72d1f9d759c59849e73749edb9a44950bec30d6faa628881bdeb019105bf949	cli-help.txt
12	138a8c345655f02c8e00276329f012b9ca890b0371d295327aacc97f6f6dd747	named-output.txt
```

### 個別テキスト証拠

#### 00-run.txt

```text
head	9d48de463a7220e63347696bc581576e067d7063
tree	b284c574de1bd59f342551b5867f8b91126eb3ac
parent	ab1a1879068a69101a65a72af6caa0da5ab58c59
base	9af43bdada4a383ad5fa2fbf8f844f91614a3e20
spec	e634cdad8b9e307252f7b80fc28ae222804b8112
blob	489b8ca8b421137c810cb86e22d5a0b9c15f660c
build	Release, NEWLANG_FRONTEND_ONLY=ON, BUILD_TESTING=OFF, target newlangc
compiler-sha256	f4d47f17c58cb5f0639f8fdf53211d3219c3edcb135aad015fd44aa92db28589
cmake	cmake version 3.31.10
gcc	gcc (Debian 14.2.0-19) 14.2.0
window-start	2026-12-17T06:30:20Z
build-start	2026-12-17T06:31:18Z
build-end	2026-12-17T06:31:44Z
last-measurement-utc	2026-12-17T06:32:41.228197+00:00
elapsed-seconds	141.228
available_bytes	27704537088
free_inodes	1978508
core-size-limit	0
measured-commands	27
raw-file-count	168
bytes	sha256	file
15659	4af7accd3fad618c37a28697c0bf7ab8d3b9cc35233f7473c584193f37d6388f	RAW-FILE-LIST.txt
3852	df8069d38ff027b0bb67074d4026e1b8e84a0189926c2fa007eca24db6765d45	measure.py
528	2540fd4ad6fe713af5f78723c60493558dcb432e035afac3d36f1eb45fbdd1dc	first-manifest.txt
841	3da545e45f628289310943194ec74a82105a5ebfa8595ea01a34374d7b61a049	toolchain-install.log
441	1a8870c4d80dd773351efcdef63fd005cde0bad17eeafc8d6c38dc1f4e096def	configure.log
3423	c851ada9f8fade5705b9e1d10cf5a8e46a509ea1f7c59947f7c944c37cc6ae95	build.log
643	1aa5e95c4868d5bf6b182961386014dd97ac24d407767918dfa3d6c2c167c136	01-div-order-copy.nl
573	bc5bd788e739bf34b0008aa39f0bc895e19b7947606b4c55945c4adeadce6d58	02-add-sub-bounds.nl
640	7e2e6c8144f094df92c9b34f06da4b2fe4d0b853986762c44a3d4d08b6158896	03-div-other-value.nl
237	3ad4ebe403ecf3a5ab4ef1f7f605f3e665ac4519e4e43e9fac9a61581c913961	04-false-check-trap.nl
4584	b9ec6d4c5cb2ef260c94d56dae2024ef0d8bb434b56c0b72941487ac026ff1fd	ORACLE.md
2477	0e064d1677e1b280ce31d9bc97712975f3fbb268c78759b57c65bfd0f8b09bc1	PREDICTIONS.md
```

#### 01-default-check-stderr.txt

```text
first/01-div-order-copy.nl:21:30-21:34: error(unsupported)[LOCAL-LOAN-PROFILE]: requires a supported current lexical root or fixed field
```

#### 01-execution.txt

```text
source	01-div-order-copy.nl
mode	default
stage	check
start-utc	2026-12-17T06:32:11.006956+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --check first/01-div-order-copy.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	137	917addcf14f2f1192023471a081fba9a4aab263146673be9b5d1e341cf447155
stderr-file	01-default-check-stderr.txt
mode	default
stage	emit-stdout
start-utc	2026-12-17T06:32:29.328464+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc first/01-div-order-copy.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	137	917addcf14f2f1192023471a081fba9a4aab263146673be9b5d1e341cf447155
stderr-file	01-default-check-stderr.txt
not-run	default	strict C17 O0/O2 and native
mode	check
stage	check
start-utc	2026-12-17T06:32:29.549329+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --contracts=check --check first/01-div-order-copy.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	137	917addcf14f2f1192023471a081fba9a4aab263146673be9b5d1e341cf447155
stderr-file	01-default-check-stderr.txt
mode	check
stage	emit-stdout
start-utc	2026-12-17T06:32:29.816556+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --contracts=check first/01-div-order-copy.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	137	917addcf14f2f1192023471a081fba9a4aab263146673be9b5d1e341cf447155
stderr-file	01-default-check-stderr.txt
not-run	check	strict C17 O0/O2 and native
mode	assume
stage	check
start-utc	2026-12-17T06:32:30.031587+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --contracts=assume --check first/01-div-order-copy.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	137	917addcf14f2f1192023471a081fba9a4aab263146673be9b5d1e341cf447155
stderr-file	01-default-check-stderr.txt
mode	assume
stage	emit-stdout
start-utc	2026-12-17T06:32:30.249842+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --contracts=assume first/01-div-order-copy.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	137	917addcf14f2f1192023471a081fba9a4aab263146673be9b5d1e341cf447155
stderr-file	01-default-check-stderr.txt
not-run	assume	strict C17 O0/O2 and native
```

#### 02-default-emit-stdout-stderr.txt

```text
error(cli)[V1-BACKEND-UNSUPPORTED]: accepted program uses a construct outside the V0/V1 Checked-C spine
note: first/02-add-sub-bounds.nl
```

#### 02-execution.txt

```text
source	02-add-sub-bounds.nl
mode	default
stage	check
start-utc	2026-12-17T06:32:30.476623+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --check first/02-add-sub-bounds.nl
exit-status	0
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
mode	default
stage	emit-stdout
start-utc	2026-12-17T06:32:30.694651+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc first/02-add-sub-bounds.nl
exit-status	4
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	137	2e46a530e72d4ce2cb75dcc0f2db53ee1cc027198693306c3d7dbd1a086ec403
stderr-file	02-default-emit-stdout-stderr.txt
not-run	default	strict C17 O0/O2 and native
mode	check
stage	check
start-utc	2026-12-17T06:32:30.926343+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --contracts=check --check first/02-add-sub-bounds.nl
exit-status	0
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
mode	check
stage	emit-stdout
start-utc	2026-12-17T06:32:31.147672+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --contracts=check first/02-add-sub-bounds.nl
exit-status	4
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	137	2e46a530e72d4ce2cb75dcc0f2db53ee1cc027198693306c3d7dbd1a086ec403
stderr-file	02-default-emit-stdout-stderr.txt
not-run	check	strict C17 O0/O2 and native
mode	assume
stage	check
start-utc	2026-12-17T06:32:31.393216+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --contracts=assume --check first/02-add-sub-bounds.nl
exit-status	0
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
mode	assume
stage	emit-stdout
start-utc	2026-12-17T06:32:31.615773+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --contracts=assume first/02-add-sub-bounds.nl
exit-status	4
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	137	2e46a530e72d4ce2cb75dcc0f2db53ee1cc027198693306c3d7dbd1a086ec403
stderr-file	02-default-emit-stdout-stderr.txt
not-run	assume	strict C17 O0/O2 and native
```

#### 03-default-check-stderr.txt

```text
first/03-div-other-value.nl:21:30-21:34: error(unsupported)[LOCAL-LOAN-PROFILE]: requires a supported current lexical root or fixed field
```

#### 03-execution.txt

```text
source	03-div-other-value.nl
mode	default
stage	check
start-utc	2026-12-17T06:32:37.950785+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --check first/03-div-other-value.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	138	30e4ad13e15dd536e2a58b69b5103553f63e9197ad5b70c0e3f72907e43617a7
stderr-file	03-default-check-stderr.txt
mode	default
stage	emit-stdout
start-utc	2026-12-17T06:32:38.187332+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc first/03-div-other-value.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	138	30e4ad13e15dd536e2a58b69b5103553f63e9197ad5b70c0e3f72907e43617a7
stderr-file	03-default-check-stderr.txt
mode	default
stage	emit-named
start-utc	2026-12-17T06:32:38.407125+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --emit-c17-to private-evidence/03-default/existing.c first/03-div-other-value.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	138	30e4ad13e15dd536e2a58b69b5103553f63e9197ad5b70c0e3f72907e43617a7
stderr-file	03-default-check-stderr.txt
named-before	12	138a8c345655f02c8e00276329f012b9ca890b0371d295327aacc97f6f6dd747	named-output.txt
named-after	12	138a8c345655f02c8e00276329f012b9ca890b0371d295327aacc97f6f6dd747	named-output.txt
not-run	default	strict C17 O0/O2 and native
mode	check
stage	check
start-utc	2026-12-17T06:32:38.627566+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --contracts=check --check first/03-div-other-value.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	138	30e4ad13e15dd536e2a58b69b5103553f63e9197ad5b70c0e3f72907e43617a7
stderr-file	03-default-check-stderr.txt
mode	check
stage	emit-stdout
start-utc	2026-12-17T06:32:38.848338+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --contracts=check first/03-div-other-value.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	138	30e4ad13e15dd536e2a58b69b5103553f63e9197ad5b70c0e3f72907e43617a7
stderr-file	03-default-check-stderr.txt
mode	check
stage	emit-named
start-utc	2026-12-17T06:32:39.069758+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --contracts=check --emit-c17-to private-evidence/03-check/existing.c first/03-div-other-value.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	138	30e4ad13e15dd536e2a58b69b5103553f63e9197ad5b70c0e3f72907e43617a7
stderr-file	03-default-check-stderr.txt
named-before	12	138a8c345655f02c8e00276329f012b9ca890b0371d295327aacc97f6f6dd747	named-output.txt
named-after	12	138a8c345655f02c8e00276329f012b9ca890b0371d295327aacc97f6f6dd747	named-output.txt
not-run	check	strict C17 O0/O2 and native
mode	assume
stage	check
start-utc	2026-12-17T06:32:39.292924+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --contracts=assume --check first/03-div-other-value.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	138	30e4ad13e15dd536e2a58b69b5103553f63e9197ad5b70c0e3f72907e43617a7
stderr-file	03-default-check-stderr.txt
mode	assume
stage	emit-stdout
start-utc	2026-12-17T06:32:39.518710+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --contracts=assume first/03-div-other-value.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	138	30e4ad13e15dd536e2a58b69b5103553f63e9197ad5b70c0e3f72907e43617a7
stderr-file	03-default-check-stderr.txt
mode	assume
stage	emit-named
start-utc	2026-12-17T06:32:39.758492+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --contracts=assume --emit-c17-to private-evidence/03-assume/existing.c first/03-div-other-value.nl
exit-status	3
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	138	30e4ad13e15dd536e2a58b69b5103553f63e9197ad5b70c0e3f72907e43617a7
stderr-file	03-default-check-stderr.txt
named-before	12	138a8c345655f02c8e00276329f012b9ca890b0371d295327aacc97f6f6dd747	named-output.txt
named-after	12	138a8c345655f02c8e00276329f012b9ca890b0371d295327aacc97f6f6dd747	named-output.txt
not-run	assume	strict C17 O0/O2 and native
```

#### 04-default-emit-stdout-stdout.txt

```text
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_11(const size_t nl_local_1);
static void nl_fn_10(void);

static size_t nl_fn_11(const size_t nl_local_1)
{
    (void)nl_local_1;
    const _Bool nl_binary_4 = nl_local_1 == ((size_t)UINTMAX_C(0));
    size_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = ((size_t)UINTMAX_C(0));
    } else {
        nl_if_value_1_5 = ((size_t)UINTMAX_C(18));
    }
    return nl_if_value_1_5;
}

static void nl_fn_10(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(0));
    const size_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const size_t nl_local_2 = nl_call_2;
    (void)nl_local_2;
    const _Bool nl_binary_8 = nl_local_2 != ((size_t)UINTMAX_C(0));
    if (!(nl_binary_8)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
```

#### 04-default-native-O0-stderr.txt

```text
NewLang: assertion failed
```

#### 04-execution.txt

```text
source	04-false-check-trap.nl
mode	default
stage	check
start-utc	2026-12-17T06:32:39.988600+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc --check first/04-false-check-trap.nl
exit-status	0
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
mode	default
stage	emit-stdout
start-utc	2026-12-17T06:32:40.248940+00:00
command	timeout --kill-after=2s 30s compiler-build/newlangc first/04-false-check-trap.nl
exit-status	0
stdout	1246	254cefd03c699a605f3b2f94038d70401dccd517b11c831577275aa7862ea0a0
stdout-file	04-default-emit-stdout-stdout.txt
stderr	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
mode	default
stage	c17-O0
start-utc	2026-12-17T06:32:40.463355+00:00
command	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O0 -x c private-evidence/04-default/emit-stdout.stdout -o private-evidence/04-default/native-O0
exit-status	0
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
mode	default
stage	native-O0
start-utc	2026-12-17T06:32:40.737924+00:00
command	timeout --kill-after=2s 10s ./private-evidence/04-default/native-O0
exit-status	-6
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	26	37d820cdf7d2bee766c89133cba58339153985a065230682f3f2dcf37a6375df
stderr-file	04-default-native-O0-stderr.txt
mode	default
stage	c17-O2
start-utc	2026-12-17T06:32:40.957977+00:00
command	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O2 -x c private-evidence/04-default/emit-stdout.stdout -o private-evidence/04-default/native-O2
exit-status	0
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
mode	default
stage	native-O2
start-utc	2026-12-17T06:32:41.225529+00:00
command	timeout --kill-after=2s 10s ./private-evidence/04-default/native-O2
exit-status	-6
stdout	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
stderr	26	37d820cdf7d2bee766c89133cba58339153985a065230682f3f2dcf37a6375df
stderr-file	04-default-native-O0-stderr.txt
not-run	check, assume	all stages (default check only)
```

#### 05-publication-review.txt

```text
Original nonempty text streams, commands, statuses, byte counts, and SHA-256 were checked. Credential-pattern matches: 0.
```

#### cli-help.txt

```text
Usage: newlangc [--version | --help | SOURCE]
       newlangc --check SOURCE
       newlangc --emit-c17-to OUTPUT SOURCE
       newlangc --experimental-c17-u8-export FUNCTION SOURCE
NewLang production compiler P0 bootstrap.
  --version  Print the deterministic compiler version.
  --help     Print this help.
  --check SOURCE  Validate source without backend emission.
  SOURCE          Emit supported checked-profile C17 to stdout.
  --contracts=check|assume
             Check assertions at runtime by default. Assume mode can
             omit them and requires the source assertions to be true.
  --emit-c17-to OUTPUT SOURCE
             Stage and replace a named C17 file (POSIX local host).
  --experimental-c17-u8-export FUNCTION SOURCE
             Experimental Copy-only u8 export with a fixed C17 header;
             not general FFI.
Only supported checked profiles emit C17; --check success does not guarantee
backend emission. LLVM remains the planned primary backend.
```

#### named-output.txt

```text
R2303-FIRST
```
