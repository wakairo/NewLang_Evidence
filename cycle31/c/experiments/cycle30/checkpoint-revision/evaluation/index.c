#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

enum {
    SLOTS = 16,
    PRIMARY_BYTES = 2 * SLOTS,
    REVERSE_BYTES = SLOTS,
    MAX_INPUT_BYTES = 1024,
    WORD_BYTES = 4,
    FRAME_BYTES = 16,
    FRAME_SLOTS = 3,
    BANK_OFFSET = 128
};

enum Status {
    OK,
    MISSING,
    INVALID,
    NO_MEMORY,
    CONFLICT
};

enum Mode {
    DIRECT,
    ATOMIC,
    COMPARE,
    PREVIEW,
    READ,
    GUARDED,
    SAVE,
    RESTORE
};

enum Operation {
    PUT,
    DELETE,
    GET_KEY,
    GET_TAG,
    ADD,
    SWAP,
    MOVE_A_TO_B,
    MOVE_B_TO_A,
    SELECT_KEY,
    SELECT_TAG,
    COPY_A_TO_B,
    COPY_B_TO_A,
    EXCHANGE,
    TRANSFER_VALUE
};

enum BankId {
    BANK_A,
    BANK_B,
    BANK_COUNT
};

enum WriteMask {
    WRITE_NONE = 0,
    WRITE_A = 1U << BANK_A,
    WRITE_B = 1U << BANK_B,
    WRITE_BOTH = WRITE_A | WRITE_B
};

enum Selector {
    ONLY_A,
    ONLY_B,
    PREFER_A,
    PREFER_B
};

enum ChangeKind {
    REMOVE_RECORD,
    WRITE_RECORD
};

enum CommandClass {
    INVALID_COMMAND,
    LOCAL_QUERY,
    LOCAL_MUTATION,
    CROSS_QUERY,
    CROSS_MUTATION
};

struct Bank {
    uint8_t *primary;
    uint8_t *reverse;
};

struct Owners {
    struct Bank banks[BANK_COUNT];
};

struct Index {
    struct Owners live;
    uint8_t revision;
};

struct Record {
    uint8_t key;
    uint8_t tag;
    uint8_t value;
};

struct Reply {
    uint8_t status;
    struct Record record;
};

struct Command {
    uint8_t opcode;
    uint8_t a;
    uint8_t b;
    uint8_t value;
};

struct Classification {
    enum CommandClass kind;
    enum Operation operation;
    enum BankId bank;
};

struct Change {
    enum ChangeKind kind;
    enum BankId bank;
    struct Record record;
};

struct CommandPlan {
    struct Reply reply;
    struct Change changes[2];
    size_t change_count;
    enum WriteMask writes;
};

struct Frame {
    uint8_t mode;
    uint8_t count;
    uint8_t expected_revision;
    uint8_t options;
    struct Command commands[FRAME_SLOTS];
};

struct FrameReply {
    uint8_t status;
    uint8_t attempted;
    uint8_t revision;
    uint8_t committed_writes;
    struct Reply slots[FRAME_SLOTS];
};

struct Dispatch {
    enum WriteMask writes;
    uint8_t writes_count;
};

int32_t run_index(const uint8_t *commands, size_t n, uint8_t *results, size_t cap);

static enum WriteMask bank_mask(enum BankId bank)
{
    return bank == BANK_A ? WRITE_A : WRITE_B;
}

static enum BankId other_bank(enum BankId bank)
{
    return bank == BANK_A ? BANK_B : BANK_A;
}

static bool bank_is_selected(enum WriteMask selection, enum BankId bank)
{
    return (selection & bank_mask(bank)) != 0;
}

static void release_bank(struct Bank *bank)
{
    if (bank->primary) {
        free(bank->primary);
        bank->primary = NULL;
    }
    if (bank->reverse) {
        free(bank->reverse);
        bank->reverse = NULL;
    }
}

static bool allocate_bank(struct Bank *bank)
{
    bank->primary = calloc(PRIMARY_BYTES, sizeof(*bank->primary));
    if (bank->primary == NULL)
        return false;

    bank->reverse = calloc(REVERSE_BYTES, sizeof(*bank->reverse));
    if (bank->reverse == NULL) {
        release_bank(bank);
        return false;
    }

    return true;
}

