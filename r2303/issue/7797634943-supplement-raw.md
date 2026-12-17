## R 補助対照 RAW — `9d48de4`

元の独立 Track R が FIRST の初回実測・FINAL 後に設計した補助対照の記録です。固定 HEAD `9d48de463a7220e63347696bc581576e067d7063`、コンパイラ SHA-256 `f4d47f17c58cb5f0639f8fdf53211d3219c3edcb135aad015fd44aa92db28589`。元の LLVM 無効 Release と45分枠を共用し、補助測定84コマンドを各1回実行しました。最終観測は 2026-12-17T06:40:40.061696+00:00 です。 [観測前の補助対照固定](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797578801) · [元の FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797502347)

発行の原 C17 と、保全した原 C17 を include する観測用派生 C を別ファイルで示します。既定 check と明示 check の原 C17 は各正例で同一 bytes です。03 は CHECK・C17 発行要求の静的拒否までを観測し、strict C17、元 entry、観測用 native は未実行です。元 FIRST の偽の契約は再実行していません。隔離領域に補助原ファイル463点を保存しました。

### 公開ファイル一覧

```text
1488	7a3a0167584a5d0a5e80555993c88d00b7410a7e904df8f6380f33c44909f9cc	00-run.txt
1748	cb68fa849a6fe06cc5d30e0f605b2aba4523f26e145ff128770ec36f0d433098	01-assume-emit-stdout.stdout.txt
541	c177ee6001164d506970d7941e95fb3afd4a2a6b3d25bdbc9c4baeecfbf2b986	01-assume-observer.c.txt
540	37f2abe67a7695e45f53c61b10dcf5535eaf4e6610c070346cffa9e38900179a	01-check-observer.c.txt
2856	cbd687a65ced87fde2fe432b2afc0c0be4b9873b993d23e03dea4170f63213a6	01-default-emit-stdout.stdout.txt
542	0c1a4a379b79750c9e8dc23bcd3c0ba9c731912f1a09167875196cf5d72b2c46	01-default-observer.c.txt
3	1a252402972f6057fa53cc172b52b9ffca698e18311facd0f3b06ecaaef79e17	01-default-probe-native-O0-0.stdout.txt
2	aa67a169b0bba217aa0aa88a65346920c84c42447c36ba5f7ea65f422c1fe5d8	01-default-probe-native-O0-11.stdout.txt
3	a9742eb8ee320e006666aef25ae9aeed948247f3125c9cafa7cf97b7e7467dd5	01-default-probe-native-O0-5.stdout.txt
14116	e5414bf0ea2dd5b8f8fa7bb3265f1b14fbf116575f54ad5cef29b7d10be8bb21	01-execution.txt
1670	3bbfa083f08cb9a78fe7877862178da0ee117cf295b40790288df35fb4d1084c	02-assume-emit-stdout.stdout.txt
541	282c093ad685cced0790fd94d64c90fe9f080f1ba96617a78941a19c618a359b	02-assume-observer.c.txt
540	3d99e62a8c81e2b3991e83f3d68633cc64f2118138e0c2c71475b49ae487303b	02-check-observer.c.txt
2801	dacb3a5dd35a79342e4ef8b5a2a384e5fc1626c5e2fc6e6cb12f6e0867158fb3	02-default-emit-stdout.stdout.txt
542	c8830d687f39483d790fa75c778845880414469565f5f2e302d13ad6a9c21486	02-default-observer.c.txt
2	9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa	02-default-probe-native-O0-0.stdout.txt
4	5f8064636753265c7f1b1ee075df77e1ae9bce7e94831de583784a0c13eb902f	02-default-probe-native-O0-1.stdout.txt
12346	bf1d5e3ca84af67e0de1c086abe78c6aa61e94e56bd25aedecad92914e9512e8	02-execution.txt
105	20e46950958f5f206a85da8e77180836dbad2cd5c00c0777c8339b2979478e01	03-default-check.stderr.txt
2495	147e51d9c1daecea05cd473d591e81f10a71a29630ef20c529bda35e95dcaad7	03-execution.txt
155	d1554e271493920b32de88881089298e75d1fd5820055fcfc0b9e5f3fb9f644f	04-publication-review.txt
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
compiler	f4d47f17c58cb5f0639f8fdf53211d3219c3edcb135aad015fd44aa92db28589
start	2026-12-17T06:30:20+00:00
deadline	2026-12-17T07:15:20+00:00
configuration	same LLVM-disabled Release newlangc, no rebuild
observed-last-utc	2026-12-17T06:40:40.061696+00:00
original-window-seconds-used	620.062
measurement-commands	84
raw-files	463
bytes	sha256	file
54038	f9750d90b60157fa583b7ac5adfe6703ac045bdc3e293ac9dc237198df2c492f	SUPPLEMENT-RAW-FILE-LIST.txt
8526	bd80b2753690a7c73663fd2961862bd8c63619513fbd69585bf3a534c8155063	SUPPLEMENT-FIRST.md
509	9eab8af00a63aacbf6f55c69f1c5934af4f345eb25db25bd69e61bf79a797abd	FILE-LIST.txt
7251	aaaad42c73cd30347e0910ae6e745719e2504237042ccb29f3bf98a7f4832ea1	measure.py
425	e7427e4f89ba2f39d2217834ee79c4fae116b27ee79055b01456ff0df9cca9e2	01-scalar-div.nl
418	a230850bf150436dae791863f013d48ab608d784eda87fd2b7dbd7dd2fb03e00	02-scalar-add-sub.nl
423	eac6955a1fb2a70a2b2abb8e806cf5e358d6afa1e77b4dacf6e29e34aca9d38c	03-scalar-other.nl
2781	73e71ec0ee1b5cb3cbbd40a452b25d805cfe035d5fc06160a3e2896430028afb	ORACLE.md
2164	7dd7fea1f8c8e8e491411617dc9d46c5338611f71026b80cf60694f5476fd46c	OBSERVATION.md
503	32d68c300658195c7483910046ada9ce9d01e6fa9a2b138d0b0e19618fff2224	PROBE.c.in
```

