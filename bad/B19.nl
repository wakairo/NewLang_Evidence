struct Robot {
    row: usize,
    column: usize,
    battery: u32,
    carrying: bool,
    delivered: u32,
    waits: u32,
    next_command: usize,
    last_command: usize
}

struct Cell {
    row: usize,
    column: usize
}

struct Warehouse {
    floor: HeapArray<u8>,
    occupied: HeapArray<bool>,
    robots: HeapArray<Robot>,
    robot_count: usize,
    rows: usize,
    columns: usize,
    ticks: u32
}

struct Report {
    delivered: u32,
    waits: u32,
    stranded: usize
}

sum Command {
    North,
    South,
    East,
    West,
    Pick,
    Drop,
    Rest,
}

sum Move {
    To(Cell),
    Outside,
}

sum Placed {
    Ready,
    BadPlace,
    TooMany,
}

fn wall() -> u8 { u8(35) }

fn shelf() -> u8 { u8(83) }

fn dock() -> u8 { u8(68) }

fn largest_side() -> usize { usize(1000) }

fn one_more(n: u32) -> u32 {
    if (n < u32(4294967295)) { n + u32(1) } else { n }
}

fn open_warehouse(map: span<read,u8>, rows: usize, columns: usize, robot_limit: usize) -> Option<Warehouse> {
    if (rows > largest_side() || columns > largest_side()) {
        return Option<Warehouse>::None;
    } else {
    };
    if (rows > usize(1000) || columns > usize(1000) || len(map) != rows * columns) {
        return Option<Warehouse>::None;
    } else {
    };
    match try_heap_array<u8>(len(map)) {
        None => { Option<Warehouse>::None },
        Some(floor) => {
            loan_write(floor) { |w|
                let to = array_span(w);
                if (len(to) == len(map)) { copy_elements(to, map) } else { }
            };
            match try_heap_array<bool>(len(map)) {
                None => {
                    release_heap(floor);
                    Option<Warehouse>::None
                },
                Some(occupied) => {
                    match try_heap_array<Robot>(robot_limit) {
                        None => {
                            release_heap(floor);
                            release_heap(occupied);
                            Option<Warehouse>::None
                        },
                        Some(robots) => {
                            Option<Warehouse>::Some(Warehouse {
                                floor: floor,
                                occupied: occupied,
                                robots: robots,
                                robot_count: usize(0),
                                rows: rows,
                                columns: columns,
                                ticks: u32(0)
                            })
                        },
                    }
                },
            }
        },
    }
}

fn close_warehouse(warehouse: Warehouse) -> unit {
    let Warehouse { floor, occupied, robots, robot_count, rows, columns, ticks } = warehouse;
    release_heap(floor);
    release_heap(occupied);
    release_heap(robots)
}

fn cell_index(warehouse: ref<read,Warehouse>, row: usize, column: usize) -> Option<usize> {
    let rows = read(warehouse@rows);
    let columns = read(warehouse@columns);
    if (row >= rows || column >= columns || rows > usize(1000) || columns > usize(1000)) {
        return Option<usize>::None;
    } else {
    };
    let at = row * columns + column;
    if (at < len(array_span(warehouse@floor))) { Option<usize>::Some(at) } else { Option<usize>::None }
}

fn floor_at(warehouse: ref<read,Warehouse>, row: usize, column: usize) -> u8 {
    match cell_index(warehouse, row, column) {
        None => { wall() },
        Some(at) => {
            let floor = array_span(warehouse@floor);
            if (at < len(floor)) { read(element(floor, at)) } else { wall() }
        },
    }
}

fn is_occupied(warehouse: ref<read,Warehouse>, row: usize, column: usize) -> bool {
    match cell_index(warehouse, row, column) {
        None => { true },
        Some(at) => {
            let occupied = array_span(warehouse@occupied);
            if (at < len(occupied)) { read(element(occupied, at)) } else { true }
        },
    }
}

