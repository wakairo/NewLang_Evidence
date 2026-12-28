struct Cell {
    kind: u8,
    number: i64,
    first_step: usize,
    step_count: usize,
    error: u8,
    waiting: usize
}

struct Step {
    code: u8,
    number: i64,
    row: usize,
    column: usize,
    last_row: usize,
    last_column: usize
}

struct Sheet {
    cells: HeapArray<Cell>,
    rows: usize,
    columns: usize,
    steps: HeapArray<Step>,
    step_count: usize,
    order: HeapArray<usize>,
    ordered: usize,
    stack: HeapArray<i64>
}

struct Corner {
    row: usize,
    column: usize,
    after: usize
}

struct Area {
    row: usize,
    column: usize,
    last_row: usize,
    last_column: usize
}

struct Cursor {
    at: usize,
    steps: usize
}

sum CellError {
    BadFormula,
    BadReference,
    Circular,
    DivideByZero,
    Overflow,
}

sum CellValue {
    Empty,
    Number(i64),
    Failed(CellError),
}

sum Entered {
    Accepted,
    OutsideSheet,
    NoRoom,
}

fn error_code(error: CellError) -> u8 {
    match error {
        BadFormula => { u8(1) },
        BadReference => { u8(2) },
        Circular => { u8(3) },
        DivideByZero => { u8(4) },
        Overflow => { u8(5) },
    }
}

fn error_from(code: u8) -> CellError {
    if (code == u8(1)) { return CellError::BadFormula; } else { };
    if (code == u8(2)) { return CellError::BadReference; } else { };
    if (code == u8(3)) { return CellError::Circular; } else { };
    if (code == u8(4)) { return CellError::DivideByZero; } else { };
    CellError::Overflow
}

fn kind_empty() -> u8 { u8(0) }

fn kind_number() -> u8 { u8(1) }

fn kind_formula() -> u8 { u8(2) }

fn step_push() -> u8 { u8(1) }

fn step_cell() -> u8 { u8(2) }

fn step_add() -> u8 { u8(3) }

fn step_subtract() -> u8 { u8(4) }

fn step_multiply() -> u8 { u8(5) }

fn step_divide() -> u8 { u8(6) }

fn step_sum() -> u8 { u8(7) }

fn step_max() -> u8 { u8(8) }

fn open_sheet(rows: usize, columns: usize, step_limit: usize) -> Option<Sheet> {
    if (rows > usize(1000) || columns > usize(26)) {
        return Option<Sheet>::None;
    } else {
    };
    let size = rows * columns;
    match try_heap_array<Cell>(size) {
        None => { Option<Sheet>::None },
        Some(cells) => {
            match try_heap_array<Step>(step_limit) {
                None => {
                    release_heap(cells);
                    Option<Sheet>::None
                },
                Some(steps) => {
                    match try_heap_array<usize>(size) {
                        None => {
                            release_heap(cells);
                            release_heap(steps);
                            Option<Sheet>::None
                        },
                        Some(order) => {
                            match try_heap_array<i64>(usize(32)) {
                                None => {
                                    release_heap(cells);
                                    release_heap(steps);
                                    release_heap(order);
                                    Option<Sheet>::None
                                },
                                Some(stack) => {
                                    Option<Sheet>::Some(Sheet {
                                        cells: cells,
                                        rows: rows,
                                        columns: columns,
                                        steps: steps,
                                        step_count: usize(0),
                                        order: order,
                                        ordered: usize(0),
                                        stack: stack
                                    })
                                },
                            }
                        },
                    }
                },
            }
        },
    }
}

fn close_sheet(sheet: Sheet) -> unit {
    let Sheet { cells, rows, columns, steps, step_count, order, ordered, stack } = sheet;
    release_heap(cells);
    release_heap(steps);
    release_heap(order);
    release_heap(stack)
}

fn cell_index(sheet: ref<read,Sheet>, row: usize, column: usize) -> Option<usize> {
    let rows = read(sheet@rows);
    let columns = read(sheet@columns);
    if (row >= rows || column >= columns || rows > usize(1000) || columns > usize(26)) {
        return Option<usize>::None;
    } else {
    };
    let at = row * columns + column;
    if (at < len(array_span(sheet@cells))) { Option<usize>::Some(at) } else { Option<usize>::None }
}

fn add(a: i64, b: i64) -> Option<i64> {
    if (b >= i64(0)) {
        if (a <= i64(9223372036854775807) - b) { Option<i64>::Some(a + b) } else { Option<i64>::None }
    } else {
        if (a >= i64(-9223372036854775808) - b) { Option<i64>::Some(a + b) } else { Option<i64>::None }
    }
}

