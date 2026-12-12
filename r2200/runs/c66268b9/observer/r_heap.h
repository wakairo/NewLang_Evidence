#ifndef R_TRIAL12_HEAP_H
#define R_TRIAL12_HEAP_H

#include <stdio.h>

enum { region_limit = 2 };
struct r_region {
    void *base;
    size_t bytes;
    const nl_node *typed_root;
    size_t domain;
    int release_seen;
};
static struct r_region r_regions[region_limit + 1];
static unsigned r_attempts;

void *__real_malloc(size_t size);
void __real_free(void *pointer);

static void r_require(int condition, const char *message)
{
    if (!condition) {
        fprintf(stderr, "R observer/target discrepancy: %s\n", message);
        exit(97);
    }
}

static unsigned r_ordinal(const void *pointer)
{
    r_require(pointer != NULL, "null cannot name a live original");
    for (unsigned index = 1; index <= region_limit; ++index)
        if (r_regions[index].base != NULL && r_regions[index].base == pointer)
            return index;
    r_require(0, "no current allocation for observed original");
    return 0;
}

static inline unsigned r_typed(const nl_node *root)
{
    unsigned ordinal = r_ordinal(root);
    r_require(r_regions[ordinal].typed_root == root,
              "operation does not address a current typed root");
    return ordinal;
}

void *__wrap_malloc(size_t bytes)
{
    const char *mode = getenv("R_TRIAL12_FAIL_AT");
    r_require(mode != NULL && mode[0] >= '0' && mode[0] <= '2' &&
                  mode[1] == '\0',
              "observer requires allocation mode 0, 1 or 2");
    ++r_attempts;
    r_require(r_attempts <= region_limit, "over two guest allocation attempts");
    unsigned failure = (unsigned)(mode[0] - '0');
    void *allocation = failure == r_attempts ? NULL : __real_malloc(bytes);
    r_regions[r_attempts].base = allocation;
    r_regions[r_attempts].bytes = bytes;
    printf("MALLOC %u %u %zu\n", r_attempts, allocation != NULL, bytes);
    return allocation;
}

void __wrap_free(void *pointer)
{
    unsigned ordinal = r_ordinal(pointer);
    struct r_region *region = &r_regions[ordinal];
    r_require(region->release_seen && region->typed_root == NULL,
              "physical free lacks matching full raw release");
    printf("FREE %u\n", ordinal);
    region->base = NULL;
    __real_free(pointer);
}

static inline void r_trial(const void *pointer, size_t bytes, size_t align)
{
    r_require(r_attempts > 0 && r_regions[r_attempts].base == pointer &&
                  r_regions[r_attempts].bytes == bytes && align == _Alignof(nl_node),
              "actual allocation trial does not match the emitted target facts");
    printf("TRIAL %u %u\n", r_attempts, pointer != NULL);
}

static inline void r_slot(const void *pointer, size_t bytes)
{
    unsigned ordinal = r_ordinal(pointer);
    r_require(r_regions[ordinal].bytes == bytes &&
                  r_regions[ordinal].typed_root == NULL,
              "slot claim differs from full live original");
    printf("SLOT %u\n", ordinal);
}

static inline void r_initialize(const nl_node *root, size_t domain)
{
    unsigned ordinal = r_ordinal(root);
    struct r_region *region = &r_regions[ordinal];
    r_require(region->typed_root == NULL && region->bytes >= sizeof(*root),
              "invalid live initializer placement");
    region->typed_root = root;
    region->domain = domain;
    r_require(root->f0.tag == 0u, "expected empty committed initializer link");
    printf("INIT %u %u %zu\n", ordinal, (unsigned)root->f1, domain);
}

static inline void r_root(const nl_node *root, size_t domain, unsigned mode)
{
    unsigned ordinal = r_typed(root);
    r_require(r_regions[ordinal].domain == domain, "wrong scoped root domain");
    printf("ROOT %u %zu %u\n", ordinal, domain, mode);
}

static inline void r_field(const nl_node *root, const nl_node_option *field)
{
    unsigned ordinal = r_typed(root);
    r_require(field == &root->f0, "committed link is not the current root field");
    printf("FIELD %u\n", ordinal);
}

static inline unsigned r_field_owner(const nl_node_option *field)
{
    for (unsigned index = 1; index <= region_limit; ++index)
        if (r_regions[index].typed_root != NULL &&
            &r_regions[index].typed_root->f0 == field)
            return index;
    r_require(0, "link not in a current typed original");
    return 0;
}

static inline unsigned r_target(const nl_node_option *option)
{
    if (option->tag == 0u)
        return 0u;
    r_require(option->tag == 1u, "unexpected active variant");
    return r_typed(option->ptr);
}

