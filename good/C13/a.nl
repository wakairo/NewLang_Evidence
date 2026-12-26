unchecked extern(c) fn x_probe() -> bool;
export(c) fn go(ready: bool) -> bool { ready && x_probe() }
