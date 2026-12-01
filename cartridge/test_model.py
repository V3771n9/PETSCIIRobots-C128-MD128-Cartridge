"""Functional smoke test of the resident machine code in a small 6502/MMU model.
NOT a C128 emulator: no timing, IRQ, VIC/VDC, startup ROM or real bus validation.
"""
from build_robots import runtime,record,BASE,BANK,FILES,pack
import tempfile, shutil
from pathlib import Path
import sys
class CPU:
    def __init__(self,banks,code):
        self.r=[bytearray(65536),bytearray(65536)];self.r[0][BASE:BASE+len(code)]=code
        self.banks=banks;self.bank=0;self.cfg=0x0e;self.pc=BASE;self.a=self.x=self.y=0;self.s=255;self.p=0x20;self.io={};self.steps=0
    def read(self,a):
        a&=65535
        if a==0xff00:return self.cfg
        if 0x8000<=a<0xc000 and self.cfg&12==8:return self.banks[self.bank][a-0x8000]
        if 0xd000<=a<0xe000 and not self.cfg&1:return 0x80 if a==0xd600 else self.io.get(a,0)
        return self.r[0 if a<4096 else self.cfg>>6][a]
    def write(self,a,v):
        v&=255;a&=65535
        if a==0xff00:self.cfg=v;return
        if 0xd000<=a<0xe000 and not self.cfg&1:
            if a==0xde00:self.bank=v
            self.io[a]=v;return
        self.r[0 if a<4096 else self.cfg>>6][a]=v
    def f(self):v=self.read(self.pc);self.pc=(self.pc+1)&65535;return v
    def word(self):lo=self.f();return lo+256*self.f()
    def nz(self,v):v&=255;self.p=(self.p&0x7d)|(2 if v==0 else 0)|(v&128);return v
    def push(self,v):self.write(0x100+self.s,v);self.s=(self.s-1)&255
    def pop(self):self.s=(self.s+1)&255;return self.read(0x100+self.s)
    def step(self):
        self.steps+=1;op=self.f()
        if op in (0xa9,0xa2,0xa0,0xad,0xbd):
            v=self.f() if op in (0xa9,0xa2,0xa0) else self.read(self.word()+(self.x if op==0xbd else 0));setattr(self,{0xa2:'x',0xa0:'y'}.get(op,'a'),self.nz(v))
        elif op in (0x8d,0x8e,0x99):self.write(self.word()+(self.y if op==0x99 else 0),self.x if op==0x8e else self.a)
        elif op in (0xee,0xce):a=self.word();self.write(a,self.nz(self.read(a)+(1 if op==0xee else -1)))
        elif op in (0xd0,0xf0,0x10):
            d=self.f();d=d if d<128 else d-256
            if (op==0xd0 and not self.p&2) or (op==0xf0 and self.p&2) or (op==0x10 and not self.p&128):self.pc=(self.pc+d)&65535
        elif op in (0xc9,0xcd,0xc0):
            v=self.read(self.word()) if op==0xcd else self.f();r=self.y if op==0xc0 else self.a;self.nz(r-v);self.p=(self.p&254)|(r>=v)
        elif op in (0x0d,0x09,0x49):v=self.read(self.word()) if op==0x0d else self.f();self.a=self.nz(self.a^v if op==0x49 else self.a|v)
        elif op==0x4c:self.pc=self.word()
        elif op==0x20:a=self.word();ret=self.pc-1;self.push(ret>>8);self.push(ret&255);self.pc=a
        elif op==0x60:self.pc=(self.pop()+256*self.pop()+1)&65535
        elif op==0x08:self.push(self.p)
        elif op==0x28:self.p=self.pop()
        elif op==0x48:self.push(self.a)
        elif op==0x68:self.a=self.nz(self.pop())
        elif op==0x78:self.p|=4
        elif op==0x58:self.p&=251
        elif op==0xd8:self.p&=247
        elif op==0x18:self.p&=254
        elif op==0x98:self.a=self.nz(self.y)
        elif op==0xaa:self.x=self.nz(self.a)
        elif op==0xe8:self.x=self.nz(self.x+1)
        elif op==0xc8:self.y=self.nz(self.y+1)
        elif op==0x0a:self.p=(self.p&254)|(self.a>>7);self.a=self.nz(self.a*2)
        elif op==0x2c:v=self.read(self.word());self.p=(self.p&0x3d)|(v&0xc0)|(2 if not(v&self.a) else 0)
        else:raise ValueError(hex(op),hex(self.pc-1))
    def run(self,until=None):
        for _ in range(3000000):
            old=self.pc
            if old==until:return
            self.step()
            if self.pc==old:return
        raise RuntimeError('timeout')
def main():
    mapdata=bytes((i*13+i//257)&255 for i in range(8960))
    code,start=runtime([record(0,0x9000,0x9d00,b,8960) for b in (0,1)],False,True)
    cpu=CPU([b'\xff'*4096+mapdata+b'\xff'*(BANK-4096-8960)],code);cpu.pc=start;cpu.run()
    assert cpu.io[0xd020]==5 and all(r[0x9d00:0xc000]==mapdata for r in cpu.r)
    assert cpu.r[0][0x400:0x404]==bytes([16,15,3,51])
    print('POC3: copy, independent bank check, compare and green report OK in model')
    data=bytes((i*7+i//251)&255 for i in range(34033)); banks=[b'\xff'*BANK]+[data[i:i+BANK].ljust(BANK,b'\xff') for i in range(0,len(data),BANK)]
    code,start=runtime([record(1,0x8000,0x1000,1,len(data))],True,False,0x2000)
    cpu=CPU(banks,code);cpu.pc=start;cpu.run(0x2000)
    assert cpu.r[1][0x1000:0x1000+len(data)]==data and cpu.cfg==0 and cpu.bank==3
    print('POC5: copy across 3 ROM banks to RAM1, MMU restore OK in model')
def release_tests():
    source=Path(__file__).resolve().parent/'fuentes_v1.0'
    # Synthetic assembled modules only, real map/music/tile data. This is not a game build.
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        for name,ram,dest,limit in FILES:
            if (source/name).is_file(): shutil.copy2(source/name,tmp/name)
            else:
                size=min(limit, 34033 if name=='game1-128' else 100)
                data=bytearray((i*17+3)&255 for i in range(size))
                if name=='boot-128': data[4:9]=b'\x9e7200'
                (tmp/name).write_bytes(dest.to_bytes(2,'little')+data)
        for basic in (False,True): pack(tmp,tmp/('fixture'+str(basic)+'.crt'),basic)
        # Reconstruct resident record table and verify every map on the CPU model.
        banks=[b'\xff'*BANK]; rec=[]
        for name,ram,dest,limit in FILES:
            data=(tmp/name).read_bytes()[2:]
            rec.append(record(len(banks),0x8000,dest,ram,len(data)))
            banks.extend(data[i:i+BANK].ljust(BANK,b'\xff') for i in range(0,len(data),BANK))
        code,_=runtime(rec,True,False,0x2000)
        for i,(name,ram,dest,limit) in enumerate(FILES[11:],11):
            cpu=CPU(banks,code); cpu.x=i*8; cpu.cfg=0x4e
            cpu.push(0x1f); cpu.push(0xff)
            cpu.run(0x2000)
            data=(source/name).read_bytes()[2:]
            assert cpu.r[1][dest:dest+len(data)]==data,name
            assert cpu.cfg==0x4e and cpu.s==255,name
        print('Release: both CRT headers/CHIP records and all 15 original map transfers OK (model).')
if __name__=='__main__':
    main(); release_tests()
