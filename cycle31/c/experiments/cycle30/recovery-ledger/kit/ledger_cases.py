"""Original directed traces and stateful adversarial interleavings."""
from random import Random
import ledger_model as m

GROUPS={
    1: ("abi","overlay","ring","transaction","snapshot","generation","direction","live_cursor","replay"),
    2: ("prefix_loss","lost_reply","retirement","job_progress","pins","restart","full_reclaim"),
    3: ("ordered_expect","write_skew","aba","restore","mixed"),
}


class Trace:
    def __init__(self,stage):
        self.model=m.Ledger(stage)
        self.events=[]

    def do(self,op=0,mode="N",**fields):
        wire=m.command(op,**fields)
        self.events.append([mode,wire])
        return self.model.event(mode,wire)

    def commit(self,tag,key,value,cut="N"):
        self.do(m.BEGIN,t=tag)
        self.do(m.SET,l=key,v=value)
        self.do(m.COMMIT,t=tag,mode=cut)

    def cursor(self,position=0,view=255,tag=0):
        self.do(m.CURSOR,s=position,l=0,h=32,v=view,t=tag)

    def list_cursor(self,slot=0,start=0,n=4):
        for d in (start,1-start,start,1-start):
            for _ in range(n):
                self.do(m.MOVE,s=slot,d=d)