fn subtract(a: i64, b: i64) -> Option<i64> {
    if (b >= i64(0)) {
        if (a >= i64(-9223372036854775808) + b) { Option<i64>::Some(a - b) } else { Option<i64>::None }
    } else {
        if (a <= i64(9223372036854775807) + b) { Option<i64>::Some(a - b) } else { Option<i64>::None }
    }
}

fn multiply(a: i64, b: i64) -> Option<i64> {
    let limit = i64(2000000000);
    if (a >= i64(0) - limit && a <= limit && b >= i64(0) - limit && b <= limit) {
        Option<i64>::Some(a * b)
    } else {
        Option<i64>::None
    }
}

fn divide(a: i64, b: i64) -> Result<i64,CellError> {
    if (b == i64(0)) {
        return Result<i64,CellError>::Err(CellError::DivideByZero);
    } else {
    };
    if (a == i64(-9223372036854775808) && b == i64(-1)) {
        Result<i64,CellError>::Err(CellError::Overflow)
    } else {
        Result<i64,CellError>::Ok(a / b)
    }
}

fn byte_at(text: span<read,u8>, at: usize) -> u8 {
    if (at < len(text)) { read(element(text, at)) } else { u8(0) }
}

fn is_digit(c: u8) -> bool {
    c >= u8(48) && c <= u8(57)
}

fn is_capital(c: u8) -> bool {
    c >= u8(65) && c <= u8(90)
}

fn digits_end(text: span<read,u8>, start: usize) -> usize {
    loop (i = start) {
        if (i < len(text)) {
            if (is_digit(read(element(text, i)))) {
                continue(i + usize(1));
            } else {
                return i;
            }
        } else {
            return i;
        }
    }
}

fn digits_value(digits: span<read,u8>) -> Option<i64> {
    if (len(digits) == usize(0)) {
        return Option<i64>::None;
    } else {
    };
    loop (i = usize(0), value = i64(0)) {
        if (i < len(digits)) {
            let c = read(element(digits, i));
            if (c < u8(48) || c > u8(57)) {
                return Option<i64>::None;
            } else {
            };
            if (value < i64(0) || value > i64(922337203685477580)) {
                return Option<i64>::None;
            } else {
            };
            match add(value * i64(10), i64(c - u8(48))) {
                None => { return Option<i64>::None; },
                Some(next) => { continue(i + usize(1), next); },
            }
        } else {
            return Option<i64>::Some(value);
        }
    }
}

fn blank_step(code: u8) -> Step {
    Step {
        code: code,
        number: i64(0),
        row: usize(0),
        column: usize(0),
        last_row: usize(0),
        last_column: usize(0)
    }
}

fn area_step(code: u8, area: Area) -> Step {
    Step {
        code: code,
        number: i64(0),
        row: area@row,
        column: area@column,
        last_row: area@last_row,
        last_column: area@last_column
    }
}

fn emit(steps: span<write,Step>, used: usize, step: Step, at: usize) -> Option<Cursor> {
    if (used < len(steps)) {
        store(element(steps, used), step);
        Option<Cursor>::Some(Cursor { at: at, steps: used + usize(1) })
    } else {
        Option<Cursor>::None
    }
}

fn parse_corner(text: span<read,u8>, at: usize) -> Option<Corner> {
    let letter = byte_at(text, at);
    if (!is_capital(letter) || letter < u8(65) || at >= len(text)) {
        return Option<Corner>::None;
    } else {
    };
    let start = at + usize(1);
    let end = digits_end(text, start);
    if (start > len(text) || end > len(text) || end <= start) {
        return Option<Corner>::None;
    } else {
    };
    match digits_value(subspan(text, start, end - start)) {
        None => { Option<Corner>::None },
        Some(row) => {
            if (row >= i64(1) && row <= i64(100000)) {
                Option<Corner>::Some(Corner {
                    row: usize(row - i64(1)),
                    column: usize(letter - u8(65)),
                    after: end
                })
            } else {
                Option<Corner>::None
            }
        },
    }
}

fn word_sum() -> Array<u8,4> {
    Array<u8,4>{
        u8(83), u8(85), u8(77), u8(40)
    }
}
fn word_max() -> Array<u8,4> {
    Array<u8,4>{
        u8(77), u8(65), u8(88), u8(40)
    }
}

fn starts_with(text: span<read,u8>, at: usize, word: span<read,u8>) -> bool {
    if (at > len(text)) {
        return false;
    } else {
    };
    if (len(word) > len(text) - at) {
        return false;
    } else {
    };
    let here = subspan(text, at, len(word));
    loop (i = usize(0)) {
        if (i < len(word) && i < len(here)) {
            if (read(element(here, i)) == read(element(word, i))) {
                continue(i + usize(1));
            } else {
                return false;
            }
        } else {
            return true;
        }
    }
}