#### 01-assume-emit-stdout.stdout.txt

```text
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdlib.h>
static uint8_t nl_fn_11(const uint8_t nl_local_1);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    const uint8_t nl_int_4_0 = nl_local_1;
    const uint8_t nl_int_4_1 = 0;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
    uint8_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = 7;
    } else {
        nl_if_value_1_5 = nl_local_1;
    }
    const uint8_t nl_local_2 = nl_if_value_1_5;
    (void)nl_local_2;
    const uint8_t nl_local_3 = nl_local_2;
    (void)nl_local_3;
    const uint8_t nl_int_18_0 = 97;
    const uint8_t nl_int_18_1 = nl_local_3;
    const _Bool nl_division_invalid_18 = nl_int_18_1 == 0;
    const uint8_t nl_binary_18 = nl_division_invalid_18 ? (abort(), 0) : (uint8_t)((uintmax_t)nl_int_18_0 / (uintmax_t)(nl_division_invalid_18 ? 1 : nl_int_18_1));
    return nl_binary_18;
}

static void nl_fn_10(void)
{
    const uint8_t nl_actual_2_0 = 0;
    const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const uint8_t nl_local_4 = nl_call_2;
    (void)nl_local_4;
    const uint8_t nl_actual_11_0 = 5;
    const uint8_t nl_call_11 = nl_fn_11(nl_actual_11_0);
    const uint8_t nl_local_8 = nl_call_11;
    (void)nl_local_8;
    const uint8_t nl_actual_20_0 = 11;
    const uint8_t nl_call_20 = nl_fn_11(nl_actual_20_0);
    const uint8_t nl_local_12 = nl_call_20;
    (void)nl_local_12;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
```

#### 01-assume-observer.c.txt

```text
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define main r2303_original_main
#include "../private-evidence/01-assume/emit-stdout.stdout"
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
    unsigned int result = (unsigned int)nl_fn_11((uint8_t)input);
    if (printf("%u\n", result) < 0) {
        return 3;
    }
    return 0;
}
```

#### 01-check-observer.c.txt

```text
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define main r2303_original_main
#include "../private-evidence/01-check/emit-stdout.stdout"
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
    unsigned int result = (unsigned int)nl_fn_11((uint8_t)input);
    if (printf("%u\n", result) < 0) {
        return 3;
    }
    return 0;
}
```

#### 01-default-emit-stdout.stdout.txt

