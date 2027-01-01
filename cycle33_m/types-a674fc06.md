| 中身 | 包み方 | 運び方 | 表 | --check | C | 合うか |
| --- | --- | --- | --- | --- | --- | --- |
| u8 | plain | arg | A | ok | ok |  |
| u8 | plain | ret | A | ok | ok |  |
| u8 | struct | arg | A | ok | ok |  |
| u8 | struct | ret | A | ok | ok |  |
| u8 | sum | arg | A | ok | ok |  |
| u8 | sum | ret | A | ok | ok |  |
| u8 | sum | match | A | ok | ok |  |
| u8 | Option | arg | A | ok | ok |  |
| u8 | Option | ret | A | ok | ok |  |
| u8 | Option | match | A | ok | ok |  |
| u16 | plain | arg | A | ok | ok |  |
| u16 | plain | ret | A | ok | ok |  |
| u16 | struct | arg | A | ok | ok |  |
| u16 | struct | ret | A | ok | ok |  |
| u16 | sum | arg | A | ok | ok |  |
| u16 | sum | ret | A | ok | ok |  |
| u16 | sum | match | A | ok | ok |  |
| u16 | Option | arg | A | ok | ok |  |
| u16 | Option | ret | A | ok | ok |  |
| u16 | Option | match | A | ok | ok |  |
| m8 | plain | arg | A | ok | ok |  |
| m8 | plain | ret | A | ok | ok |  |
| m8 | struct | arg | A | ok | ok |  |
| m8 | struct | ret | A | ok | ok |  |
| m8 | sum | arg | A | ok | ok |  |
| m8 | sum | ret | A | ok | ok |  |
| m8 | sum | match | A | ok | ok |  |
| m8 | Option | arg | A | ok | ok |  |
| m8 | Option | ret | A | ok | ok |  |
| m8 | Option | match | A | ok | ok |  |
| bool | plain | arg | A | ok | ok |  |
| bool | plain | ret | A | ok | ok |  |
| bool | struct | arg | A | ok | ok |  |
| bool | struct | ret | A | ok | ok |  |
| bool | sum | arg | A | ok | ok |  |
| bool | sum | ret | A | ok | ok |  |
| bool | sum | match | A | ok | ok |  |
| bool | Option | arg | A | ok | ok |  |
| bool | Option | ret | A | ok | ok |  |
| bool | Option | match | A | ok | ok |  |
| byte | plain | arg | A | ok | ok |  |
| byte | plain | ret | A | ok | ok |  |
| byte | struct | arg | A | ok | ok |  |
| byte | struct | ret | A | ok | ok |  |
| byte | sum | arg | A | ok | ok |  |
| byte | sum | ret | A | ok | ok |  |
| byte | sum | match | A | ok | ok |  |
| byte | Option | arg | A | ok | ok |  |
| byte | Option | ret | A | ok | ok |  |
| byte | Option | match | A | ok | ok |  |
| unit | plain | arg | A | ok | ok |  |
| unit | plain | ret | A | ok | ok |  |
| unit | struct | arg | A | ok | ok |  |
| unit | struct | ret | A | ok | ok |  |
| unit | sum | arg | A | ok | ok |  |
| unit | sum | ret | A | ok | ok |  |
| unit | sum | match | A | ok | ok |  |
| unit | Option | arg | A | ok | ok |  |
| unit | Option | ret | A | ok | ok |  |
| unit | Option | match | A | ok | ok |  |
| struct | plain | arg | A | ok | ok |  |
| struct | plain | ret | A | ok | ok |  |
| struct | struct | arg | A | ok | ok |  |
| struct | struct | ret | A | ok | ok |  |
| struct | sum | arg | A | ok | ok |  |
| struct | sum | ret | A | ok | ok |  |
| struct | sum | match | A | ok | ok |  |
| struct | Option | arg | A | ok | ok |  |
| struct | Option | ret | A | ok | ok |  |
| struct | Option | match | A | ok | ok |  |
| sum | plain | arg | A | ok | ok |  |
| sum | plain | ret | A | ok | ok |  |
| sum | struct | arg | D | PRODUCT-MEMBER-TYPE | - |  |
| sum | struct | ret | D | PRODUCT-MEMBER-TYPE | - |  |
| sum | sum | arg | A | ok | ok |  |
| sum | sum | ret | A | ok | ok |  |
| sum | sum | match | A | ok | ok |  |
| sum | Option | arg | A | ok | ok |  |
| sum | Option | ret | A | ok | ok |  |
| sum | Option | match | A | ok | ok |  |
| Array | plain | arg | A | ok | ok |  |
| Array | plain | ret | A | ok | ok |  |
| Array | struct | arg | D | PRODUCT-MEMBER-TYPE | - |  |
| Array | struct | ret | D | PRODUCT-MEMBER-TYPE | - |  |
| Array | sum | arg | D | SUM-PAYLOAD-PROFILE | - |  |
| Array | sum | ret | D | SUM-PAYLOAD-PROFILE | - |  |
| Array | sum | match | D | SUM-PAYLOAD-PROFILE | - |  |
| Array | Option | arg | D | OPTION-TYPE-PROFILE | - |  |
| Array | Option | ret | D | OPTION-TYPE-PROFILE | - |  |
| Array | Option | match | D | OPTION-TYPE-PROFILE | - |  |
| ptr | plain | arg | A | ok | ok |  |
| ptr | plain | ret | A | ok | ok |  |
| ptr | struct | arg | D | PRODUCT-MEMBER-TYPE | - |  |
| ptr | struct | ret | D | PRODUCT-MEMBER-TYPE | - |  |
| ptr | sum | arg | A | SUM-PAYLOAD-PROFILE | - | 違う |
| ptr | sum | ret | A | SUM-PAYLOAD-PROFILE | - | 違う |
| ptr | sum | match | A | SUM-PAYLOAD-PROFILE | - | 違う |
| ptr | Option | arg | A | REC-SELF-TARGET | - | 違う |
| ptr | Option | ret | A | REC-SELF-TARGET | - | 違う |
| ptr | Option | match | A | REC-SELF-TARGET | - | 違う |
| link struct | plain | arg | A | ok | ok |  |
| link struct | plain | ret | A | ok | ok |  |
| link struct | struct | arg | N | ok | ok |  |
| link struct | struct | ret | N | ok | ok |  |
| link struct | sum | arg | A | ok | ok |  |
| link struct | sum | ret | A | ok | ok |  |
| link struct | sum | match | A | ok | ok |  |
| link struct | Option | arg | A | ok | ok |  |
| link struct | Option | ret | A | ok | ok |  |
| link struct | Option | match | A | ok | ok |  |
| HeapArray | plain | arg | A | ok | ok |  |
| HeapArray | plain | ret | A | ok | ok |  |
| HeapArray | struct | arg | A | ok | ok |  |
| HeapArray | struct | ret | A | ok | ok |  |
| HeapArray | sum | arg | A | ok | ok |  |
| HeapArray | sum | ret | A | ok | ok |  |
| HeapArray | sum | match | A | ok | ok |  |
| HeapArray | Option | arg | A | ok | ok |  |
| HeapArray | Option | ret | A | ok | ok |  |
| HeapArray | Option | match | A | ok | ok |  |
| struct with HeapArray | plain | arg | A | ok | ok |  |
| struct with HeapArray | plain | ret | A | ok | ok |  |
| struct with HeapArray | struct | arg | N | ok | ok |  |
| struct with HeapArray | struct | ret | N | ok | ok |  |
| struct with HeapArray | sum | arg | A | ok | ok |  |
| struct with HeapArray | sum | ret | A | ok | ok |  |
| struct with HeapArray | sum | match | A | ok | ok |  |
| struct with HeapArray | Option | arg | A | ok | ok |  |
| struct with HeapArray | Option | ret | A | ok | ok |  |
| struct with HeapArray | Option | match | A | ok | ok |  |
| LifetimeDomain | plain | arg | A | ok | ok |  |
| LifetimeDomain | plain | ret | A | ok | ok |  |
| LifetimeDomain | struct | arg | A | ok | ok |  |
| LifetimeDomain | struct | ret | A | ok | ok |  |
| LifetimeDomain | sum | arg | A | ok | ok |  |
| LifetimeDomain | sum | ret | A | P8-SIGNATURE-PRECISION | - | 違う |
| LifetimeDomain | sum | match | A | ok | ok |  |
| LifetimeDomain | Option | arg | D | OPTION-TYPE-PROFILE | - |  |
| LifetimeDomain | Option | ret | D | OPTION-TYPE-PROFILE | - |  |
| LifetimeDomain | Option | match | D | OPTION-TYPE-PROFILE | - |  |
| Owner | plain | arg | A | ok | ok |  |
| Owner | plain | ret | A | ok | ok |  |
| Owner | struct | arg | D | PRODUCT-MEMBER-TYPE | - |  |
| Owner | struct | ret | D | PRODUCT-MEMBER-TYPE | - |  |
| Owner | sum | arg | A | ok | ok |  |
| Owner | sum | ret | A | ok | ok |  |
| Owner | sum | match | A | ok | ok |  |
| Owner | Option | arg | D | OPTION-TYPE-PROFILE | - |  |
| Owner | Option | ret | D | OPTION-TYPE-PROFILE | - |  |
| Owner | Option | match | D | OPTION-TYPE-PROFILE | - |  |
| struct with LifetimeDomain | plain | arg | A | ok | ok |  |
| struct with LifetimeDomain | plain | ret | A | ok | ok |  |
| struct with LifetimeDomain | struct | arg | D | PRODUCT-MEMBER-TYPE | - |  |
| struct with LifetimeDomain | struct | ret | D | PRODUCT-MEMBER-TYPE | - |  |
| struct with LifetimeDomain | sum | arg | A | SUM-PAYLOAD-PROFILE | - | 違う |
| struct with LifetimeDomain | sum | ret | A | SUM-PAYLOAD-PROFILE | - | 違う |
| struct with LifetimeDomain | sum | match | A | SUM-PAYLOAD-PROFILE | - | 違う |
| struct with LifetimeDomain | Option | arg | D | OPTION-TYPE-PROFILE | - |  |
| struct with LifetimeDomain | Option | ret | D | OPTION-TYPE-PROFILE | - |  |
| struct with LifetimeDomain | Option | match | D | OPTION-TYPE-PROFILE | - |  |
| grant struct | plain | arg | A | ok | ok |  |
| grant struct | plain | ret | A | ok | ok |  |
| grant struct | struct | arg | D | PRODUCT-MEMBER-TYPE | - |  |
| grant struct | struct | ret | D | PRODUCT-MEMBER-TYPE | - |  |
| grant struct | sum | arg | A | SUM-PAYLOAD-PROFILE | - | 違う |
| grant struct | sum | ret | A | SUM-PAYLOAD-PROFILE | - | 違う |
| grant struct | sum | match | A | SUM-PAYLOAD-PROFILE | - | 違う |
| grant struct | Option | arg | D | OPTION-TYPE-PROFILE | - |  |
| grant struct | Option | ret | D | OPTION-TYPE-PROFILE | - |  |
| grant struct | Option | match | D | OPTION-TYPE-PROFILE | - |  |
| span | plain | arg | A | ok | ok |  |
| span | plain | ret | R | SPAN-TYPE-POSITION | - |  |
| span | struct | arg | R | SPAN-TYPE-POSITION | - |  |
| span | struct | ret | R | SPAN-TYPE-POSITION | - |  |
| span | sum | arg | D | SPAN-TYPE-POSITION | - |  |
| span | sum | ret | D | SPAN-TYPE-POSITION | - |  |
| span | sum | match | D | SPAN-TYPE-POSITION | - |  |
| span | Option | arg | A | ok | ok |  |
| span | Option | ret | R | SPAN-TYPE-POSITION | - |  |
| span | Option | match | R | SPAN-OPTION-POSITION | - |  |
| ref | plain | arg | A | ok | ok |  |
| ref | plain | ret | R | P8-SIGNATURE-PRECISION | - |  |
| ref | struct | arg | D | PRODUCT-MEMBER-TYPE | - |  |
| ref | struct | ret | D | PRODUCT-MEMBER-TYPE | - |  |
| ref | sum | arg | D | SUM-PAYLOAD-PROFILE | - |  |
| ref | sum | ret | D | SUM-PAYLOAD-PROFILE | - |  |
| ref | sum | match | D | SUM-PAYLOAD-PROFILE | - |  |
| ref | Option | arg | D | OPTION-TYPE-PROFILE | - |  |
| ref | Option | ret | D | OPTION-TYPE-PROFILE | - |  |
| ref | Option | match | D | OPTION-TYPE-PROFILE | - |  |

表と違う組: 13