static void release_owners(struct Owners *owners)
{
    for (enum BankId bank = BANK_A; bank < BANK_COUNT; ++bank)
        release_bank(&owners->banks[bank]);
}

static bool allocate_owners(struct Owners *owners, enum WriteMask selection)
{
    *owners = (struct Owners){0};
    for (enum BankId bank = BANK_A; bank < BANK_COUNT; ++bank) {
        if (!bank_is_selected(selection, bank))
            continue;
        if (!allocate_bank(&owners->banks[bank])) {
            release_owners(owners);
            return false;
        }
    }

    return true;
}

static void copy_bank(struct Bank *dest, const struct Bank *src)
{
    memcpy(dest->primary, src->primary, PRIMARY_BYTES);
    memcpy(dest->reverse, src->reverse, REVERSE_BYTES);
}

static bool stage_owners(struct Owners *stage, const struct Owners *live,
                         enum WriteMask selection)
{
    if (!allocate_owners(stage, selection))
        return false;

    for (enum BankId bank = BANK_A; bank < BANK_COUNT; ++bank) {
        if (bank_is_selected(selection, bank))
            copy_bank(&stage->banks[bank], &live->banks[bank]);
    }

    return true;
}

static void adopt_bank(struct Bank *live, struct Bank *prepared)
{
    struct Bank previous = *live;
    *live = *prepared;
    *prepared = (struct Bank){0};
    release_bank(&previous);
}

static void finish_owners(struct Owners *live, struct Owners *prepared,
                          enum WriteMask writes)
{
    for (enum BankId bank = BANK_A; bank < BANK_COUNT; ++bank) {
        if (bank_is_selected(writes, bank))
            adopt_bank(&live->banks[bank], &prepared->banks[bank]);
    }

    release_owners(prepared);
}

static struct Reply fail(enum Status status)
{
    return (struct Reply){.status = status};
}

static struct Reply found(struct Record record)
{
    return (struct Reply){
        .status = OK,
        .record = record
    };
}

static struct Reply lookup_key(const struct Bank *bank, uint8_t key)
{
    const uint8_t tag_entry = bank->primary[key];
    if (tag_entry == 0)
        return fail(MISSING);

    const struct Record record = {
        .key = key,
        .tag = (uint8_t)(tag_entry - 1U),
        .value = bank->primary[SLOTS + key]
    };
    return found(record);
}

static struct Reply lookup_tag(const struct Bank *bank, uint8_t tag)
{
    const uint8_t key_entry = bank->reverse[tag];
    if (key_entry == 0)
        return fail(MISSING);

    return lookup_key(bank, (uint8_t)(key_entry - 1U));
}

static struct Record at_key(struct Record record, uint8_t key)
{
    record.key = key;
    return record;
}

static bool key_is_present(const struct Bank *bank, uint8_t key)
{
    return bank->primary[key] != 0;
}

static bool tag_is_available(const struct Bank *bank, uint8_t tag)
{
    return bank->reverse[tag] == 0;
}

static bool tag_can_be_written(const struct Bank *bank, uint8_t tag,
                               uint8_t key)
{
    return tag_is_available(bank, tag) || bank->reverse[tag] == key + 1U;
}

static void erase_key(struct Bank *bank, uint8_t key)
{
    const uint8_t entry = bank->primary[key];
    if (entry == 0)
        return;

    bank->reverse[entry - 1U] = 0;
    bank->primary[key] = 0;
    bank->primary[SLOTS + key] = 0;
}

static void store_record(struct Bank *bank, struct Record record)
{
    bank->primary[record.key] = (uint8_t)(record.tag + 1U);
    bank->primary[SLOTS + record.key] = record.value;
    bank->reverse[record.tag] = (uint8_t)(record.key + 1U);
}

static struct CommandPlan no_changes(struct Reply reply)
{
    return (struct CommandPlan){
        .reply = reply
    };
}

static struct CommandPlan invalid_plan(void)
{
    return no_changes(fail(INVALID));
}

static void add_change(struct CommandPlan *plan, enum ChangeKind kind,
                       enum BankId bank, struct Record record)
{
    plan->changes[plan->change_count++] = (struct Change){
        .kind = kind,
        .bank = bank,
        .record = record
    };
    plan->writes |= bank_mask(bank);
}