fn function_step(text: span<read,u8>, at: usize) -> Option<u8> {
    let sum_word = word_sum();
    if (loan_read(sum_word) { |r| starts_with(text, at, array_span(r)) }) {
        return Option<u8>::Some(step_sum());
    } else {
    };
    let max_word = word_max();
    if (loan_read(max_word) { |r| starts_with(text, at, array_span(r)) }) {
        Option<u8>::Some(step_max())
    } else {
        Option<u8>::None
    }
}

fn parse_area(text: span<read,u8>, at: usize, steps: span<write,Step>, used: usize, code: u8) -> Option<Cursor> {
    let first = match parse_corner(text, at) {
        None => { return Option<Cursor>::None; },
        Some(corner) => { corner },
    };
    if (byte_at(text, first@after) != u8(58) || first@after >= len(text)) {
        return Option<Cursor>::None;
    } else {
    };
    let last = match parse_corner(text, first@after + usize(1)) {
        None => { return Option<Cursor>::None; },
        Some(corner) => { corner },
    };
    if (byte_at(text, last@after) != u8(41) || last@after >= len(text)) {
        return Option<Cursor>::None;
    } else {
    };
    if (last@row < first@row || last@column < first@column) {
        return Option<Cursor>::None;
    } else {
    };
    let area = Area {
        row: first@row,
        column: first@column,
        last_row: last@row,
        last_column: last@column
    };
    emit(steps, used, area_step(code, area), last@after + usize(1))
}

fn parse_number(text: span<read,u8>, at: usize, steps: span<write,Step>, used: usize) -> Option<Cursor> {
    let end = digits_end(text, at);
    if (at > end || end > len(text)) {
        return Option<Cursor>::None;
    } else {
    };
    match digits_value(subspan(text, at, end - at)) {
        None => { Option<Cursor>::None },
        Some(value) => {
            let step = Step {
                code: step_push(),
                number: value,
                row: usize(0),
                column: usize(0),
                last_row: usize(0),
                last_column: usize(0)
            };
            emit(steps, used, step, end)
        },
    }
}

fn parse_factor(text: span<read,u8>, at: usize, steps: span<write,Step>, used: usize, depth: u32) -> Option<Cursor> {
    if (depth == u32(0) || at >= len(text)) {
        return Option<Cursor>::None;
    } else {
    };
    let c = read(element(text, at));
    if (is_digit(c)) {
        return parse_number(text, at, steps, used);
    } else {
    };
    if (c == u8(40)) {
        let inner = match parse_sum(text, at + usize(1), steps, used, depth - u32(1)) {
            None => { return Option<Cursor>::None; },
            Some(cursor) => { cursor },
        };
        return if (byte_at(text, inner@at) == u8(41) && inner@at < len(text)) {
            Option<Cursor>::Some(Cursor { at: inner@at + usize(1), steps: inner@steps })
        } else {
            Option<Cursor>::None
        };
    } else {
    };
    match function_step(text, at) {
        Some(code) => {
            if (at <= usize(1000000)) {
                parse_area(text, at + usize(4), steps, used, code)
            } else {
                Option<Cursor>::None
            }
        },
        None => {
            match parse_corner(text, at) {
                None => { Option<Cursor>::None },
                Some(corner) => {
                    let area = Area {
                        row: corner@row,
                        column: corner@column,
                        last_row: corner@row,
                        last_column: corner@column
                    };
                    emit(steps, used, area_step(step_cell(), area), corner@after)
                },
            }
        },
    }
}

fn parse_product(text: span<read,u8>, at: usize, steps: span<write,Step>, used: usize, depth: u32) -> Option<Cursor> {
    let first = match parse_factor(text, at, steps, used, depth) {
        None => { return Option<Cursor>::None; },
        Some(cursor) => { cursor },
    };
    loop (left = first) {
        let sign = byte_at(text, left@at);
        let is_operator = sign == u8(42) || sign == u8(47);
        if (!is_operator || left@at >= len(text)) {
            return Option<Cursor>::Some(left);
        } else {
        };
        let right = match parse_factor(text, left@at + usize(1), steps, left@steps, depth) {
            None => { return Option<Cursor>::None; },
            Some(cursor) => { cursor },
        };
        let code = if (sign == u8(42)) { step_multiply() } else { step_divide() };
        match emit(steps, right@steps, blank_step(code), right@at) {
            None => { return Option<Cursor>::None; },
            Some(next) => { continue(next); },
        }
    }
}

fn parse_sum(text: span<read,u8>, at: usize, steps: span<write,Step>, used: usize, depth: u32) -> Option<Cursor> {
    let first = match parse_product(text, at, steps, used, depth) {
        None => { return Option<Cursor>::None; },
        Some(cursor) => { cursor },
    };
    loop (left = first) {
        let sign = byte_at(text, left@at);
        let is_operator = sign == u8(43) || sign == u8(45);
        if (!is_operator || left@at >= len(text)) {
            return Option<Cursor>::Some(left);
        } else {
        };
        let right = match parse_product(text, left@at + usize(1), steps, left@steps, depth) {
            None => { return Option<Cursor>::None; },
            Some(cursor) => { cursor },
        };
        let code = if (sign == u8(43)) { step_add() } else { step_subtract() };
        match emit(steps, right@steps, blank_step(code), right@at) {
            None => { return Option<Cursor>::None; },
            Some(next) => { continue(next); },
        }
    }
}

