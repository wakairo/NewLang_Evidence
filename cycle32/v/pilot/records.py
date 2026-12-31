"""Durable run records and the shared Pank project cost ledger."""
from contextlib import contextmanager
from datetime import datetime, timezone
from decimal import Decimal
import fcntl
import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


class PilotError(Exception):
    pass


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
            os.replace(temporary, path)
            fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        finally:
            temporary.unlink(missing_ok=True)


def save(path, value):
    put(path, encode(value) + b"\n")


@contextmanager
def lock(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise PilotError("Use a regular file for the run lock and wallet.")
    with path.open("a+", encoding="utf-8") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise PilotError("Another process owns the run or wallet.") from None
        yield handle


def amount(value):
    result = Decimal(str(value))
    if not result.is_finite() or result < 0:
        raise PilotError("Invalid price, reservation or wallet amount.")
    return result


def money(value):
    return format(value, "f")


class Wallet:
    """Preserve Cycle 31's append-only row format and locking convention."""

    def __init__(self, handle):
        self.handle = handle
        self.rows = {}
        self.requests = {}
        handle.seek(0)
        for line in handle:
            if not line.endswith("\n"):
                raise PilotError("The wallet has an incomplete record.")
            self.index(json.loads(line))
        self.serial = max((int(key.rsplit("-", 1)[1]) for key in self.rows), default=0)

    def index(self, row):
        self.rows[row["id"]] = row
        if row.get("request_key"):
            self.requests[row["request_key"]] = row

    def append(self, row):
        self.handle.write(encode(row).decode() + "\n")
        self.handle.flush()
        os.fsync(self.handle.fileno())
        self.index(row)
        return row

    def used(self, test=lambda row: True):
        return sum((amount(row["usd"]) for row in self.rows.values() if test(row)), Decimal(0))

    def reserve(self, run, phase, step, request, body, model, cost):
        self.serial += 1
        return self.append({
            "id": f"V32-AssurancePilot-{self.serial}", "stage": "V32-AssurancePilot",
            "time": now(), "run": run, "phase": phase, "attempt": step,
            "request_key": request, "request_sha256": sha(body), "model": model,
            "state": "返事待ち", "usd": money(cost),
        })

    def settle(self, row, response, usd):
        usage = response["usage"]
        return self.append(row | {
            "state": "返事あり", "usd": money(usd), "response_id": response.get("id"),
            "input": usage["input_tokens"], "output": usage["output_tokens"],
            "cached": (usage.get("input_tokens_details") or {}).get("cached_tokens", 0),
            "cache_write": (usage.get("input_tokens_details") or {}).get("cache_write_tokens", 0),
            "reasoning": (usage.get("output_tokens_details") or {}).get("reasoning_tokens", 0),
        })


def cost(usage, prices):
    incoming, outgoing = usage.get("input_tokens"), usage.get("output_tokens")
    details = usage.get("input_tokens_details") or {}
    cached, written = details.get("cached_tokens", 0), details.get("cache_write_tokens", 0)
    if any(type(n) is not int or n < 0 for n in (incoming, outgoing, cached, written)):
        raise PilotError("No valid usage was recorded; retain the reservation.")
    if cached + written > incoming:
        raise PilotError("Inconsistent token records; retain the reservation.")
    rates = prices["long"] if incoming > prices["long_after"] else prices["normal"]
    counts = {"input": incoming - cached - written, "cached": cached,
              "cache_write": written, "output": outgoing}
    return sum(amount(rates[name]) * count for name, count in counts.items()) / 1_000_000