fn set_occupied(warehouse: ref<write,Warehouse>, row: usize, column: usize, now: bool) -> unit {
    match cell_index(warehouse, row, column) {
        None => { unit },
        Some(at) => {
            let occupied = array_span(warehouse@occupied);
            if (at < len(occupied)) {
                store(element(occupied, at), now);
            } else {
            };
        },
    }
}

fn place_robot(
    warehouse: ref<write,Warehouse>,
    row: usize,
    column: usize,
    battery: u32,
    first_command: usize,
    last_command: usize
) -> Placed {
    let robots = array_span(warehouse@robots);
    let count = read(warehouse@robot_count);
    if (count >= len(robots)) {
        return Placed::TooMany;
    } else {
    };
    if (floor_at(warehouse, row, column) == wall() || is_occupied(warehouse, row, column)) {
        return Placed::BadPlace;
    } else {
    };
    store(element(robots, count), Robot {
        row: row,
        column: column,
        battery: battery,
        carrying: false,
        delivered: u32(0),
        waits: u32(0),
        next_command: first_command,
        last_command: last_command
    });
    store(warehouse@robot_count, count + usize(1));
    set_occupied(warehouse, row, column, true);
    Placed::Ready
}

fn command_from(letter: u8) -> Command {
    if (letter == u8(78)) { return Command::North; } else { };
    if (letter == u8(83)) { return Command::South; } else { };
    if (letter == u8(69)) { return Command::East; } else { };
    if (letter == u8(87)) { return Command::West; } else { };
    if (letter == u8(80)) { return Command::Pick; } else { };
    if (letter == u8(68)) { return Command::Drop; } else { };
    Command::Rest
}

fn target_cell(row: usize, column: usize, command: Command) -> Move {
    let last = usize(18446744073709551615);
    match command {
        North => {
            if (row > usize(0)) {
                Move::To(Cell { row: row - usize(1), column: column })
            } else {
                Move::Outside
            }
        },
        South => {
            if (row < last) {
                Move::To(Cell { row: row + usize(1), column: column })
            } else {
                Move::Outside
            }
        },
        East => {
            if (column < last) {
                Move::To(Cell { row: row, column: column + usize(1) })
            } else {
                Move::Outside
            }
        },
        West => {
            if (column > usize(0)) {
                Move::To(Cell { row: row, column: column - usize(1) })
            } else {
                Move::Outside
            }
        },
        Pick => { Move::Outside },
        Drop => { Move::Outside },
        Rest => { Move::Outside },
    }
}

fn move_robot(warehouse: ref<write,Warehouse>, robot: ref<write,Robot>, command: Command) -> bool {
    let row = read(robot@row);
    let column = read(robot@column);
    match target_cell(row, column, command) {
        Outside => { true },
        To(cell) => {
            let ground = floor_at(warehouse, cell@row, cell@column);
            if (ground == wall()) {
                true
            } else {
                if (is_occupied(warehouse, cell@row, cell@column)) {
                    store(robot@waits, one_more(read(robot@waits)));
                    false
                } else {
                    set_occupied(warehouse, row, column, false);
                    set_occupied(warehouse, cell@row, cell@column, true);
                    store(robot@row, cell@row);
                    store(robot@column, cell@column);
                    let battery = read(robot@battery);
                    if (battery > u32(0)) {
                        store(robot@battery, battery - u32(1));
                    } else {
                    };
                    true
                }
            }
        },
    }
}

fn pick(warehouse: ref<read,Warehouse>, robot: ref<write,Robot>) -> unit {
    if (floor_at(warehouse, read(robot@row), read(robot@column)) == shelf()) {
        store(robot@carrying, true);
    } else {
    };
}

fn drop_load(warehouse: ref<read,Warehouse>, robot: ref<write,Robot>) -> unit {
    let ground = floor_at(warehouse, read(robot@row), read(robot@column));
    let carrying = read(robot@carrying);
    if (carrying && ground == dock()) {
        store(robot@carrying, false);
        store(robot@delivered, one_more(read(robot@delivered)));
    } else {
    };
}