fn plain_number(text: span<read,u8>) -> Option<i64> {
    if (byte_at(text, usize(0)) == u8(45) && len(text) > usize(0)) {
        match digits_value(subspan(text, usize(1), len(text) - usize(1))) {
            None => { Option<i64>::None },
            Some(value) => { subtract(i64(0), value) },
        }
    } else {
        digits_value(text)
    }
}

fn blank_cell() -> Cell {
    Cell {
        kind: kind_empty(),
        number: i64(0),
        first_step: usize(0),
        step_count: usize(0),
        error: u8(0),
        waiting: usize(0)
    }
}

fn failed_cell(error: CellError) -> Cell {
    Cell {
        kind: kind_formula(),
        number: i64(0),
        first_step: usize(0),
        step_count: usize(0),
        error: error_code(error),
        waiting: usize(0)
    }
}

fn next_formula(cells: span<read,Cell>, from: usize) -> Option<usize> {
    let none = Option<usize>::None;
    loop (i = usize(0), best = none) {
        if (i >= len(cells)) {
            return best;
        } else {
        };
        let cell = read(element(cells, i));
        let candidate = cell@step_count > usize(0) && cell@first_step >= from;
        let better = match best {
            None => { candidate },
            Some(at) => {
                if (at < len(cells)) {
                    let known = read(element(cells, at));
                    candidate && cell@first_step < known@first_step
                } else {
                    candidate
                }
            },
        };
        if (better) {
            continue(i + usize(1), Option<usize>::Some(i));
        } else {
            continue(i + usize(1), best);
        }
    }
}

fn compact_steps(sheet: ref<write,Sheet>) -> unit {
    let cells = array_span(sheet@cells);
    let steps = array_span(sheet@steps);
    let used = loop (from = usize(0), filled = usize(0)) {
        let at = match next_formula(cells, from) {
            None => { break filled; },
            Some(found) => { found },
        };
        if (at >= len(cells)) {
            break filled;
        } else {
        };
        let place = element(cells, at);
        let start = read(place@first_step);
        let count = read(place@step_count);
        if (start > len(steps) || filled > start) {
            break filled;
        } else {
        };
        if (count > len(steps) - start || count > len(steps) - filled) {
            break filled;
        } else {
        };
        copy_elements(subspan(steps, filled, count), subspan(steps, start, count));
        store(place@first_step, filled);
        continue(start + count, filled + count);
    };
    store(sheet@step_count, used);
}

fn step_room(sheet: ref<read,Sheet>) -> usize {
    let size = len(array_span(sheet@steps));
    let used = read(sheet@step_count);
    if (used <= size) { size - used } else { usize(0) }
}

fn enter_formula(sheet: ref<write,Sheet>, place: ref<write,Cell>, text: span<read,u8>) -> Entered {
    if (step_room(sheet) < len(text)) {
        compact_steps(sheet);
    } else {
    };
    if (step_room(sheet) < len(text)) {
        return Entered::NoRoom;
    } else {
    };
    let used = read(sheet@step_count);
    let steps = array_span(sheet@steps);
    match parse_sum(text, usize(1), steps, used, u32(20)) {
        None => { store(place, failed_cell(CellError::BadFormula)) },
        Some(cursor) => {
            if (cursor@at == len(text) && cursor@steps >= used) {
                store(place, Cell {
                    kind: kind_formula(),
                    number: i64(0),
                    first_step: used,
                    step_count: cursor@steps - used,
                    error: u8(0),
                    waiting: usize(0)
                });
                store(sheet@step_count, cursor@steps);
            } else {
                store(place, failed_cell(CellError::BadFormula));
            };
        },
    };
    Entered::Accepted
}

fn enter(sheet: ref<write,Sheet>, row: usize, column: usize, text: span<read,u8>) -> Entered {
    let at = match cell_index(sheet, row, column) {
        None => { return Entered::OutsideSheet; },
        Some(found) => { found },
    };
    let cells = array_span(sheet@cells);
    if (at >= len(cells)) {
        return Entered::OutsideSheet;
    } else {
    };
    let place = element(cells, at);
    store(place, blank_cell());
    if (len(text) == usize(0)) {
        return Entered::Accepted;
    } else {
    };
    if (byte_at(text, usize(0)) == u8(61)) {
        return enter_formula(sheet, place, text);
    } else {
    };
    match plain_number(text) {
        None => { store(place, failed_cell(CellError::BadFormula)) },
        Some(value) => {
            store(place@kind, kind_number());
            store(place@number, value);
        },
    };
    Entered::Accepted
}

