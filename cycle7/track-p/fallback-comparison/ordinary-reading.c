#define main newlang_normal_cli
#include "/workspace/scratch/cycle7-p-integrated-return-loop/src/main.c"
#undef main

int main(int argc, char **argv)
{
    if (argc != 3 || (strcmp(argv[1], "--check") != 0 &&
                      strcmp(argv[1], "--emit") != 0))
        return 2;
    NLSource *source = NULL;
    if (nl_source_load(argv[2], &source) != NL_SOURCE_OK)
        return 1;
    LinkReading ordinary = {.source = source, .ordinary_links = true};
    const int result = compile_v0_reading(argv[2], strcmp(argv[1], "--check") == 0,
                                          NULL, stdout, false, &ordinary);
    nl_source_destroy(source);
    return result;
}