static struct CommandPlan write_one(enum BankId bank, struct Record record)
{
    struct CommandPlan plan = no_changes(found(record));
    add_change(&plan, WRITE_RECORD, bank, record);
    return plan;
}

static struct CommandPlan delete_one(enum BankId bank, struct Record record)
{
    struct CommandPlan plan = no_changes(found(record));
    add_change(&plan, REMOVE_RECORD, bank, record);
    return plan;
}

static struct CommandPlan write_pair(enum BankId first_bank,
                                     struct Record first,
                                     enum BankId second_bank,
                                     struct Record second,
                                     struct Reply reply)
{
    struct CommandPlan plan = no_changes(reply);
    add_change(&plan, WRITE_RECORD, first_bank, first);
    add_change(&plan, WRITE_RECORD, second_bank, second);
    return plan;
}

static void apply_plan(struct Owners *owners, const struct CommandPlan *plan)
{
    for (size_t i = 0; i < plan->change_count; ++i) {
        const struct Change change = plan->changes[i];
        erase_key(&owners->banks[change.bank], change.record.key);
    }

    for (size_t i = 0; i < plan->change_count; ++i) {
        const struct Change change = plan->changes[i];
        if (change.kind == WRITE_RECORD)
            store_record(&owners->banks[change.bank], change.record);
    }
}

static struct Classification ordinary_operation(uint8_t opcode,
                                                enum BankId bank)
{
    const bool query = opcode == GET_KEY || opcode == GET_TAG;
    return (struct Classification){
        .kind = query ? LOCAL_QUERY : LOCAL_MUTATION,
        .operation = (enum Operation)opcode,
        .bank = bank
    };
}

static struct Classification classify(uint8_t opcode)
{
    if (opcode <= SWAP)
        return ordinary_operation(opcode, BANK_A);
    if (opcode >= BANK_OFFSET && opcode <= BANK_OFFSET + SWAP)
        return ordinary_operation((uint8_t)(opcode - BANK_OFFSET), BANK_B);
    if (opcode == SELECT_KEY || opcode == SELECT_TAG) {
        return (struct Classification){
            .kind = CROSS_QUERY,
            .operation = (enum Operation)opcode
        };
    }
    if (opcode >= MOVE_A_TO_B && opcode <= TRANSFER_VALUE) {
        return (struct Classification){
            .kind = CROSS_MUTATION,
            .operation = (enum Operation)opcode
        };
    }
    return (struct Classification){.kind = INVALID_COMMAND};
}

static bool is_query(struct Classification command)
{
    return command.kind == LOCAL_QUERY || command.kind == CROSS_QUERY;
}

static bool operands_ok(uint8_t a, uint8_t b)
{
    return a < SLOTS && b < SLOTS;
}

static struct CommandPlan plan_local_put(const struct Bank *index,
                                          enum BankId bank,
                                          struct Command command)
{
    if (command.b >= SLOTS)
        return invalid_plan();
    if (!tag_can_be_written(index, command.b, command.a))
        return no_changes(fail(CONFLICT));

    const struct Record record = {
        .key = command.a,
        .tag = command.b,
        .value = command.value
    };
    return write_one(bank, record);
}

static struct CommandPlan plan_local_delete(const struct Bank *index,
                                             enum BankId bank, uint8_t key)
{
    const struct Reply previous = lookup_key(index, key);
    if (previous.status != OK)
        return no_changes(previous);

    return delete_one(bank, previous.record);
}

static struct CommandPlan plan_local_add(const struct Bank *index,
                                          enum BankId bank, uint8_t key,
                                          uint8_t delta)
{
    const struct Reply previous = lookup_key(index, key);
    if (previous.status != OK)
        return no_changes(previous);

    const unsigned sum = (unsigned)previous.record.value + (unsigned)delta;
    if (sum > UINT8_MAX)
        return no_changes(fail(INVALID));

    struct Record updated = previous.record;
    updated.value = (uint8_t)sum;
    return write_one(bank, updated);
}