```text
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static uint8_t nl_fn_11(const uint8_t nl_local_1);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    const uint8_t nl_int_4_0 = nl_local_1;
    const uint8_t nl_int_4_1 = 0;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
    uint8_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = 7;
    } else {
        nl_if_value_1_5 = nl_local_1;
    }
    const uint8_t nl_local_2 = nl_if_value_1_5;
    (void)nl_local_2;
    const uint8_t nl_int_10_0 = nl_local_2;
    const uint8_t nl_int_10_1 = 0;
    const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 != (uintmax_t)nl_int_10_1);
    if (!(nl_binary_10)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_local_3 = nl_local_2;
    (void)nl_local_3;
    const uint8_t nl_int_18_0 = 97;
    const uint8_t nl_int_18_1 = nl_local_3;
    const _Bool nl_division_invalid_18 = nl_int_18_1 == 0;
    const uint8_t nl_binary_18 = nl_division_invalid_18 ? (abort(), 0) : (uint8_t)((uintmax_t)nl_int_18_0 / (uintmax_t)(nl_division_invalid_18 ? 1 : nl_int_18_1));
    return nl_binary_18;
}

static void nl_fn_10(void)
{
    const uint8_t nl_actual_2_0 = 0;
    const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const uint8_t nl_local_4 = nl_call_2;
    (void)nl_local_4;
    const uint8_t nl_int_8_0 = nl_local_4;
    const uint8_t nl_int_8_1 = 13;
    const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 == (uintmax_t)nl_int_8_1);
    if (!(nl_binary_8)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_actual_11_0 = 5;
    const uint8_t nl_call_11 = nl_fn_11(nl_actual_11_0);
    const uint8_t nl_local_8 = nl_call_11;
    (void)nl_local_8;
    const uint8_t nl_int_17_0 = nl_local_8;
    const uint8_t nl_int_17_1 = 19;
    const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 == (uintmax_t)nl_int_17_1);
    if (!(nl_binary_17)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_actual_20_0 = 11;
    const uint8_t nl_call_20 = nl_fn_11(nl_actual_20_0);
    const uint8_t nl_local_12 = nl_call_20;
    (void)nl_local_12;
    const uint8_t nl_int_26_0 = nl_local_12;
    const uint8_t nl_int_26_1 = 8;
    const _Bool nl_binary_26 = (_Bool)((uintmax_t)nl_int_26_0 == (uintmax_t)nl_int_26_1);
    if (!(nl_binary_26)) {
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

#### 01-default-observer.c.txt

```text
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define main r2303_original_main
#include "../private-evidence/01-default/emit-stdout.stdout"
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
    unsigned int result = (unsigned int)nl_fn_11((uint8_t)input);
    if (printf("%u\n", result) < 0) {
        return 3;
    }
    return 0;
}
```

#### 01-default-probe-native-O0-0.stdout.txt

```text
13
```

#### 01-default-probe-native-O0-11.stdout.txt

```text
8
```

#### 01-default-probe-native-O0-5.stdout.txt

```text
19
```

#### 01-execution.txt

```text
mode	default
stage	utc-start	status	stdout-bytes	stdout-sha256	stderr-bytes	stderr-sha256	command	stdout-file	stderr-file
check	2026-12-17T06:40:38.910867+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --check first/01-scalar-div.nl		
emit-stdout	2026-12-17T06:40:38.915601+00:00	0	2856	cbd687a65ced87fde2fe432b2afc0c0be4b9873b993d23e03dea4170f63213a6	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc first/01-scalar-div.nl	01-default-emit-stdout.stdout.txt	
original-build-O0	2026-12-17T06:40:38.924272+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O0 -x c private-evidence/01-default/emit-stdout.stdout -o private-evidence/01-default/original-O0		
original-native-O0	2026-12-17T06:40:38.972245+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-default/original-O0		
probe-build-O0	2026-12-17T06:40:38.975152+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O0 observers/01-default.c -o private-evidence/01-default/probe-O0		
probe-native-O0-0	2026-12-17T06:40:39.030551+00:00	0	3	1a252402972f6057fa53cc172b52b9ffca698e18311facd0f3b06ecaaef79e17	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-default/probe-O0 0	01-default-probe-native-O0-0.stdout.txt	
probe-native-O0-5	2026-12-17T06:40:39.033832+00:00	0	3	a9742eb8ee320e006666aef25ae9aeed948247f3125c9cafa7cf97b7e7467dd5	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-default/probe-O0 5	01-default-probe-native-O0-5.stdout.txt	
probe-native-O0-11	2026-12-17T06:40:39.036673+00:00	0	2	aa67a169b0bba217aa0aa88a65346920c84c42447c36ba5f7ea65f422c1fe5d8	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-default/probe-O0 11	01-default-probe-native-O0-11.stdout.txt	
original-build-O2	2026-12-17T06:40:39.039718+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O2 -x c private-evidence/01-default/emit-stdout.stdout -o private-evidence/01-default/original-O2		
original-native-O2	2026-12-17T06:40:39.075930+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-default/original-O2		
probe-build-O2	2026-12-17T06:40:39.078665+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O2 observers/01-default.c -o private-evidence/01-default/probe-O2		
probe-native-O2-0	2026-12-17T06:40:39.129346+00:00	0	3	1a252402972f6057fa53cc172b52b9ffca698e18311facd0f3b06ecaaef79e17	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-default/probe-O2 0	01-default-probe-native-O0-0.stdout.txt	
probe-native-O2-5	2026-12-17T06:40:39.132259+00:00	0	3	a9742eb8ee320e006666aef25ae9aeed948247f3125c9cafa7cf97b7e7467dd5	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-default/probe-O2 5	01-default-probe-native-O0-5.stdout.txt	
probe-native-O2-11	2026-12-17T06:40:39.135134+00:00	0	2	aa67a169b0bba217aa0aa88a65346920c84c42447c36ba5f7ea65f422c1fe5d8	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-default/probe-O2 11	01-default-probe-native-O0-11.stdout.txt	
helper	nl_fn_11
helper assertion branches	1
unit entry assertion branches	3
derived C	542	0c1a4a379b79750c9e8dc23bcd3c0ba9c731912f1a09167875196cf5d72b2c46	01-default-observer.c.txt
mode	check
stage	utc-start	status	stdout-bytes	stdout-sha256	stderr-bytes	stderr-sha256	command	stdout-file	stderr-file
check	2026-12-17T06:40:39.138386+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --contracts=check --check first/01-scalar-div.nl		
emit-stdout	2026-12-17T06:40:39.142241+00:00	0	2856	cbd687a65ced87fde2fe432b2afc0c0be4b9873b993d23e03dea4170f63213a6	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --contracts=check first/01-scalar-div.nl	01-default-emit-stdout.stdout.txt	
original-build-O0	2026-12-17T06:40:39.147406+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O0 -x c private-evidence/01-check/emit-stdout.stdout -o private-evidence/01-check/original-O0		
original-native-O0	2026-12-17T06:40:39.192215+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-check/original-O0		
probe-build-O0	2026-12-17T06:40:39.195014+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O0 observers/01-check.c -o private-evidence/01-check/probe-O0		
probe-native-O0-0	2026-12-17T06:40:39.232226+00:00	0	3	1a252402972f6057fa53cc172b52b9ffca698e18311facd0f3b06ecaaef79e17	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-check/probe-O0 0	01-default-probe-native-O0-0.stdout.txt	
probe-native-O0-5	2026-12-17T06:40:39.234999+00:00	0	3	a9742eb8ee320e006666aef25ae9aeed948247f3125c9cafa7cf97b7e7467dd5	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-check/probe-O0 5	01-default-probe-native-O0-5.stdout.txt	
probe-native-O0-11	2026-12-17T06:40:39.237868+00:00	0	2	aa67a169b0bba217aa0aa88a65346920c84c42447c36ba5f7ea65f422c1fe5d8	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-check/probe-O0 11	01-default-probe-native-O0-11.stdout.txt	
original-build-O2	2026-12-17T06:40:39.240579+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O2 -x c private-evidence/01-check/emit-stdout.stdout -o private-evidence/01-check/original-O2		
original-native-O2	2026-12-17T06:40:39.286521+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-check/original-O2		
probe-build-O2	2026-12-17T06:40:39.289443+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O2 observers/01-check.c -o private-evidence/01-check/probe-O2		
probe-native-O2-0	2026-12-17T06:40:39.330788+00:00	0	3	1a252402972f6057fa53cc172b52b9ffca698e18311facd0f3b06ecaaef79e17	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-check/probe-O2 0	01-default-probe-native-O0-0.stdout.txt	
probe-native-O2-5	2026-12-17T06:40:39.333709+00:00	0	3	a9742eb8ee320e006666aef25ae9aeed948247f3125c9cafa7cf97b7e7467dd5	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-check/probe-O2 5	01-default-probe-native-O0-5.stdout.txt	
probe-native-O2-11	2026-12-17T06:40:39.336595+00:00	0	2	aa67a169b0bba217aa0aa88a65346920c84c42447c36ba5f7ea65f422c1fe5d8	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-check/probe-O2 11	01-default-probe-native-O0-11.stdout.txt	
helper	nl_fn_11
helper assertion branches	1
unit entry assertion branches	3
derived C	540	37f2abe67a7695e45f53c61b10dcf5535eaf4e6610c070346cffa9e38900179a	01-check-observer.c.txt
mode	assume
stage	utc-start	status	stdout-bytes	stdout-sha256	stderr-bytes	stderr-sha256	command	stdout-file	stderr-file
check	2026-12-17T06:40:39.340222+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --contracts=assume --check first/01-scalar-div.nl		
emit-stdout	2026-12-17T06:40:39.344304+00:00	0	1748	cb68fa849a6fe06cc5d30e0f605b2aba4523f26e145ff128770ec36f0d433098	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --contracts=assume first/01-scalar-div.nl	01-assume-emit-stdout.stdout.txt	
original-build-O0	2026-12-17T06:40:39.349257+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O0 -x c private-evidence/01-assume/emit-stdout.stdout -o private-evidence/01-assume/original-O0		
original-native-O0	2026-12-17T06:40:39.384507+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-assume/original-O0		
probe-build-O0	2026-12-17T06:40:39.387795+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O0 observers/01-assume.c -o private-evidence/01-assume/probe-O0		
probe-native-O0-0	2026-12-17T06:40:39.424034+00:00	0	3	1a252402972f6057fa53cc172b52b9ffca698e18311facd0f3b06ecaaef79e17	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-assume/probe-O0 0	01-default-probe-native-O0-0.stdout.txt	
probe-native-O0-5	2026-12-17T06:40:39.427517+00:00	0	3	a9742eb8ee320e006666aef25ae9aeed948247f3125c9cafa7cf97b7e7467dd5	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-assume/probe-O0 5	01-default-probe-native-O0-5.stdout.txt	
probe-native-O0-11	2026-12-17T06:40:39.430368+00:00	0	2	aa67a169b0bba217aa0aa88a65346920c84c42447c36ba5f7ea65f422c1fe5d8	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-assume/probe-O0 11	01-default-probe-native-O0-11.stdout.txt	
original-build-O2	2026-12-17T06:40:39.432995+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O2 -x c private-evidence/01-assume/emit-stdout.stdout -o private-evidence/01-assume/original-O2		
original-native-O2	2026-12-17T06:40:39.466664+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-assume/original-O2		
probe-build-O2	2026-12-17T06:40:39.470618+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O2 observers/01-assume.c -o private-evidence/01-assume/probe-O2		
probe-native-O2-0	2026-12-17T06:40:39.516238+00:00	0	3	1a252402972f6057fa53cc172b52b9ffca698e18311facd0f3b06ecaaef79e17	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-assume/probe-O2 0	01-default-probe-native-O0-0.stdout.txt	
probe-native-O2-5	2026-12-17T06:40:39.518987+00:00	0	3	a9742eb8ee320e006666aef25ae9aeed948247f3125c9cafa7cf97b7e7467dd5	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-assume/probe-O2 5	01-default-probe-native-O0-5.stdout.txt	
probe-native-O2-11	2026-12-17T06:40:39.521934+00:00	0	2	aa67a169b0bba217aa0aa88a65346920c84c42447c36ba5f7ea65f422c1fe5d8	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/01-assume/probe-O2 11	01-default-probe-native-O0-11.stdout.txt	
helper	nl_fn_11
helper assertion branches	0
unit entry assertion branches	0
derived C	541	c177ee6001164d506970d7941e95fb3afd4a2a6b3d25bdbc9c4baeecfbf2b986	01-assume-observer.c.txt
```

#### 02-assume-emit-stdout.stdout.txt

```text
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static uint8_t nl_fn_11(const uint8_t nl_local_1);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    const uint8_t nl_int_4_0 = nl_local_1;
    const uint8_t nl_int_4_1 = 0;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
    uint8_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = 13;
    } else {
        nl_if_value_1_5 = 246;
    }
    const uint8_t nl_local_2 = nl_if_value_1_5;
    (void)nl_local_2;
    const uint8_t nl_int_15_0 = nl_local_2;
    const uint8_t nl_int_15_1 = 9;
    const uint8_t nl_binary_15 = (uint8_t)((uintmax_t)nl_int_15_0 + (uintmax_t)nl_int_15_1);
    const uint8_t nl_local_3 = nl_binary_15;
    (void)nl_local_3;
    const uint8_t nl_local_4 = nl_local_3;
    (void)nl_local_4;
    const uint8_t nl_int_28_0 = nl_local_4;
    const uint8_t nl_int_28_1 = 22;
    const uint8_t nl_binary_28 = (uint8_t)((uintmax_t)nl_int_28_0 - (uintmax_t)nl_int_28_1);
    return nl_binary_28;
}