static inline void r_copy(const nl_node_option *field,
                          const nl_node_option *actual_copy)
{
    unsigned ordinal = r_field_owner(field);
    unsigned current = r_target(field);
    unsigned copied = r_target(actual_copy);
    r_require(field->tag == actual_copy->tag && current == copied,
              "Copy does not correspond to the live committed link");
    printf("COPY %u %u %u\n", ordinal, actual_copy->tag, copied);
}

static inline void r_change(const nl_node_option *field,
                            const nl_node_option *old_value)
{
    unsigned ordinal = r_field_owner(field);
    printf("CHANGE %u %u %u\n", ordinal, r_target(old_value), r_target(field));
}

static inline void r_end(const nl_node *root, size_t domain)
{
    unsigned ordinal = r_typed(root);
    r_require(r_regions[ordinal].domain == domain, "EndRoot uses wrong domain");
    printf("END %u %zu\n", ordinal, domain);
    r_regions[ordinal].typed_root = NULL;
}

static inline void r_raw(const void *pointer, size_t bytes)
{
    unsigned ordinal = r_ordinal(pointer);
    struct r_region *region = &r_regions[ordinal];
    r_require(region->typed_root == NULL && region->bytes == bytes,
              "recovered raw range does not match the ended original");
    printf("RAW %u\n", ordinal);
}

static inline void r_release(const void *handle, const void *raw, size_t bytes)
{
    unsigned ordinal = r_ordinal(handle);
    struct r_region *region = &r_regions[ordinal];
    r_require(raw == handle && region->bytes == bytes &&
                  region->typed_root == NULL && !region->release_seen,
              "release does not match one complete current raw original");
    region->release_seen = 1;
    printf("RELEASE %u\n", ordinal);
}

static inline void r_packet(const char *event, const nl_node *pointer,
                            const void *handle, size_t domain)
{
    unsigned ordinal = r_typed(pointer);
    r_require(r_ordinal(handle) == ordinal &&
                  r_regions[ordinal].domain == domain,
              "packet carries different current original or domain");
    printf("%s %u %zu\n", event, ordinal, domain);
}

static inline void r_finish(void)
{
    for (unsigned index = 1; index <= region_limit; ++index)
        r_require(r_regions[index].base == NULL, "live original at process exit");
    puts("FINISH");
}

#define NL_HEAP_TRIAL(pointer, want, align) r_trial((pointer), (want), (align))
#define NL_HEAP_ARM(arm) printf("ARM %u\n", (unsigned)(arm))
#define NL_HEAP_DOMAIN(token) printf("DOMAIN %zu\n", (size_t)(token))
#define NL_HEAP_SLOT(pointer, bytes) r_slot((pointer), (bytes))
#define NL_HEAP_INITIALIZE(root, token) r_initialize((root), (token))
#define NL_HEAP_RELOAN(...) ((void)0)
#define NL_HEAP_ROOT(root, token, mode, ...) r_root((root), (token), (mode))
#define NL_HEAP_FIELD(root, field, ...) r_field((root), (field))
#define NL_HEAP_COPY(field, value) r_copy((field), (value))
#define NL_HEAP_CHANGE(field, old_value, ...) r_change((field), (old_value))
#define NL_HEAP_SCOPE_END(...) ((void)0)
#define NL_HEAP_END(root, token) r_end((root), (token))
#define NL_HEAP_RAW(pointer, bytes) r_raw((pointer), (bytes))
#define NL_HEAP_FINALIZE(token) printf("FINALIZE %zu\n", (size_t)(token))
#define NL_HEAP_RELEASE(handle, raw, bytes) r_release((handle), (raw), (bytes))
#define NL_HEAP_FINISH() r_finish()
#define NL_HEAP_HANDOFF(pointer, handle, domain, ...) r_packet("HANDOFF", (pointer), (handle), (domain))
#define NL_HEAP_RECEIVER_ENTER(pointer, handle, domain, ...) r_packet("TERMINAL", (pointer), (handle), (domain))
#define NL_HEAP_RECEIVER_EXIT() puts("TERMINAL-EXIT")
#define NL_HEAP_RETURNED(...) ((void)0)
#define NL_LIVE_SEND(pointer, handle, domain, ...) r_packet("SEND", (pointer), (handle), (domain))
#define NL_LIVE_ENTER(field, pointer, handle, domain) r_packet("PRODUCER", (pointer), (handle), (domain))
#define NL_LIVE_RETURN(packet) r_packet("LIVE-RETURN", (packet).ptr, (packet).allocation.handle, (packet).domain.token)
#define NL_LIVE_RECEIVE(packet, ...) r_packet("LIVE-RECEIVE", (packet).ptr, (packet).allocation.handle, (packet).domain.token)

#endif