static struct CommandPlan plan_local_swap(const struct Bank *index,
                                           enum BankId bank,
                                           uint8_t left_key,
                                           uint8_t right_key)
{
    if (right_key >= SLOTS)
        return invalid_plan();

    const struct Reply left = lookup_key(index, left_key);
    if (left.status != OK)
        return no_changes(left);
    if (left_key == right_key)
        return no_changes(left);

    const struct Reply right = lookup_key(index, right_key);
    if (right.status != OK)
        return no_changes(right);

    struct Record new_left = left.record;
    struct Record new_right = right.record;
    new_left.tag = right.record.tag;
    new_right.tag = left.record.tag;
    return write_pair(bank, new_left, bank, new_right, found(new_left));
}

static struct CommandPlan plan_local(const struct Owners *owners,
                                     struct Command command,
                                     struct Classification type)
{
    if (command.a >= SLOTS)
        return invalid_plan();

    const struct Bank *index = &owners->banks[type.bank];
    switch (type.operation) {
    case PUT:
        return plan_local_put(index, type.bank, command);
    case DELETE:
        return plan_local_delete(index, type.bank, command.a);
    case GET_KEY:
        return no_changes(lookup_key(index, command.a));
    case GET_TAG:
        return no_changes(lookup_tag(index, command.a));
    case ADD:
        return plan_local_add(index, type.bank, command.a, command.value);
    case SWAP:
        return plan_local_swap(index, type.bank, command.a, command.b);
    default:
        return invalid_plan();
    }
}

static struct CommandPlan query_bank(const struct Owners *owners,
                                     enum BankId bank,
                                     enum Operation operation,
                                     uint8_t number)
{
    const struct Bank *index = &owners->banks[bank];
    const struct Reply reply = operation == SELECT_KEY
        ? lookup_key(index, number)
        : lookup_tag(index, number);
    return no_changes(reply);
}

static struct CommandPlan plan_cross_query(const struct Owners *owners,
                                           struct Command command,
                                           enum Operation operation)
{
    if (command.a >= SLOTS || command.b > PREFER_B)
        return invalid_plan();

    const bool prefer_b = command.b == ONLY_B || command.b == PREFER_B;
    const enum BankId first = prefer_b ? BANK_B : BANK_A;
    struct CommandPlan plan = query_bank(owners, first, operation, command.a);
    if (plan.reply.status == MISSING && command.b >= PREFER_A)
        plan = query_bank(owners, other_bank(first), operation, command.a);

    return plan;
}

static struct CommandPlan plan_cross_relocate(const struct Owners *owners,
                                              enum BankId from,
                                              struct Command command,
                                              bool is_move)
{
    const enum BankId to = other_bank(from);
    const struct Bank *source = &owners->banks[from];
    const struct Bank *destination = &owners->banks[to];
    const struct Reply existing = lookup_key(source, command.a);
    if (existing.status != OK)
        return no_changes(existing);

    const struct Record incoming = at_key(existing.record, command.b);
    if (key_is_present(destination, incoming.key)
        || !tag_is_available(destination, incoming.tag))
        return no_changes(fail(CONFLICT));

    struct CommandPlan plan = write_one(to, incoming);
    if (is_move)
        add_change(&plan, REMOVE_RECORD, from, existing.record);

    return plan;
}

static struct CommandPlan plan_cross_exchange(const struct Owners *owners,
                                              struct Command command)
{
    const struct Bank *bank_a = &owners->banks[BANK_A];
    const struct Bank *bank_b = &owners->banks[BANK_B];
    const struct Reply left = lookup_key(bank_a, command.a);
    const struct Reply right = lookup_key(bank_b, command.b);
    if (left.status != OK || right.status != OK)
        return no_changes(fail(MISSING));

    const struct Record incoming_a = at_key(right.record, command.a);
    const struct Record incoming_b = at_key(left.record, command.b);
    if (!tag_can_be_written(bank_a, incoming_a.tag, incoming_a.key)
        || !tag_can_be_written(bank_b, incoming_b.tag, incoming_b.key))
        return no_changes(fail(CONFLICT));

    return write_pair(BANK_A, incoming_a, BANK_B, incoming_b, found(incoming_a));
}

static struct CommandPlan plan_cross_transfer(const struct Owners *owners,
                                              struct Command command)
{
    const struct Reply left = lookup_key(&owners->banks[BANK_A], command.a);
    const struct Reply right = lookup_key(&owners->banks[BANK_B], command.b);
    if (left.status != OK || right.status != OK)
        return no_changes(fail(MISSING));