static void nl_fn_10(void)
{
    const uint8_t nl_actual_2_0 = 0;
    const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const uint8_t nl_local_5 = nl_call_2;
    (void)nl_local_5;
    const uint8_t nl_actual_11_0 = 1;
    const uint8_t nl_call_11 = nl_fn_11(nl_actual_11_0);
    const uint8_t nl_local_10 = nl_call_11;
    (void)nl_local_10;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
```

#### 02-assume-observer.c.txt

```text
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define main r2303_original_main
#include "../private-evidence/02-assume/emit-stdout.stdout"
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
    unsigned int result = (unsigned int)nl_fn_11((uint8_t)input);
    if (printf("%u\n", result) < 0) {
        return 3;
    }
    return 0;
}
```

#### 02-check-observer.c.txt

```text
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define main r2303_original_main
#include "../private-evidence/02-check/emit-stdout.stdout"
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
    unsigned int result = (unsigned int)nl_fn_11((uint8_t)input);
    if (printf("%u\n", result) < 0) {
        return 3;
    }
    return 0;
}
```

#### 02-default-emit-stdout.stdout.txt

```text
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static uint8_t nl_fn_11(const uint8_t nl_local_1);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    const uint8_t nl_int_4_0 = nl_local_1;
    const uint8_t nl_int_4_1 = 0;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
    uint8_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = 13;
    } else {
        nl_if_value_1_5 = 246;
    }
    const uint8_t nl_local_2 = nl_if_value_1_5;
    (void)nl_local_2;
    const uint8_t nl_int_10_0 = nl_local_2;
    const uint8_t nl_int_10_1 = 246;
    const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 <= (uintmax_t)nl_int_10_1);
    if (!(nl_binary_10)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_15_0 = nl_local_2;
    const uint8_t nl_int_15_1 = 9;
    const uint8_t nl_binary_15 = (uint8_t)((uintmax_t)nl_int_15_0 + (uintmax_t)nl_int_15_1);
    const uint8_t nl_local_3 = nl_binary_15;
    (void)nl_local_3;
    const uint8_t nl_int_20_0 = nl_local_3;
    const uint8_t nl_int_20_1 = 22;
    const _Bool nl_binary_20 = (_Bool)((uintmax_t)nl_int_20_0 >= (uintmax_t)nl_int_20_1);
    if (!(nl_binary_20)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_local_4 = nl_local_3;
    (void)nl_local_4;
    const uint8_t nl_int_28_0 = nl_local_4;
    const uint8_t nl_int_28_1 = 22;
    const uint8_t nl_binary_28 = (uint8_t)((uintmax_t)nl_int_28_0 - (uintmax_t)nl_int_28_1);
    return nl_binary_28;
}

static void nl_fn_10(void)
{
    const uint8_t nl_actual_2_0 = 0;
    const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const uint8_t nl_local_5 = nl_call_2;
    (void)nl_local_5;
    const uint8_t nl_int_8_0 = nl_local_5;
    const uint8_t nl_int_8_1 = 0;
    const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 == (uintmax_t)nl_int_8_1);
    if (!(nl_binary_8)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_actual_11_0 = 1;
    const uint8_t nl_call_11 = nl_fn_11(nl_actual_11_0);
    const uint8_t nl_local_10 = nl_call_11;
    (void)nl_local_10;
    const uint8_t nl_int_17_0 = nl_local_10;
    const uint8_t nl_int_17_1 = 233;
    const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 == (uintmax_t)nl_int_17_1);
    if (!(nl_binary_17)) {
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

#### 02-default-observer.c.txt

```text
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define main r2303_original_main
#include "../private-evidence/02-default/emit-stdout.stdout"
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
    unsigned int result = (unsigned int)nl_fn_11((uint8_t)input);
    if (printf("%u\n", result) < 0) {
        return 3;
    }
    return 0;
}
```

#### 02-default-probe-native-O0-0.stdout.txt

```text
0
```

#### 02-default-probe-native-O0-1.stdout.txt

```text
233
```

#### 02-execution.txt

```text
mode	default
stage	utc-start	status	stdout-bytes	stdout-sha256	stderr-bytes	stderr-sha256	command	stdout-file	stderr-file
check	2026-12-17T06:40:39.524814+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --check first/02-scalar-add-sub.nl		
emit-stdout	2026-12-17T06:40:39.528831+00:00	0	2801	dacb3a5dd35a79342e4ef8b5a2a384e5fc1626c5e2fc6e6cb12f6e0867158fb3	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc first/02-scalar-add-sub.nl	02-default-emit-stdout.stdout.txt	
original-build-O0	2026-12-17T06:40:39.533005+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O0 -x c private-evidence/02-default/emit-stdout.stdout -o private-evidence/02-default/original-O0		
original-native-O0	2026-12-17T06:40:39.568605+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-default/original-O0		
probe-build-O0	2026-12-17T06:40:39.571360+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O0 observers/02-default.c -o private-evidence/02-default/probe-O0		
probe-native-O0-0	2026-12-17T06:40:39.607805+00:00	0	2	9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-default/probe-O0 0	02-default-probe-native-O0-0.stdout.txt	
probe-native-O0-1	2026-12-17T06:40:39.610480+00:00	0	4	5f8064636753265c7f1b1ee075df77e1ae9bce7e94831de583784a0c13eb902f	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-default/probe-O0 1	02-default-probe-native-O0-1.stdout.txt	
original-build-O2	2026-12-17T06:40:39.613372+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O2 -x c private-evidence/02-default/emit-stdout.stdout -o private-evidence/02-default/original-O2		
original-native-O2	2026-12-17T06:40:39.647297+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-default/original-O2		
probe-build-O2	2026-12-17T06:40:39.649984+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O2 observers/02-default.c -o private-evidence/02-default/probe-O2		
probe-native-O2-0	2026-12-17T06:40:39.694672+00:00	0	2	9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-default/probe-O2 0	02-default-probe-native-O0-0.stdout.txt	
probe-native-O2-1	2026-12-17T06:40:39.697479+00:00	0	4	5f8064636753265c7f1b1ee075df77e1ae9bce7e94831de583784a0c13eb902f	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-default/probe-O2 1	02-default-probe-native-O0-1.stdout.txt	
helper	nl_fn_11
helper assertion branches	2
unit entry assertion branches	2
derived C	542	c8830d687f39483d790fa75c778845880414469565f5f2e302d13ad6a9c21486	02-default-observer.c.txt
mode	check
stage	utc-start	status	stdout-bytes	stdout-sha256	stderr-bytes	stderr-sha256	command	stdout-file	stderr-file
check	2026-12-17T06:40:39.700748+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --contracts=check --check first/02-scalar-add-sub.nl		
emit-stdout	2026-12-17T06:40:39.704724+00:00	0	2801	dacb3a5dd35a79342e4ef8b5a2a384e5fc1626c5e2fc6e6cb12f6e0867158fb3	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --contracts=check first/02-scalar-add-sub.nl	02-default-emit-stdout.stdout.txt	
original-build-O0	2026-12-17T06:40:39.709150+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O0 -x c private-evidence/02-check/emit-stdout.stdout -o private-evidence/02-check/original-O0		
original-native-O0	2026-12-17T06:40:39.745720+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-check/original-O0		
probe-build-O0	2026-12-17T06:40:39.748515+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O0 observers/02-check.c -o private-evidence/02-check/probe-O0		
probe-native-O0-0	2026-12-17T06:40:39.786262+00:00	0	2	9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-check/probe-O0 0	02-default-probe-native-O0-0.stdout.txt	
probe-native-O0-1	2026-12-17T06:40:39.788964+00:00	0	4	5f8064636753265c7f1b1ee075df77e1ae9bce7e94831de583784a0c13eb902f	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-check/probe-O0 1	02-default-probe-native-O0-1.stdout.txt	
original-build-O2	2026-12-17T06:40:39.791705+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O2 -x c private-evidence/02-check/emit-stdout.stdout -o private-evidence/02-check/original-O2		
original-native-O2	2026-12-17T06:40:39.825656+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-check/original-O2		
probe-build-O2	2026-12-17T06:40:39.828483+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O2 observers/02-check.c -o private-evidence/02-check/probe-O2		
probe-native-O2-0	2026-12-17T06:40:39.868140+00:00	0	2	9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-check/probe-O2 0	02-default-probe-native-O0-0.stdout.txt	
probe-native-O2-1	2026-12-17T06:40:39.870869+00:00	0	4	5f8064636753265c7f1b1ee075df77e1ae9bce7e94831de583784a0c13eb902f	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-check/probe-O2 1	02-default-probe-native-O0-1.stdout.txt	
helper	nl_fn_11
helper assertion branches	2
unit entry assertion branches	2
derived C	540	3d99e62a8c81e2b3991e83f3d68633cc64f2118138e0c2c71475b49ae487303b	02-check-observer.c.txt
mode	assume
stage	utc-start	status	stdout-bytes	stdout-sha256	stderr-bytes	stderr-sha256	command	stdout-file	stderr-file
check	2026-12-17T06:40:39.873738+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --contracts=assume --check first/02-scalar-add-sub.nl		
emit-stdout	2026-12-17T06:40:39.877603+00:00	0	1670	3bbfa083f08cb9a78fe7877862178da0ee117cf295b40790288df35fb4d1084c	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --contracts=assume first/02-scalar-add-sub.nl	02-assume-emit-stdout.stdout.txt	
original-build-O0	2026-12-17T06:40:39.881789+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O0 -x c private-evidence/02-assume/emit-stdout.stdout -o private-evidence/02-assume/original-O0		
original-native-O0	2026-12-17T06:40:39.913556+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-assume/original-O0		
probe-build-O0	2026-12-17T06:40:39.916274+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O0 observers/02-assume.c -o private-evidence/02-assume/probe-O0		
probe-native-O0-0	2026-12-17T06:40:39.953180+00:00	0	2	9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-assume/probe-O0 0	02-default-probe-native-O0-0.stdout.txt	
probe-native-O0-1	2026-12-17T06:40:39.956258+00:00	0	4	5f8064636753265c7f1b1ee075df77e1ae9bce7e94831de583784a0c13eb902f	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-assume/probe-O0 1	02-default-probe-native-O0-1.stdout.txt	
original-build-O2	2026-12-17T06:40:39.959744+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O2 -x c private-evidence/02-assume/emit-stdout.stdout -o private-evidence/02-assume/original-O2		
original-native-O2	2026-12-17T06:40:39.994463+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-assume/original-O2		
probe-build-O2	2026-12-17T06:40:39.997100+00:00	0	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 30s /usr/bin/gcc -std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror -O2 observers/02-assume.c -o private-evidence/02-assume/probe-O2		
probe-native-O2-0	2026-12-17T06:40:40.036877+00:00	0	2	9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-assume/probe-O2 0	02-default-probe-native-O0-0.stdout.txt	
probe-native-O2-1	2026-12-17T06:40:40.039613+00:00	0	4	5f8064636753265c7f1b1ee075df77e1ae9bce7e94831de583784a0c13eb902f	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	timeout --kill-after=2s 10s ./private-evidence/02-assume/probe-O2 1	02-default-probe-native-O0-1.stdout.txt	
helper	nl_fn_11
helper assertion branches	0
unit entry assertion branches	0
derived C	541	282c093ad685cced0790fd94d64c90fe9f080f1ba96617a78941a19c618a359b	02-assume-observer.c.txt
```

#### 03-default-check.stderr.txt

```text
first/03-scalar-other.nl:13:16-13:28: error(semantic)[INTEGER-DIVISOR-ZERO]: the divisor must be nonzero
```

#### 03-execution.txt

```text
mode	default
stage	utc-start	status	stdout-bytes	stdout-sha256	stderr-bytes	stderr-sha256	command	stdout-file	stderr-file
check	2026-12-17T06:40:40.042398+00:00	3	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	105	20e46950958f5f206a85da8e77180836dbad2cd5c00c0777c8339b2979478e01	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --check first/03-scalar-other.nl		03-default-check.stderr.txt
emit-stdout	2026-12-17T06:40:40.045524+00:00	3	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	105	20e46950958f5f206a85da8e77180836dbad2cd5c00c0777c8339b2979478e01	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc first/03-scalar-other.nl		03-default-check.stderr.txt
not-run	strict C17, original native, and probe native
mode	check
stage	utc-start	status	stdout-bytes	stdout-sha256	stderr-bytes	stderr-sha256	command	stdout-file	stderr-file
check	2026-12-17T06:40:40.048624+00:00	3	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	105	20e46950958f5f206a85da8e77180836dbad2cd5c00c0777c8339b2979478e01	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --contracts=check --check first/03-scalar-other.nl		03-default-check.stderr.txt
emit-stdout	2026-12-17T06:40:40.051701+00:00	3	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	105	20e46950958f5f206a85da8e77180836dbad2cd5c00c0777c8339b2979478e01	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --contracts=check first/03-scalar-other.nl		03-default-check.stderr.txt
not-run	strict C17, original native, and probe native
mode	assume
stage	utc-start	status	stdout-bytes	stdout-sha256	stderr-bytes	stderr-sha256	command	stdout-file	stderr-file
check	2026-12-17T06:40:40.054764+00:00	3	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	105	20e46950958f5f206a85da8e77180836dbad2cd5c00c0777c8339b2979478e01	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --contracts=assume --check first/03-scalar-other.nl		03-default-check.stderr.txt
emit-stdout	2026-12-17T06:40:40.057944+00:00	3	0	e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855	105	20e46950958f5f206a85da8e77180836dbad2cd5c00c0777c8339b2979478e01	timeout --kill-after=2s 30s ../r2303-9d48de4.AXoSdWAO/compiler-build/newlangc --contracts=assume first/03-scalar-other.nl		03-default-check.stderr.txt
not-run	strict C17, original native, and probe native
```

#### 04-publication-review.txt

```text
Original C17 and diagnostics, derived observation C, native sample outputs, commands, exit status, and byte hashes checked. Credential-pattern matches: 0.
```