fn perform(warehouse: ref<write,Warehouse>, robot: ref<write,Robot>, command: Command) -> bool {
    match command {
        Pick => {
            pick(warehouse, robot);
            true
        },
        Drop => {
            drop_load(warehouse, robot);
            true
        },
        Rest => { true },
        North => { move_robot(warehouse, robot, command) },
        South => { move_robot(warehouse, robot, command) },
        East => { move_robot(warehouse, robot, command) },
        West => { move_robot(warehouse, robot, command) },
    }
}

fn step_robot(warehouse: ref<write,Warehouse>, at: usize, commands: span<read,u8>) -> bool {
    let robots = array_span(warehouse@robots);
    if (at >= len(robots)) {
        return false;
    } else {
    };
    let robot = element(robots, at);
    let next = read(robot@next_command);
    if (next >= read(robot@last_command) || next >= len(commands) || read(robot@battery) == u32(0)) {
        return false;
    } else {
    };
    if (perform(warehouse, robot, command_from(read(element(commands, next))))) {
        store(robot@next_command, next + usize(1));
    } else {
    };
    true
}

fn tick(warehouse: ref<write,Warehouse>, commands: span<read,u8>) -> bool {
    let count = read(warehouse@robot_count);
    let busy = loop (i = usize(0), any = false) {
        if (i < count) {
            let active = step_robot(warehouse, i, commands);
            continue(i + usize(1), any || active);
        } else {
            break any;
        }
    };
    if (busy) {
        store(warehouse@ticks, one_more(read(warehouse@ticks)));
    } else {
    };
    busy
}

fn run(warehouse: ref<write,Warehouse>, commands: span<read,u8>, tick_limit: u32) -> bool {
    loop (left = tick_limit) {
        if (left == u32(0)) {
            return false;
        } else {
        };
        if (tick(warehouse, commands)) {
            continue(left - u32(1));
        } else {
            return true;
        }
    }
}

fn report(warehouse: ref<read,Warehouse>, commands: span<read,u8>) -> Report {
    let robots = array_span(warehouse@robots);
    let count = read(warehouse@robot_count);
    let blank = Report { delivered: u32(0), waits: u32(0), stranded: usize(0) };
    loop (i = usize(0), so_far = blank) {
        if (i >= count || i >= len(robots)) {
            return so_far;
        } else {
        };
        let robot = read(element(robots, i));
        let unfinished = robot@next_command < robot@last_command && robot@next_command < len(commands);
        let stranded = if (unfinished && so_far@stranded < len(robots)) {
            so_far@stranded + usize(1)
        } else {
            so_far@stranded
        };
        if (so_far@delivered > u32(1000000) || so_far@waits > u32(1000000)) {
            return so_far;
        } else {
        };
        if (robot@delivered > u32(1000000) || robot@waits > u32(1000000)) {
            return so_far;
        } else {
        };
        continue(i + usize(1), Report {
            delivered: so_far@delivered + robot@delivered,
            waits: so_far@waits + robot@waits,
            stranded: stranded
        });
    }
}

fn map_text() -> Array<u8,45> {
    Array<u8,45>{
        u8(35), u8(35), u8(35), u8(35), u8(35), u8(35), u8(35), u8(35), u8(35), u8(35), u8(46), u8(46),
        u8(83), u8(46), u8(46), u8(46), u8(68), u8(35), u8(35), u8(46), u8(35), u8(35), u8(46), u8(35),
        u8(46), u8(46), u8(35), u8(35), u8(46), u8(46), u8(83), u8(46), u8(46), u8(46), u8(46), u8(35),
        u8(35), u8(35), u8(35), u8(35), u8(35), u8(35), u8(35), u8(35), u8(35)
    }
}
fn command_text() -> Array<u8,27> {
    Array<u8,27>{
        u8(69), u8(69), u8(80), u8(69), u8(69), u8(69), u8(69), u8(68), u8(82), u8(82), u8(87), u8(87),
        u8(69), u8(69), u8(80), u8(69), u8(69), u8(69), u8(69), u8(78), u8(78), u8(68), u8(83), u8(78),
        u8(78), u8(69), u8(69)
    }
}

