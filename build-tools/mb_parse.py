import struct, sys, pathlib

class R:
    def __init__(self, data): self.d=data; self.i=0
    def u8(self): v=self.d[self.i]; self.i+=1; return v
    def bytes(self,n): v=self.d[self.i:self.i+n]; self.i+=n; return v
    def i16(self): v=struct.unpack('>h', self.bytes(2))[0]; return v
    def u16(self): return struct.unpack('>H', self.bytes(2))[0]
    def i32(self): return struct.unpack('>i', self.bytes(4))[0]
    def i64(self): return struct.unpack('>q', self.bytes(8))[0]
    def f32(self): return struct.unpack('>f', self.bytes(4))[0]
    def f64(self): return struct.unpack('>d', self.bytes(8))[0]
    def string(self):
        n=self.u16(); return self.bytes(n).decode('utf-8', 'replace')

def read_payload(r, tag, depth=0):
    if tag==1: return struct.unpack('>b', r.bytes(1))[0]
    if tag==2: return r.i16()
    if tag==3: return r.i32()
    if tag==4: return r.i64()
    if tag==5: return r.f32()
    if tag==6: return r.f64()
    if tag==7:
        n=r.i32(); return ('bytearray', n, r.bytes(n)[:8])
    if tag==8: return r.string()
    if tag==9:
        et=r.u8(); n=r.i32()
        return [read_payload(r, et, depth+1) for _ in range(n)]
    if tag==10:
        out={}
        while True:
            t=r.u8()
            if t==0: break
            name=r.string(); out[name]=read_payload(r,t,depth+1)
        return out
    if tag==11:
        n=r.i32(); return [r.i32() for _ in range(n)]
    if tag==12:
        n=r.i32(); return [r.i64() for _ in range(n)]
    raise ValueError(f'bad tag {tag} at {r.i}')

p = pathlib.Path(sys.argv[1])
r = R(p.read_bytes())
t=r.u8(); name=r.string(); root=read_payload(r,t)
print('root tag', t, repr(name), 'consumed', r.i, 'of', len(r.d))

def show(x, path='', depth=0):
    if depth>5: return
    if isinstance(x, dict):
        for k,v in x.items():
            pp=f'{path}.{k}'
            if isinstance(v,(dict,list)):
                print('  '*depth+pp, type(v).__name__, 'len='+str(len(v)))
                if isinstance(v, dict): show(v, pp, depth+1)
                elif v and depth<4:
                    print('  '*(depth+1)+'first:', repr(v[0])[:300])
            else:
                print('  '*depth+pp, '=', repr(v)[:160])
    elif isinstance(x, list):
        print('  '*depth+path, 'first:', repr(x[0])[:300] if x else '[]')

show(root)