fn step_uses(step: Step, row: usize, column: usize) -> bool {
    if (step@code != step_cell() && step@code != step_sum() && step@code != step_max()) {
        false
    } else {
        row >= step@row && row <= step@last_row && column >= step@column && column <= step@last_column
    }
}

fn count_uses(steps: span<read,Step>, row: usize, column: usize) -> usize {
    loop (i = usize(0), uses = usize(0)) {
        if (i < len(steps) && uses < len(steps)) {
            if (step_uses(read(element(steps, i)), row, column)) {
                continue(i + usize(1), uses + usize(1));
            } else {
                continue(i + usize(1), uses);
            }
        } else {
            return uses;
        }
    }
}

fn uses_between(sheet: ref<read,Sheet>, user: Cell, used_at: usize) -> usize {
    let steps = array_span(sheet@steps);
    let columns = read(sheet@columns);
    let start = user@first_step;
    let count = user@step_count;
    if (columns == usize(0) || start > len(steps)) {
        return usize(0);
    } else {
    };
    if (count > len(steps) - start) {
        return usize(0);
    } else {
    };
    count_uses(subspan(steps, start, count), used_at / columns, used_at % columns)
}

fn push_order(sheet: ref<write,Sheet>, at: usize) -> unit {
    let order = array_span(sheet@order);
    let ordered = read(sheet@ordered);
    if (ordered < len(order)) {
        store(element(order, ordered), at);
        store(sheet@ordered, ordered + usize(1));
    } else {
    };
}

fn count_waiting(sheet: ref<read,Sheet>, user: Cell) -> usize {
    let cells = array_span(sheet@cells);
    loop (i = usize(0), waiting = usize(0)) {
        if (i >= len(cells)) {
            return waiting;
        } else {
        };
        let cell = read(element(cells, i));
        if (cell@kind == kind_formula()) {
            let uses = uses_between(sheet, user, i);
            if (uses <= usize(1000000) && waiting <= usize(1000000000)) {
                continue(i + usize(1), waiting + uses);
            } else {
                return waiting;
            }
        } else {
            continue(i + usize(1), waiting);
        }
    }
}

fn prepare(sheet: ref<write,Sheet>) -> unit {
    let cells = array_span(sheet@cells);
    store(sheet@ordered, usize(0));
    loop (i = usize(0)) {
        if (i >= len(cells)) {
            break unit;
        } else {
        };
        let place = element(cells, i);
        let cell = read(place);
        if (cell@kind == kind_formula()) {
            let waiting = count_waiting(sheet, cell);
            store(place@waiting, waiting);
            if (waiting == usize(0)) {
                push_order(sheet, i);
            } else {
            };
        } else {
        };
        continue(i + usize(1));
    }
}

fn release_users(sheet: ref<write,Sheet>, done: usize) -> unit {
    let cells = array_span(sheet@cells);
    loop (i = usize(0)) {
        if (i >= len(cells)) {
            break unit;
        } else {
        };
        let place = element(cells, i);
        let user = read(place);
        let uses = if (user@kind == kind_formula()) { uses_between(sheet, user, done) } else { usize(0) };
        if (uses > usize(0) && uses <= user@waiting) {
            let left = user@waiting - uses;
            store(place@waiting, left);
            if (left == usize(0)) {
                push_order(sheet, i);
            } else {
            };
        } else {
        };
        continue(i + usize(1));
    }
}

fn value_of(cell: Cell) -> CellValue {
    if (cell@kind == kind_empty()) {
        return CellValue::Empty;
    } else {
    };
    if (cell@error != u8(0)) {
        CellValue::Failed(error_from(cell@error))
    } else {
        CellValue::Number(cell@number)
    }
}

fn value_at(sheet: ref<read,Sheet>, row: usize, column: usize) -> CellValue {
    match cell_index(sheet, row, column) {
        None => { CellValue::Failed(CellError::BadReference) },
        Some(at) => {
            let cells = array_span(sheet@cells);
            if (at < len(cells)) {
                value_of(read(element(cells, at)))
            } else {
                CellValue::Failed(CellError::BadReference)
            }
        },
    }
}

fn combine(code: u8, so_far: Option<i64>, value: i64) -> Option<i64> {
    match so_far {
        None => { Option<i64>::Some(value) },
        Some(old) => {
            if (code == step_sum()) {
                add(old, value)
            } else {
                if (value > old) { Option<i64>::Some(value) } else { Option<i64>::Some(old) }
            }
        },
    }
}

