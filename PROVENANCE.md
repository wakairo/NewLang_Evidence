# Trial 19 Track V caller program evidence

Compiler #2229 records the frozen inputs, first stops and observations.

- [V ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2229#issuecomment-7684478246)
- [Actuator trim FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2229#issuecomment-7684487512)
- [Actuator trim stop and serial staging FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2229#issuecomment-7684570706)
- [Serial rate guard FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2229#issuecomment-7684621676)
- [Serial rate guard ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2229#issuecomment-7684647446)
- [Named-clock FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2229#issuecomment-7684656052)
- [V FINAL and reached-layer matrix](https://github.com/wakairo/NewLang_Compiler/issues/2229#issuecomment-7684732074)

The compiler was built from unmodified protected main at commit
`68e541f70ba39a0ef09000a675d9b9f2f0b444ee`, tree
`7715425411df9d1c10bfd39ca1c6a8ecad6390d8`, with CURRENT_SPEC selecting
Draft17.49. The GCC 14.2.0 Release frontend build used at most two workers.
The measurement window began at 01:22:08 UTC and ended by 01:36:56 UTC on
2026-12-14.

The archive retains exact frozen Pank and C sources, oracles, raw outputs and exits,
emitted C17 and separately labeled observer derivatives. The archive retains
`public-redactions/configure.stdout` as a derivative. Its final line replaces only
a temporary build path. The original configure exit, command and remaining build
logs retain their exact bytes.

All test executables, build objects and the local transfer ZIP are reproducible or
redundant. The measured Release compiler was 1,731,464 bytes with SHA-256
`1a836b6b92eb6c5816c97149bcc21757b838d21b8a3748e3a622dd97a9e93890`.

`MANIFEST.tsv` records the path, byte count, SHA-256 and Git mode of every other
archive member. The restoration receipt records the manifest's identity separately.