    const unsigned credit = (unsigned)right.record.value + command.value;
    if (left.record.value < command.value || credit > UINT8_MAX)
        return invalid_plan();

    struct Record debit_record = left.record;
    struct Record credit_record = right.record;
    debit_record.value = (uint8_t)(debit_record.value - command.value);
    credit_record.value = (uint8_t)credit;
    return write_pair(BANK_A, debit_record, BANK_B, credit_record,
                      found(credit_record));
}

static struct CommandPlan plan_cross_mutation(const struct Owners *owners,
                                              struct Command command,
                                              enum Operation operation)
{
    if (!operands_ok(command.a, command.b))
        return invalid_plan();

    switch (operation) {
    case MOVE_A_TO_B:
        return plan_cross_relocate(owners, BANK_A, command, true);
    case MOVE_B_TO_A:
        return plan_cross_relocate(owners, BANK_B, command, true);
    case COPY_A_TO_B:
        return plan_cross_relocate(owners, BANK_A, command, false);
    case COPY_B_TO_A:
        return plan_cross_relocate(owners, BANK_B, command, false);
    case EXCHANGE:
        return plan_cross_exchange(owners, command);
    case TRANSFER_VALUE:
        return plan_cross_transfer(owners, command);
    default:
        return invalid_plan();
    }
}

static struct CommandPlan plan_command(const struct Owners *owners,
                                       struct Command command,
                                       struct Classification type)
{
    switch (type.kind) {
    case LOCAL_QUERY:
    case LOCAL_MUTATION:
        return plan_local(owners, command, type);
    case CROSS_QUERY:
        return plan_cross_query(owners, command, type.operation);
    case CROSS_MUTATION:
        return plan_cross_mutation(owners, command, type.operation);
    case INVALID_COMMAND:
        break;
    }
    return invalid_plan();
}

static struct Command decode_command(const uint8_t *input)
{
    return (struct Command){
        .opcode = input[0],
        .a = input[1],
        .b = input[2],
        .value = input[3]
    };
}

static struct Frame decode_frame(const uint8_t *input)
{
    struct Frame frame = {
        .mode = input[0],
        .count = input[1],
        .expected_revision = input[2],
        .options = input[3]
    };

    for (size_t slot = 0; slot < FRAME_SLOTS; ++slot)
        frame.commands[slot] = decode_command(input + (slot + 1) * WORD_BYTES);

    return frame;
}

static void publish_slot(uint8_t *output, struct Reply reply)
{
    output[0] = reply.status;
    output[1] = reply.record.key;
    output[2] = reply.record.tag;
    output[3] = reply.record.value;
}

static void publish_frame(uint8_t *output, const struct FrameReply *reply)
{
    output[0] = reply->status;
    output[1] = reply->attempted;
    output[2] = reply->revision;
    output[3] = reply->committed_writes;

    for (size_t slot = 0; slot < FRAME_SLOTS; ++slot)
        publish_slot(output + (slot + 1) * WORD_BYTES, reply->slots[slot]);
}

static void record_attempt(struct FrameReply *frame, struct Reply reply)
{
    frame->slots[frame->attempted] = reply;
    frame->attempted++;
}

enum {
    HISTORY_DEPTH = 16,
    HISTORY_ROW_BYTES = 1 + 2 * (HISTORY_DEPTH - 1),
    HISTORY_BYTES = PRIMARY_BYTES + SLOTS * HISTORY_ROW_BYTES,
    CHECKPOINT_COUNT = 2,
    CHECKPOINT_SLOT_BYTES = BANK_COUNT * (PRIMARY_BYTES + REVERSE_BYTES),
    CHECKPOINT_BYTES = CHECKPOINT_COUNT + CHECKPOINT_COUNT * CHECKPOINT_SLOT_BYTES
};

_Static_assert(CHECKPOINT_SLOT_BYTES == 96 && CHECKPOINT_BYTES == 194,
               "checkpoint layout must match the batch reservation");

static size_t history_row(uint8_t key)
{
    return PRIMARY_BYTES + (size_t)key * HISTORY_ROW_BYTES;
}

static void capture_pre_frame(const struct Bank *bank, uint8_t *history)
{
    memcpy(history, bank->primary, PRIMARY_BYTES);
}