fn placed_code(placed: Placed) -> u8 {
    match placed {
        Ready => { u8(0) },
        BadPlace => { u8(1) },
        TooMany => { u8(2) },
    }
}

fn check_placing(warehouse: ref<write,Warehouse>) -> unit {
    let first = placed_code(place_robot(warehouse, usize(1), usize(1), u32(50), usize(0), usize(12)));
    assert(first == u8(0));
    let on_wall = placed_code(place_robot(warehouse, usize(0), usize(3), u32(50), usize(0), usize(8)));
    assert(on_wall == u8(1));
    let on_robot = placed_code(place_robot(warehouse, usize(1), usize(1), u32(50), usize(0), usize(8)));
    assert(on_robot == u8(1));
    let outside = placed_code(place_robot(warehouse, usize(9), usize(1), u32(50), usize(0), usize(8)));
    assert(outside == u8(1));
    let second = placed_code(place_robot(warehouse, usize(3), usize(1), u32(50), usize(12), usize(23)));
    assert(second == u8(0));
    let third = placed_code(place_robot(warehouse, usize(2), usize(1), u32(2), usize(23), usize(27)));
    assert(third == u8(0));
    let fourth = placed_code(place_robot(warehouse, usize(3), usize(5), u32(2), usize(0), usize(1)));
    assert(fourth == u8(2));
}

fn robot_at(warehouse: ref<read,Warehouse>, at: usize) -> Option<Robot> {
    let robots = array_span(warehouse@robots);
    if (at < len(robots)) {
        Option<Robot>::Some(read(element(robots, at)))
    } else {
        Option<Robot>::None
    }
}

fn expect_robot(warehouse: ref<read,Warehouse>, at: usize, place: Cell, battery: u32) -> unit {
    match robot_at(warehouse, at) {
        None => { assert(false) },
        Some(robot) => {
            assert(robot@row == place@row);
            assert(robot@column == place@column);
            assert(robot@battery == battery);
            assert(!robot@carrying)
        },
    }
}

fn check_day(warehouse: ref<write,Warehouse>, commands: span<read,u8>) -> unit {
    let cut_short = run(warehouse, commands, u32(5));
    assert(!cut_short);
    let halfway = read(warehouse@ticks);
    assert(halfway == u32(5));
    match robot_at(warehouse, usize(0)) {
        None => { assert(false) },
        Some(robot) => {
            assert(robot@column == usize(5));
            assert(robot@carrying)
        },
    };
    let finished = run(warehouse, commands, u32(100));
    assert(finished);
    let ticks = read(warehouse@ticks);
    assert(ticks == u32(13));
    expect_robot(warehouse, usize(0), Cell { row: usize(1), column: usize(5) }, u32(42));
    expect_robot(warehouse, usize(1), Cell { row: usize(2), column: usize(7) }, u32(41));
    expect_robot(warehouse, usize(2), Cell { row: usize(1), column: usize(2) }, u32(0));
    let result = report(warehouse, commands);
    assert(result@delivered == u32(2));
    assert(result@waits == u32(2));
    assert(result@stranded == usize(1));
}

fn main() -> unit {
    let map = map_text();
    let commands = command_text();
    let wrong_size = loan_read(map) { |m| open_warehouse(array_span(m), usize(4), usize(9), usize(3)) };
    match wrong_size {
        None => { unit },
        Some(warehouse) => {
            close_warehouse(warehouse);
            assert(false)
        },
    };
    match loan_read(map) { |m| open_warehouse(array_span(m), usize(5), usize(9), usize(3)) } {
        None => { unit },
        Some(warehouse) => {
            loan_write(warehouse) { |w| check_placing(w) };
            loan_write(warehouse) { |w|
                loan_read(commands) { |c| check_day(w, array_span(c)) }
            };
            close_warehouse(warehouse);
            assert(warehouse@ticks == u32(13))
        },
    }
}
