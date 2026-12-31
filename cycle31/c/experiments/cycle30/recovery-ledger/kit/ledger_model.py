"""Immutable-at-publication model of the synthetic ledger's observable state."""
from copy import deepcopy
from dataclasses import dataclass, field
from struct import Struct

OK, BAD, MISSING, FULL, BUSY, CONFLICT, STALE, GONE = range(8)
BEGIN, SET, ADD, CLEAR, TX_READ, COMMIT, ABORT, OPEN, DROP, READ, CURSOR, MOVE, SEEK, STATS, RECEIPT, START, STEP, FINISH, CANCEL, JOB, EXPECT, PATCH, RESTORE = range(1, 24)
COMMAND = Struct("<6B2H6x")
REPLY = Struct("<4B3H")
FIELDS = {
    BEGIN: "t", SET: "lv", ADD: "lhv", CLEAR: "lh", TX_READ: "l",
    COMMIT: "t", ABORT: "", OPEN: "s", DROP: "st", READ: "slt",
    CURSOR: "slhvt", MOVE: "sd", SEEK: "sld", STATS: "", RECEIPT: "t",
    START: "t", STEP: "", FINISH: "", CANCEL: "", JOB: "", EXPECT: "lhv",
    PATCH: "lv", RESTORE: "st",
}
POINTS = {SET, TX_READ, READ, SEEK, PATCH}
RANGES = {ADD, CLEAR, CURSOR, EXPECT}
STAGED = {SET, ADD, CLEAR, EXPECT}


def command(op, *, s=0, l=0, h=0, v=0, d=0, t=0, a=0):
    return COMMAND.pack(op, s, l, h, v, d, t, a).hex()


@dataclass
class Durable:
    cells: list = field(default_factory=lambda: [0]*32)
    versions: list = field(default_factory=lambda: [0]*32)
    snapshots: list = field(default_factory=lambda: [None]*4)
    generations: list = field(default_factory=lambda: [0]*4)
    receipts: dict = field(default_factory=dict)
    revision: int = 0
    tip: int = 0
    floor: int = 0
    job: tuple | None = None


@dataclass
class Tx:
    tag: int
    revision: int
    captured: list
    ops: list = field(default_factory=list)


@dataclass
class Cursor:
    lo: int
    hi: int
    view: int
    token: int
    position: int | None = None


def keys(op, lo, hi):
    return range(lo, lo+1 if op == SET else hi)


def apply(cells, op, lo, hi, value):
    for key in keys(op, lo, hi):
        if op == SET:
            cells[key] = value
        elif op == ADD:
            cells[key] = (cells[key]+value) % 256
        elif op == CLEAR:
            cells[key] = 0