static void add_predecessor(uint8_t *history, uint8_t key,
                            uint8_t tag, uint8_t value)
{
    if (HISTORY_DEPTH == 1)
        return;
    const size_t row = history_row(key);
    size_t retained = history[row];
    if (retained < HISTORY_DEPTH - 1)
        ++retained;
    for (size_t age = retained; age > 1; --age) {
        const size_t i = row + 1 + 2 * (age - 1);
        history[i] = history[i - 2];
        history[i + 1] = history[i - 1];
    }
    history[row] = (uint8_t)retained;
    history[row + 1] = tag;
    history[row + 2] = tag != 0 ? value : 0;
}

static void remember_published(const struct Bank *bank, uint8_t *history,
                               const uint8_t *before)
{
    for (uint8_t key = 0; key < SLOTS; ++key) {
        const uint8_t old_tag = before[key];
        const uint8_t old_value = before[SLOTS + key];
        const uint8_t tag = bank->primary[key];
        const uint8_t value = bank->primary[SLOTS + key];
        if (old_tag != tag || (tag != 0 && old_value != value))
            add_predecessor(history, key, old_tag, old_value);
    }
}

/* The first two bytes are validity flags; each following slot owns 96 bytes. */
static uint8_t *checkpoint_slot(uint8_t *checkpoints, uint8_t slot)
{
    return checkpoints + CHECKPOINT_COUNT + (size_t)slot * CHECKPOINT_SLOT_BYTES;
}

static void save_checkpoint(uint8_t *checkpoints, uint8_t slot,
                            const struct Owners *live)
{
    uint8_t *dest = checkpoint_slot(checkpoints, slot);
    for (enum BankId bank = BANK_A; bank < BANK_COUNT; ++bank) {
        memcpy(dest, live->banks[bank].primary, PRIMARY_BYTES);
        dest += PRIMARY_BYTES;
        memcpy(dest, live->banks[bank].reverse, REVERSE_BYTES);
        dest += REVERSE_BYTES;
    }
    checkpoints[slot] = 1;
}

static void restore_checkpoint(struct Index *index, uint8_t *history,
                               uint8_t *checkpoints, uint8_t slot,
                               struct FrameReply *reply)
{
    if (checkpoints[slot] == 0) {
        reply->status = CONFLICT;
        return;
    }

    /* No live state or history changes until all four owners exist. */
    struct Owners prepared;
    if (!allocate_owners(&prepared, WRITE_BOTH)) {
        reply->status = NO_MEMORY;
        return;
    }

    const uint8_t *src = checkpoint_slot(checkpoints, slot);
    for (enum BankId bank = BANK_A; bank < BANK_COUNT; ++bank) {
        memcpy(prepared.banks[bank].primary, src, PRIMARY_BYTES);
        src += PRIMARY_BYTES;
        memcpy(prepared.banks[bank].reverse, src, REVERSE_BYTES);
        src += REVERSE_BYTES;
    }

    /* Record each logical A transition once before replacing the live owners.
       The synchronous batch cannot observe the individual owner adoptions. */
    remember_published(&prepared.banks[BANK_A], history,
                       index->live.banks[BANK_A].primary);
    finish_owners(&index->live, &prepared, WRITE_BOTH);
    index->revision = (uint8_t)(index->revision + 1U);
    reply->revision = index->revision;
}

static struct Reply historical_record(const uint8_t *history,
                                      struct Reply current, uint8_t key,
                                      uint8_t age)
{
    if (age == 0)
        return current;
    const size_t row = history_row(key);
    if (age > history[row])
        return fail(MISSING);
    const size_t i = row + 1 + 2 * ((size_t)age - 1);
    const uint8_t tag = history[i];
    if (tag == 0)
        return fail(MISSING);
    return (struct Reply){
        .status = OK, .record = {.key = key, .tag = (uint8_t)(tag - 1),
                                  .value = history[i + 1]}
    };
}

static uint8_t frame_status(const struct Frame *frame, uint8_t revision)
{
    if (frame->mode > RESTORE || frame->count > FRAME_SLOTS || frame->options > 1)
        return INVALID;
    if ((frame->mode == SAVE || frame->mode == RESTORE)
        && (frame->count != 0 || frame->expected_revision >= CHECKPOINT_COUNT
            || frame->options != 0))
        return INVALID;
    if (frame->mode == GUARDED && frame->expected_revision / SLOTS >= HISTORY_DEPTH)
        return INVALID;
    if (frame->mode == DIRECT && frame->count != 1)
        return INVALID;
    if (frame->mode == COMPARE && frame->expected_revision != revision)
        return CONFLICT;
    return OK;
}

