import zlib
def cases(r):
    for k in range(40):
        s=[r.choice([0,255,r.randrange(256)]) for _ in range(r.choice([0,1,2,9,120]))]
        h=14695981039346656037
        for c in s: h=(h+c)*1099511628211%2**64
        crc=0
        for c in s:
            crc^=c<<8
            for _ in range(8): crc=(crc<<1^0x8005 if crc&0x8000 else crc<<1)&0xffff
        yield 'check_sums',[('in','u8',s),('ref','u32',1),('ref','m64',2)],crc,[[zlib.adler32(bytes(s))],[h]]