def directed(stage, group, rng):
    q=Trace(stage)
    do=q.do
    key=rng.randrange(0,16)
    other=key+2
    final=rng.randrange(1,128)
    gap=rng.randrange(3,16)
    if group=="mixed":
        gap+=700
        q.commit(gap,key,final)
        q.commit(gap+2,other,final+1)
        do(m.START,t=gap+2)
        do(m.STEP)
        do(m.OPEN,s=0,mode="F")
        do(m.STEP,mode="F")
        q.commit(gap+9,key,0)
        do(m.FINISH)
        do(m.RECEIPT,t=gap+9)
        do(m.DROP,s=0,t=1,mode="L")
        do(m.FINISH)
        do(m.DROP,s=0,t=1,mode="F")
        do(m.FINISH,mode="F")
        do(m.RECEIPT,t=gap+1)
        do(m.RECEIPT,t=gap+9)
        do(m.OPEN,s=0)
        for i in range(264):
            do(m.PATCH,l=(key+i)%32,v=(final+i)%256,mode="F" if i%19==0 else "N")
        do(m.CURSOR,l=0,h=32,v=0,t=2)
        do(m.SEEK,l=31,d=1)
        do(m.MOVE,d=0)
        do(m.BEGIN,t=gap+11)
        do(m.EXPECT,l=key,h=key+1,v=q.model.live.cells[key])
        do(m.PATCH,l=key,v=q.model.live.cells[key])
        do(m.COMMIT,t=gap+11)
        do(m.ABORT)
        do(m.RESTORE,s=0,t=2,mode="F")
        do(m.RECEIPT,t=gap+9)
        do(m.READ,s=255,l=other)
        do(m.READ,s=0,t=2,l=other)
        do(m.STATS)
    elif group=="abi":
        for op in range(4): do(op,mode="A")
        q.commit(gap,key,final)
        for op in range(4): do(op,mode="A")
        for op, fields in ((0,{}),(255,{}),(m.ADD,{"l":4,"h":4}),(m.READ,{"s":255,"t":1}),
                           (m.READ,{"s":254}),(m.OPEN,{"s":4}),(m.MOVE,{"d":2}),
                           (m.BEGIN,{"t":0}),(m.BEGIN,{"t":gap+1,"v":2})):
            do(op,**fields)
        do(m.STATS)
        do(m.READ,s=255,l=key)
    elif group in {"overlay","ring","transaction"}:
        q.commit(gap,key,final)
        do(m.BEGIN,t=gap+1)
        do(m.SET,l=other,v=255)
        do(m.ADD,l=key,h=other+1,v=1)
        do(m.TX_READ,l=other)
        do(m.CLEAR,l=key+1,h=other+1)
        do(m.ADD,l=key,h=other+1,v=255)
        do(m.SET,l=key,v=0)
        do(m.ADD,l=key,h=key+1,v=final)
        for _ in range(4): do(m.ADD,l=key,h=other+1,v=0)
        for pos in range(key,other+1):
            do(m.TX_READ,l=pos)
            do(m.READ,s=255,l=pos)
        do(m.COMMIT,t=gap+2)
        if group=="transaction":
            do(m.ABORT)
            do(m.COMMIT,t=gap+1)
            do(m.BEGIN,t=gap+1)
            do(m.BEGIN,t=gap+2)
            do(m.COMMIT,t=gap+1)
            do(m.SET,l=key,v=final)
        do(m.COMMIT,t=gap+1)
        for pos in range(key,other+1): do(m.READ,s=255,l=pos)
        do(m.STATS)
    elif group in {"snapshot","generation","direction","live_cursor"}:
        q.commit(gap,key,final)
        q.commit(gap+1,other,final+1)
        do(m.OPEN,s=1)
        q.cursor(0,1,1)
        q.cursor(1)
        q.list_cursor()
        q.list_cursor(1,1)
        for k in (0,key,key+1,other,31):
            do(m.SEEK,l=k,d=0)
            do(m.SEEK,l=k,d=1)
        q.commit(gap+2,key,0)
        do(m.READ,s=1,t=1,l=key)
        do(m.READ,s=255,l=key)
        do(m.MOVE,s=1)
        do(m.MOVE,s=0)
        do(m.DROP,s=1,t=1)
        do(m.OPEN,s=1)
        do(m.MOVE)
        do(m.READ,s=1,t=1,l=key)
        do(m.READ,s=1,t=2,l=other)
        if group=="generation":
            do(mode="R")
            do(m.DROP,s=1,t=2)
            do(m.OPEN,s=1)
            do(m.DROP,s=1,t=2)
            do(m.READ,s=1,t=3,l=other)
            for generation in range(3,261):
                do(m.DROP,s=1,t=generation)
                do(m.OPEN,s=1)
            do(mode="R")
            do(m.READ,s=1,t=5,l=other)
            do(m.READ,s=1,t=261,l=other)
    elif group=="replay":
        q.commit(gap,key,final)
        q.commit(gap+4,key,final+1)
        do(m.BEGIN,t=gap+8)
        do(m.SET,l=other,v=final)
        do(m.COMMIT,t=gap)
        do(m.COMMIT,t=gap+1)
        do(m.TX_READ,l=other)
        do(m.COMMIT,t=gap+8)
        do(m.BEGIN,t=gap+1)
        do(m.RECEIPT,t=gap+2)
        do(m.RECEIPT,t=gap)
        do(m.STATS)
    elif group in {"prefix_loss","lost_reply","restart"}:
        q.commit(gap,key,final)
        do(m.OPEN,s=0)
        q.cursor()
        for j,cut in enumerate("ZHLLHF"):
            q.commit(gap+1+j,key,200+j,cut)
            do(m.READ,s=255,l=key)
            do(m.READ,s=0,l=key,t=1)
            do(m.MOVE)
            do(m.RECEIPT,t=gap+1+j)
            do(m.COMMIT,t=gap+1+j)
            do(m.STATS)
        do(m.OPEN,s=1,mode="F")
        do(m.DROP,s=1,t=1,mode="L")
        do(m.READ,s=1,t=1,l=key)
        do(m.DROP,s=1,t=1,mode="F")
        do(m.OPEN,s=1,mode="H")
        do(m.OPEN,s=1)
        do(m.READ,s=1,t=2,l=key)
    elif group in {"retirement","job_progress","pins","full_reclaim"}:
        for i in range(8): q.commit(gap+i*2,(key+i)%32,final+i)
        do(m.BEGIN,t=gap+21)
        do(m.SET,l=other,v=251)
        do(m.COMMIT,t=gap+21)
        if group=="pins":
            do(m.OPEN,s=1)
        cut=gap+14 if group=="pins" else gap+5
        do(m.START,t=cut,mode="L")
        do(m.JOB)
        do(m.START,t=cut)
        if group=="job_progress":
            do(m.STEP,mode="H")
            do(m.JOB)
            do(m.STEP,mode="F")
            do(m.JOB)
            do(m.CANCEL,mode="L")
            do(m.JOB)
        do(m.FINISH)
        for _ in range(10): do(m.STEP)
        do(m.FINISH,mode="L")
        do(m.JOB)
        do(m.STATS)
        do(m.RECEIPT,t=gap)
        if group=="pins":
            do(m.DROP,s=1,t=1,mode="L")
            do(m.FINISH)
            do(m.DROP,s=1,t=1)
        do(m.FINISH,mode="F")
        do(m.JOB)
        do(m.STATS)
        do(m.RECEIPT,t=gap+1)
        do(m.RECEIPT,t=gap+14)
        do(m.BEGIN,t=gap+1)
        q.commit(gap+25,other,250)
        do(m.READ,s=255,l=other)
    else:
        q.commit(gap,key,final)
        do(m.OPEN,s=0)
        q.cursor(0,0,1)
        do(m.BEGIN,t=gap+1)
        do(m.SET,l=key,v=final+1)
        do(m.EXPECT,l=key,h=key+1,v=final+1)
        do(m.ADD,l=key,h=key+1,v=255-final)
        do(m.EXPECT,l=key,h=key+1,v=0)
        do(m.SET,l=key,v=final+2)
        if group=="write_skew":
            do(m.PATCH,l=other,v=41)
            do(m.TX_READ,l=other)
        if group=="aba":
            do(m.PATCH,l=key,v=final+5)
            do(m.PATCH,l=key,v=final)
        if group=="restore":
            do(m.RESTORE,s=0,t=1)
        do(m.COMMIT,t=gap+1)
        do(m.READ,s=255,l=key)
        do(m.READ,s=255,l=other)
        do(m.RECEIPT,t=gap+1)
        do(m.TX_READ,l=key)
        do(m.ABORT)
        do(m.BEGIN,t=gap+2)
        do(m.SET,l=key,v=final)
        do(m.EXPECT,l=key,h=key+1,v=final+1)
        do(m.COMMIT,t=gap+2)
        do(m.TX_READ,l=key)
        do(m.RECEIPT,t=gap+2)
        do(m.ABORT)
        do(m.RESTORE,s=0,t=1,mode="L")
        do(m.READ,s=255,l=key)
        do(m.RESTORE,s=0,t=1,mode="F")
        do(m.READ,s=255,l=key)
        do(m.READ,s=0,t=1,l=key)
    return q.events