fn area_value(sheet: ref<read,Sheet>, step: Step) -> Result<i64,CellError> {
    let nothing = Option<i64>::None;
    loop (row = step@row, column = step@column, so_far = nothing) {
        if (row > step@last_row || row > usize(1000000)) {
            return match so_far {
                None => { Result<i64,CellError>::Ok(i64(0)) },
                Some(value) => { Result<i64,CellError>::Ok(value) },
            };
        } else {
        };
        if (column > step@last_column || column > usize(1000000)) {
            continue(row + usize(1), step@column, so_far);
        } else {
        };
        match value_at(sheet, row, column) {
            Empty => { continue(row, column + usize(1), so_far); },
            Failed(error) => { return Result<i64,CellError>::Err(error); },
            Number(value) => {
                match combine(step@code, so_far, value) {
                    None => { return Result<i64,CellError>::Err(CellError::Overflow); },
                    Some(next) => { continue(row, column + usize(1), Option<i64>::Some(next)); },
                }
            },
        }
    }
}

fn compute(code: u8, a: i64, b: i64) -> Result<i64,CellError> {
    if (code == step_divide()) {
        return divide(a, b);
    } else {
    };
    let result = if (code == step_add()) {
        add(a, b)
    } else {
        if (code == step_subtract()) { subtract(a, b) } else { multiply(a, b) }
    };
    match result {
        None => { Result<i64,CellError>::Err(CellError::Overflow) },
        Some(value) => { Result<i64,CellError>::Ok(value) },
    }
}

fn operand(sheet: ref<read,Sheet>, step: Step) -> Result<i64,CellError> {
    if (step@code == step_push()) {
        return Result<i64,CellError>::Ok(step@number);
    } else {
    };
    if (step@code == step_cell()) {
        match value_at(sheet, step@row, step@column) {
            Empty => { Result<i64,CellError>::Ok(i64(0)) },
            Number(value) => { Result<i64,CellError>::Ok(value) },
            Failed(error) => { Result<i64,CellError>::Err(error) },
        }
    } else {
        area_value(sheet, step)
    }
}

fn is_operand(code: u8) -> bool {
    code == step_push() || code == step_cell() || code == step_sum() || code == step_max()
}

fn evaluate(sheet: ref<read,Sheet>, steps: span<read,Step>, stack: span<write,i64>) -> Result<i64,CellError> {
    loop (i = usize(0), depth = usize(0)) {
        if (i >= len(steps)) {
            return if (depth == usize(1) && len(stack) > usize(0)) {
                Result<i64,CellError>::Ok(read(element(stack, usize(0))))
            } else {
                Result<i64,CellError>::Err(CellError::BadFormula)
            };
        } else {
        };
        let step = read(element(steps, i));
        if (is_operand(step@code)) {
            let value = match operand(sheet, step) {
                Err(error) => { return Result<i64,CellError>::Err(error); },
                Ok(v) => { v },
            };
            if (depth < len(stack)) {
                store(element(stack, depth), value);
                continue(i + usize(1), depth + usize(1));
            } else {
                return Result<i64,CellError>::Err(CellError::BadFormula);
            }
        } else {
        };
        if (depth < usize(2) || depth > len(stack)) {
            return Result<i64,CellError>::Err(CellError::BadFormula);
        } else {
        };
        let right = read(element(stack, depth - usize(1)));
        let left = read(element(stack, depth - usize(2)));
        match compute(step@code, left, right) {
            Err(error) => { return Result<i64,CellError>::Err(error); },
            Ok(value) => {
                store(element(stack, depth - usize(2)), value);
                continue(i + usize(1), depth - usize(1));
            },
        }
    }
}

fn calculate_cell(sheet: ref<write,Sheet>, at: usize) -> unit {
    let cells = array_span(sheet@cells);
    let steps = array_span(sheet@steps);
    if (at >= len(cells)) {
        return unit;
    } else {
    };
    let place = element(cells, at);
    let cell = read(place);
    let start = cell@first_step;
    let count = cell@step_count;
    if (count == usize(0) || start > len(steps)) {
        return unit;
    } else {
    };
    if (count > len(steps) - start) {
        return unit;
    } else {
    };
    match evaluate(sheet, subspan(steps, start, count), array_span(sheet@stack)) {
        Ok(value) => {
            store(place@number, value);
            store(place@error, u8(0));
        },
        Err(error) => {
            store(place@number, i64(0));
            store(place@error, error_code(error));
        },
    }
}

fn mark_circular(sheet: ref<write,Sheet>) -> usize {
    let cells = array_span(sheet@cells);
    loop (i = usize(0), marked = usize(0)) {
        if (i >= len(cells) || marked >= len(cells)) {
            return marked;
        } else {
        };
        let place = element(cells, i);
        let cell = read(place);
        if (cell@kind == kind_formula() && cell@waiting > usize(0)) {
            store(place@number, i64(0));
            store(place@error, error_code(CellError::Circular));
            continue(i + usize(1), marked + usize(1));
        } else {
            continue(i + usize(1), marked);
        }
    }
}

