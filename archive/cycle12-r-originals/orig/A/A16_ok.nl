struct Point { x: i32, y: i32 }

fn point_x(p: Point) -> i32 { p@x }

export(c) fn abscissa(x: i32, y: i32) -> i32 { point_x(Point { x: x, y: y }) }