def interleaved(stage,rng,steps):
    q=Trace(stage)
    for i in range(steps):
        state=q.model.live
        key=rng.randrange(32)
        hi=rng.randrange(key+1,33)
        slot=rng.randrange(4)
        tag=state.tip+rng.randrange(1,5)
        roll=rng.randrange(100)
        if roll<38:
            if q.model.tx is None: q.do(m.BEGIN,t=tag)
            elif roll<9: q.do(m.COMMIT,t=q.model.tx.tag,mode=rng.choice("NNNNNLHF") if stage>=2 else "N")
            elif roll<13: q.do(m.TX_READ,l=key)
            else:
                op=rng.choice((m.SET,m.SET,m.ADD,m.CLEAR,m.EXPECT if stage==3 else m.ADD))
                q.do(op,l=key,h=0 if op==m.SET else hi,v=0 if op==m.CLEAR else rng.randrange(256))
        elif roll<46:
            q.do(m.STATS)
            q.do(m.RECEIPT,t=max(1,state.tip-rng.randrange(6)))
        elif roll<53:
            if state.snapshots[slot] is None: q.do(m.OPEN,s=slot)
            else: q.do(m.DROP,s=slot,t=state.generations[slot])
        elif roll<65:
            viewslot=rng.choice((255,slot,slot))
            generation=0 if viewslot==255 else state.generations[viewslot]
            q.do(m.READ,s=viewslot,t=generation,l=key)
            q.do(m.CURSOR,s=slot,l=key,h=hi,v=viewslot,t=generation)
        elif roll<72:
            q.do(m.MOVE,s=slot,d=rng.randrange(2))
            q.do(m.SEEK,s=slot,d=rng.randrange(2),l=key)
        elif stage>=2 and roll<88:
            if state.job is None and state.tip>state.floor:
                q.do(m.START,t=rng.randrange(state.floor+1,state.tip+1))
            else:
                q.do(rng.choice((m.STEP,m.STEP,m.STEP,m.FINISH,m.CANCEL,m.JOB)),
                     mode=rng.choice("NNNNNNZHLF"))
        elif stage==3 and roll<97:
            q.do(m.PATCH,l=key,v=rng.randrange(256),mode=rng.choice("NNNNNHLF"))
            if state.snapshots[slot] is not None: q.do(m.RESTORE,s=slot,t=state.generations[slot])
        else:
            q.do(mode="R")
    q.do(m.STATS)
    return q.events


def suite(seed, private=False):
    rng=Random(seed)
    rows=[]
    for stage,groups in GROUPS.items():
        for group in groups:
            repeats=12 if private else 1
            for i in range(repeats):
                rows.append({"stage":stage,"group":group,"case":f"{group}-{i}",
                             "events":directed(stage,group,rng)})
        for i in range(40 if private else 2):
            rows.append({"stage":stage,"group":"mixed","case":f"interleaved-{stage}-{i}",
                         "events":interleaved(stage,rng,120 if private else 30)})
    return rows


def expectations(row,stage):
    model=m.Ledger(stage)
    return [model.event(mode,hexwire) for mode,hexwire in row["events"]]