static bool reads_only(const struct Frame *frame)
{
    for (size_t slot = 0; slot < frame->count; ++slot) {
        if (!is_query(classify(frame->commands[slot].opcode)))
            return false;
    }
    return true;
}

static bool tolerated_missing(const struct Frame *frame, struct Reply reply,
                              struct Classification type)
{
    return frame->options == 1 && is_query(type) && reply.status == MISSING;
}

static void record_commit(struct Index *index, struct FrameReply *reply,
                          uint8_t writes_count)
{
    if (writes_count == 0)
        return;

    index->revision = (uint8_t)(index->revision + 1U);
    reply->revision = index->revision;
    reply->committed_writes = writes_count;
}

static void dispatch_direct(struct Index *index, const struct Frame *frame,
                            struct FrameReply *reply)
{
    const struct Command command = frame->commands[0];
    const struct Classification type = classify(command.opcode);
    const struct CommandPlan plan = plan_command(&index->live, command, type);

    if (plan.writes == WRITE_NONE) {
        record_attempt(reply, plan.reply);
        reply->status = plan.reply.status;
        return;
    }

    const enum WriteMask selection = type.kind == CROSS_MUTATION
        ? WRITE_BOTH
        : plan.writes;
    struct Owners prepared;
    if (!stage_owners(&prepared, &index->live, selection)) {
        record_attempt(reply, fail(NO_MEMORY));
        reply->status = NO_MEMORY;
        return;
    }

    apply_plan(&prepared, &plan);
    finish_owners(&index->live, &prepared, plan.writes);
    record_attempt(reply, plan.reply);
    record_commit(index, reply, 1);
}

static void dispatch_read(const struct Index *index, const struct Frame *frame,
                          struct FrameReply *reply)
{
    if (!reads_only(frame)) {
        reply->status = INVALID;
        return;
    }

    for (size_t slot = 0; slot < frame->count; ++slot) {
        const struct Command command = frame->commands[slot];
        const struct Classification type = classify(command.opcode);
        const struct CommandPlan plan = plan_command(&index->live, command, type);
        record_attempt(reply, plan.reply);
        if (plan.reply.status == OK || tolerated_missing(frame, plan.reply, type))
            continue;

        reply->status = plan.reply.status;
        return;
    }
}

static struct Dispatch dispatch_prepared(const struct Frame *frame,
                                         struct Owners *prepared,
                                         struct FrameReply *reply)
{
    struct Dispatch result = {0};
    for (size_t slot = 0; slot < frame->count; ++slot) {
        const struct Command command = frame->commands[slot];
        const struct Classification type = classify(command.opcode);
        const struct CommandPlan plan = plan_command(prepared, command, type);
        record_attempt(reply, plan.reply);

        if (plan.reply.status != OK) {
            if (tolerated_missing(frame, plan.reply, type))
                continue;

            reply->status = plan.reply.status;
            return result;
        }

        if (plan.writes != WRITE_NONE) {
            apply_plan(prepared, &plan);
            result.writes |= plan.writes;
            result.writes_count++;
        }
    }
    return result;
}

static bool guard_passes(enum WriteMask writes,
                         const struct Owners *before,
                         uint8_t key,
                         const struct Owners *after, const uint8_t *history)
{
    const uint8_t age = (uint8_t)(key / SLOTS);
    key = (uint8_t)(key % SLOTS);
    const struct Reply current = lookup_key(&before->banks[BANK_A], key);
    const struct Reply anchor = historical_record(history, current, key, age);
    const struct Reply target = lookup_key(&after->banks[BANK_B], key);
    const struct Reply after_a = lookup_key(&after->banks[BANK_A], key);
    return writes == WRITE_BOTH
        && lookup_key(&before->banks[BANK_B], key).status == MISSING
        && anchor.status == OK && target.status == OK && anchor.record.value == target.record.value
        && current.status == OK && after_a.status == OK && current.record.value == after_a.record.value && current.record.tag == after_a.record.tag
        && anchor.record.tag == target.record.tag;
}