fn recalculate(sheet: ref<write,Sheet>) -> usize {
    prepare(sheet);
    let order = array_span(sheet@order);
    loop (next = usize(0)) {
        if (next < read(sheet@ordered) && next < len(order)) {
            let at = read(element(order, next));
            calculate_cell(sheet, at);
            release_users(sheet, at);
            continue(next + usize(1));
        } else {
            break unit;
        }
    };
    mark_circular(sheet)
}

fn entered_code(entered: Entered) -> u8 {
    match entered {
        Accepted => { u8(0) },
        OutsideSheet => { u8(1) },
        NoRoom => { u8(2) },
    }
}

fn fill_sheet(sheet: ref<write,Sheet>, text: span<read,u8>) -> unit {
    let columns = read(sheet@columns);
    loop (start = usize(0), i = usize(0), row = usize(0), column = usize(0)) {
        if (i > len(text) || start > i || row > usize(1000) || column > usize(26)) {
            break unit;
        } else {
        };
        let c = if (i < len(text)) { read(element(text, i)) } else { u8(10) };
        if (c != u8(10) && c != u8(59)) {
            if (i < len(text)) { continue(start, i + usize(1), row, column); } else { break unit; }
        } else {
        };
        let code = entered_code(enter(sheet, row, column, subspan(text, start, i - start)));
        assert(code == u8(0));
        if (i == len(text)) {
            break unit;
        } else {
        };
        let after = i + usize(1);
        if (c == u8(59) && column < columns) {
            continue(after, after, row, column + usize(1));
        } else {
            continue(after, after, row + usize(1), usize(0));
        }
    }
}

fn sheet_text() -> Array<u8,157> {
    Array<u8,157>{
        u8(49), u8(48), u8(59), u8(61), u8(65), u8(49), u8(42), u8(50), u8(59), u8(61), u8(66), u8(52),
        u8(47), u8(65), u8(52), u8(59), u8(61), u8(68), u8(50), u8(10), u8(50), u8(48), u8(59), u8(61),
        u8(65), u8(50), u8(43), u8(66), u8(49), u8(59), u8(61), u8(77), u8(65), u8(88), u8(40), u8(65),
        u8(49), u8(58), u8(66), u8(50), u8(41), u8(59), u8(61), u8(68), u8(49), u8(43), u8(49), u8(10),
        u8(51), u8(48), u8(59), u8(61), u8(65), u8(51), u8(45), u8(59), u8(61), u8(67), u8(50), u8(45),
        u8(66), u8(52), u8(42), u8(40), u8(50), u8(43), u8(49), u8(41), u8(47), u8(55), u8(59), u8(61),
        u8(68), u8(49), u8(10), u8(59), u8(61), u8(83), u8(85), u8(77), u8(40), u8(65), u8(49), u8(58),
        u8(65), u8(52), u8(41), u8(59), u8(61), u8(90), u8(57), u8(59), u8(61), u8(67), u8(49), u8(43),
        u8(49), u8(10), u8(61), u8(57), u8(50), u8(50), u8(51), u8(51), u8(55), u8(50), u8(48), u8(51),
        u8(54), u8(56), u8(53), u8(52), u8(55), u8(55), u8(53), u8(56), u8(48), u8(55), u8(43), u8(49),
        u8(59), u8(61), u8(66), u8(51), u8(59), u8(61), u8(83), u8(85), u8(77), u8(40), u8(66), u8(49),
        u8(58), u8(66), u8(50), u8(41), u8(43), u8(77), u8(65), u8(88), u8(40), u8(65), u8(52), u8(58),
        u8(65), u8(52), u8(41), u8(59), u8(45), u8(53), u8(10), u8(61), u8(68), u8(53), u8(42), u8(68),
        u8(53)
    }
}
fn text_hundred() -> Array<u8,3> {
    Array<u8,3>{
        u8(49), u8(48), u8(48)
    }
}
fn text_seven() -> Array<u8,1> {
    Array<u8,1>{
        u8(55)
    }
}
fn text_long() -> Array<u8,14> {
    Array<u8,14>{
        u8(61), u8(67), u8(50), u8(45), u8(66), u8(52), u8(42), u8(40), u8(50), u8(43), u8(49), u8(41),
        u8(47), u8(55)
    }
}
fn text_sum() -> Array<u8,6> {
    Array<u8,6>{
        u8(61), u8(49), u8(43), u8(50), u8(43), u8(51)
    }
}

fn number(value: i64) -> CellValue { CellValue::Number(value) }

fn failed(error: CellError) -> CellValue { CellValue::Failed(error) }