class Ledger:
    def __init__(self, stage):
        self.stage = stage
        self.live = Durable()
        self.reset()

    def reset(self):
        self.tx = None
        self.cursors = {}

    def reply(self, status=OK, key=0, value=0, count=0, tag=0, aux=0):
        return REPLY.pack(status,key,value,count,tag,self.live.revision,aux).hex()

    def durable(self, result):
        return self.reply(**result), True

    def volatile(self, **result):
        return self.reply(**result), False

    def view(self, slot, token):
        if slot == 255:
            return self.live.cells
        snapshot = self.live.snapshots[slot]
        return snapshot[0] if snapshot is not None and self.live.generations[slot] == token else None

    def step(self, raw):
        op,s,l,h,v,d,t,a=COMMAND.unpack(raw)
        if (op not in FIELDS or (op > 15 and self.stage < 2) or
                (op > 20 and self.stage < 3) or any(raw[10:]) or
                any(value and name not in FIELDS[op] for name,value in zip("slhvdta", (s,l,h,v,d,t,a))) or
                (op in POINTS and l >= 32) or (op in RANGES and not 0 <= l < h <= 32) or
                (op in {BEGIN,COMMIT,RECEIPT} and t == 0) or
                (op in {OPEN,DROP,CURSOR,MOVE,SEEK,RESTORE} and s > 3) or
                (op in {MOVE,SEEK} and d > 1) or
                (op == READ and ((s > 3 and s != 255) or (s == 255 and t))) or
                (op == CURSOR and ((v > 3 and v != 255) or (v == 255 and t)))):
            return self.volatile(status=BAD)
        state = self.live
        if op == BEGIN:
            if self.tx is not None:
                return self.volatile(status=BUSY)
            if t <= state.floor:
                return self.volatile(status=GONE)
            if t <= state.tip:
                return self.volatile(status=CONFLICT)
            self.tx=Tx(t,state.revision,state.cells.copy())
        elif op in STAGED:
            if self.tx is None:
                return self.volatile(status=MISSING)
            if len(self.tx.ops) == 8:
                return self.volatile(status=FULL)
            self.tx.ops.append((op,l,h,v))
        elif op == TX_READ:
            if self.tx is None:
                return self.volatile(status=MISSING)
            shadow=self.tx.captured.copy()
            for item in self.tx.ops:
                apply(shadow,*item)
            return self.volatile(key=l,value=shadow[l]) if shadow[l] else self.volatile(status=MISSING)
        elif op == ABORT:
            if self.tx is None:
                return self.volatile(status=MISSING)
            self.tx=None
        elif op in (COMMIT, RECEIPT):
            if t <= state.floor:
                return self.volatile(status=GONE)
            if t in state.receipts:
                return self.volatile(tag=t,aux=state.receipts[t])
            if op == RECEIPT or self.tx is None or self.tx.tag != t or not self.tx.ops:
                return self.volatile(status=MISSING)
            if len(state.receipts) == 8 or state.revision == 65535:
                return self.volatile(status=FULL)
            shadow=state.cells.copy()
            touched=set()
            for kind,lo,hi,value in self.tx.ops:
                span=list(keys(kind,lo,hi))
                if any(state.versions[key] > self.tx.revision for key in span):
                    return self.volatile(status=CONFLICT)
                if kind == EXPECT:
                    if any(shadow[key] != value for key in span):
                        return self.volatile(status=CONFLICT)
                else:
                    apply(shadow,kind,lo,hi,value)
                    touched.update(span)
            state.revision+=1
            for key in touched:
                state.versions[key]=state.revision
            state.cells=shadow
            state.tip=t
            state.receipts[t]=state.revision
            self.tx=None
            return self.durable(dict(tag=t,aux=state.revision))
        elif op == OPEN:
            if state.snapshots[s] is not None:
                return self.volatile(status=BUSY)
            if state.generations[s] == 65535:
                return self.volatile(status=FULL)
            state.generations[s]+=1
            state.snapshots[s]=(state.cells.copy(),state.tip)
            return self.durable(dict(tag=state.generations[s]))
        elif op in (DROP, RESTORE):
            saved=self.view(s,t)
            if saved is None:
                return self.volatile(status=STALE)
            if op == DROP:
                state.snapshots[s]=None
            else:
                if state.revision == 65535:
                    return self.volatile(status=FULL)
                state.revision+=1
                state.cells=saved.copy()
                state.versions=[state.revision]*32
            return self.durable({})
        elif op == READ:
            view=self.view(s,t)
            if view is None:
                return self.volatile(status=STALE)
            return self.volatile(key=l,value=view[l]) if view[l] else self.volatile(status=MISSING)
        elif op == CURSOR:
            if self.view(v,t) is None:
                return self.volatile(status=STALE)
            self.cursors[s]=Cursor(l,h,v,state.revision if v==255 else t)
        elif op in (MOVE,SEEK):
            cursor=self.cursors.get(s)
            if cursor is None:
                return self.volatile(status=MISSING)
            view=self.view(cursor.view,cursor.token)
            if view is None or (cursor.view==255 and cursor.token!=state.revision):
                return self.volatile(status=STALE)
            start=l if op==SEEK else cursor.position
            delta=1 if d==0 else -1
            pool=range(cursor.lo,cursor.hi) if d==0 else range(cursor.hi-1,cursor.lo-1,-1)
            possible=(key for key in pool if view[key])
            if start is not None:
                possible=(key for key in possible if (key-start)*delta >= (0 if op==SEEK else 1))
            key=next(possible,None)
            cursor.position=(32 if d==0 else -1) if key is None else key
            return self.volatile(status=MISSING) if key is None else self.volatile(key=key,value=view[key])
        elif op == STATS:
            return self.volatile(count=len(state.receipts),tag=state.tip,aux=state.floor)
        elif op == PATCH:
            if state.revision == 65535:
                return self.volatile(status=FULL)
            state.revision+=1
            state.cells[l]=v
            state.versions[l]=state.revision
            return self.durable({})
        elif op == START:
            if not state.floor < t <= state.tip:
                return self.volatile(status=BAD)
            if state.job is not None:
                return self.volatile(status=BUSY)
            state.job=(t,0,sum(tag<=t for tag in state.receipts))
            return self.durable({})
        else:
            if state.job is None:
                return self.volatile(status=MISSING)
            cut,done,target=state.job
            if op == JOB:
                return self.volatile(count=done,tag=cut,aux=target)
            if op == STEP:
                if done == target:
                    return self.volatile()
                state.job=(cut,done+1,target)
            elif op == FINISH:
                if done < target:
                    return self.volatile(status=BUSY)
                if any(item is not None and 0<item[1]<=cut for item in state.snapshots):
                    return self.volatile(status=CONFLICT)
                state.receipts={tag:r for tag,r in state.receipts.items() if tag>cut}
                state.floor=cut
                state.job=None
            elif op == CANCEL:
                state.job=None
            return self.durable({})
        return self.volatile()

    def event(self, mode, command_hex):
        if mode == "R":
            self.reset()
            return "-"
        if mode == "A":
            return "abi"
        saved=deepcopy(self.live) if mode in {"Z","H","L"} else None
        reply,published=self.step(bytes.fromhex(command_hex))
        if mode != "N":
            self.reset()
            if saved is not None:
                self.live=saved
            return f"cut:{int(published)}"
        return f"{reply}:{int(published)}"