static void dispatch_transaction(struct Index *index,
                                 const struct Frame *frame,
                                 struct FrameReply *reply, uint8_t *history)
{
    struct Owners prepared;
    if (!stage_owners(&prepared, &index->live, WRITE_BOTH)) {
        reply->status = NO_MEMORY;
        return;
    }

    const struct Dispatch execution = dispatch_prepared(frame, &prepared, reply);
    if (reply->status != OK || frame->mode == PREVIEW) {
        release_owners(&prepared);
        return;
    }

    if (frame->mode == GUARDED && !guard_passes(execution.writes, &index->live, frame->expected_revision, &prepared, history)) {
        reply->status = CONFLICT;
        release_owners(&prepared);
        return;
    }

    if (frame->mode == GUARDED) {
        uint8_t *pending = calloc(PRIMARY_BYTES, 1);
        if (pending == NULL) {
            reply->status = NO_MEMORY;
            release_owners(&prepared);
            return;
        }
        memcpy(pending, index->live.banks[BANK_A].primary, PRIMARY_BYTES);
        remember_published(&prepared.banks[BANK_A], history, pending);
        free(pending);
    }

    finish_owners(&index->live, &prepared, execution.writes);
    record_commit(index, reply, execution.writes_count);
}

static struct FrameReply run_frame(struct Index *index, const struct Frame *frame,
                                  uint8_t *history, uint8_t *checkpoints)
{
    struct FrameReply reply = {
        .status = frame_status(frame, index->revision),
        .revision = index->revision
    };
    if (reply.status != OK)
        return reply;

    /* Checkpoint frames have zero commands and must precede the empty shortcut. */
    if (frame->mode == SAVE) {
        save_checkpoint(checkpoints, frame->expected_revision, &index->live);
        return reply;
    }
    if (frame->mode == RESTORE) {
        restore_checkpoint(index, history, checkpoints,
                           frame->expected_revision, &reply);
        return reply;
    }
    if (frame->count == 0)
        return reply;

    switch (frame->mode) {
    case DIRECT:
        dispatch_direct(index, frame, &reply);
        break;
    case READ:
        dispatch_read(index, frame, &reply);
        break;
    case ATOMIC:
    case COMPARE:
    case PREVIEW:
    case GUARDED:
        dispatch_transaction(index, frame, &reply, history);
        break;
    case SAVE:
    case RESTORE:
        break; /* Handled before the empty-frame shortcut. */
    }
    return reply;
}

static void dispatch_batch(struct Index *index, const uint8_t *commands,
                           size_t size, uint8_t *results, uint8_t *history,
                           uint8_t *checkpoints)
{
    for (size_t offset = 0; offset < size; offset += FRAME_BYTES) {
        const struct Frame frame = decode_frame(commands + offset);
        /* Guarded commits and restores record their own history before adoption;
           saves never change the live index or history. */
        const bool batch_records = frame.mode != GUARDED
            && frame.mode != SAVE && frame.mode != RESTORE;
        if (batch_records)
            capture_pre_frame(&index->live.banks[BANK_A], history);
        const struct FrameReply reply = run_frame(index, &frame, history,
                                                  checkpoints);
        if (batch_records)
            remember_published(&index->live.banks[BANK_A], history, history);
        publish_frame(results + offset, &reply);
    }
}

int32_t run_index(const uint8_t *commands, size_t n, uint8_t *results, size_t cap)
{
    if (n > MAX_INPUT_BYTES || n % FRAME_BYTES != 0 || cap < n)
        return INVALID;
    if (n == 0)
        return OK;

    struct Index index = {0};
    if (!allocate_owners(&index.live, WRITE_BOTH))
        return NO_MEMORY;

    uint8_t *history = calloc(HISTORY_BYTES, 1);
    if (history == NULL) {
        release_owners(&index.live);
        return NO_MEMORY;
    }
    uint8_t *checkpoints = calloc(CHECKPOINT_BYTES, 1);
    if (checkpoints == NULL) {
        free(history);
        release_owners(&index.live);
        return NO_MEMORY;
    }

    dispatch_batch(&index, commands, n, results, history, checkpoints);
    free(checkpoints);
    free(history);
    release_owners(&index.live);
    return OK;
}