fn expect(sheet: ref<read,Sheet>, row: usize, column: usize, wanted: CellValue) -> unit {
    let found = value_at(sheet, row, column);
    let same = match found {
        Empty => {
            match wanted {
                Empty => { true },
                Number(_) => { false },
                Failed(_) => { false },
            }
        },
        Number(value) => {
            match wanted {
                Empty => { false },
                Number(other) => { value == other },
                Failed(_) => { false },
            }
        },
        Failed(error) => {
            match wanted {
                Empty => { false },
                Number(_) => { false },
                Failed(other) => { error_code(error) == error_code(other) },
            }
        },
    };
    assert(same);
}

fn check_first(sheet: ref<write,Sheet>) -> unit {
    let text = sheet_text();
    loan_read(text) { |r| fill_sheet(sheet, array_span(r)) };
    let circular = recalculate(sheet);
    assert(circular == usize(3));
    let steps = read(sheet@step_count);
    assert(steps == usize(39));
    expect(sheet, usize(0), usize(0), number(i64(10)));
    expect(sheet, usize(0), usize(1), number(i64(20)));
    expect(sheet, usize(0), usize(2), failed(CellError::DivideByZero));
    expect(sheet, usize(0), usize(3), failed(CellError::Circular));
    expect(sheet, usize(1), usize(1), number(i64(40)));
    expect(sheet, usize(1), usize(2), number(i64(40)));
    expect(sheet, usize(1), usize(3), failed(CellError::Circular));
    expect(sheet, usize(2), usize(1), failed(CellError::BadFormula));
    expect(sheet, usize(2), usize(2), number(i64(15)));
    expect(sheet, usize(2), usize(3), failed(CellError::Circular));
    expect(sheet, usize(3), usize(0), CellValue::Empty);
    expect(sheet, usize(3), usize(1), number(i64(60)));
    expect(sheet, usize(3), usize(2), failed(CellError::BadReference));
    expect(sheet, usize(3), usize(3), failed(CellError::DivideByZero));
    expect(sheet, usize(4), usize(0), failed(CellError::Overflow));
    expect(sheet, usize(4), usize(1), failed(CellError::BadFormula));
    expect(sheet, usize(4), usize(2), number(i64(60)));
    expect(sheet, usize(4), usize(3), number(i64(-5)));
    expect(sheet, usize(5), usize(0), number(i64(25)));
}

fn check_changes(sheet: ref<write,Sheet>) -> unit {
    let hundred = text_hundred();
    let first = loan_read(hundred) { |r| entered_code(enter(sheet, usize(0), usize(0), array_span(r))) };
    assert(first == u8(0));
    let seven = text_seven();
    let second = loan_read(seven) { |r| entered_code(enter(sheet, usize(1), usize(3), array_span(r))) };
    assert(second == u8(0));
    let outside = loan_read(seven) { |r| entered_code(enter(sheet, usize(6), usize(0), array_span(r))) };
    assert(outside == u8(1));
    let circular = recalculate(sheet);
    assert(circular == usize(0));
    expect(sheet, usize(0), usize(1), number(i64(200)));
    expect(sheet, usize(1), usize(1), number(i64(220)));
    expect(sheet, usize(3), usize(1), number(i64(150)));
    expect(sheet, usize(1), usize(2), number(i64(220)));
    expect(sheet, usize(2), usize(2), number(i64(156)));
    expect(sheet, usize(4), usize(2), number(i64(420)));
    expect(sheet, usize(0), usize(3), number(i64(7)));
    expect(sheet, usize(2), usize(3), number(i64(7)));
}

fn check_compaction(sheet: ref<write,Sheet>) -> unit {
    let formula = text_long();
    loop (times = usize(0)) {
        if (times < usize(3)) {
            let code = loan_read(formula) { |r| entered_code(enter(sheet, usize(2), usize(2), array_span(r))) };
            assert(code == u8(0));
            continue(times + usize(1));
        } else {
            break unit;
        }
    };
    let steps = read(sheet@step_count);
    assert(steps == usize(36));
    let circular = recalculate(sheet);
    assert(circular == usize(0));
    expect(sheet, usize(2), usize(2), number(i64(156)));
    expect(sheet, usize(4), usize(2), number(i64(420)));
    expect(sheet, usize(5), usize(0), number(i64(25)));
}

fn check_no_room() -> unit {
    match open_sheet(usize(1), usize(1), usize(4)) {
        None => { unit },
        Some(sheet) => {
            let text = text_sum();
            let code = loan_write(sheet) { |w|
                loan_read(text) { |r| entered_code(enter(w, usize(0), usize(0), array_span(r))) }
            };
            assert(code == u8(2));
            close_sheet(sheet)
        },
    }
}

fn main() -> unit {
    check_no_room();
    match open_sheet(usize(6), usize(4), usize(64)) {
        None => { unit },
        Some(sheet) => {
            loan_write(sheet) { |w| check_first(w) };
            loan_write(sheet) { |w| check_changes(w) };
            loan_write(sheet) { |w| check_compaction(w) };
            close_sheet(sheet)
        },
    }
}
