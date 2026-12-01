"""Python 3, no dependencies. Build original C128 diagnostic cartridges.
Not a game build. CRT header per VICE file formats, C128 type 0 and 4.
"""
from pathlib import Path
import struct

OUT = Path(__file__).resolve().parent

class Code:
    def __init__(self, base):
        self.base, self.data, self.labels, self.fix = base, bytearray(), {}, []
    def emit(self,*b): self.data.extend(b)
    def label(self,n): self.labels[n] = self.base+len(self.data)
    def abs(self,op,a):
        self.emit(op)
        if isinstance(a,str): self.fix.append((len(self.data),a,False)); self.emit(0,0)
        else: self.emit(a&255,a>>8)
    def rel(self,op,n): self.emit(op); self.fix.append((len(self.data),n,True)); self.emit(0)
    def finish(self):
        for i,n,rel in self.fix:
            a=self.labels[n]
            if rel:
                d=a-(self.base+i+1); assert -128<=d<=127; self.data[i]=d&255
            else: self.data[i:i+2]=struct.pack('<H',a)
        return bytes(self.data)

def crt(typ, banks, name):
    h=b'C128 CARTRIDGE  '+struct.pack('>IHH',64,0x0200,typ)+bytes(8)+name.encode('ascii').ljust(32,b'\0')
    assert len(h)==64
    return h+b''.join(b'CHIP'+struct.pack('>IHHHH',len(b)+16,0,i,0x8000,len(b))+b for i,b in enumerate(banks))

def make(magic):
    # Code executing from RAM bank 0, outside the cartridge window.
    r=Code(0x1300)
    r.emit(0x78) # SEI
    # At $0A, external ROM at $8000, system ROM high, RAM 0 low, IO visible.
    r.emit(0xa9,0x0a); r.abs(0x8d,0xff00)
    if magic:
        r.emit(0xa9,0); r.abs(0x8d,0xde00)
    r.abs(0xad,0xbfff); r.emit(0xc9,0x35); r.rel(0xd0,'fail')
    if magic:
        r.emit(0xa9,1); r.abs(0x8d,0xde00)
        r.abs(0xad,0xbfff); r.emit(0xc9,0xca); r.rel(0xd0,'fail')
        r.emit(0xa9,0); r.abs(0x8d,0xde00)
        r.abs(0xad,0xbfff); r.emit(0xc9,0x35); r.rel(0xd0,'fail')
    r.emit(0xa2,5,0xa0,0); r.abs(0x4c,'report') # X green / Y success
    r.label('fail'); r.emit(0xa2,2,0xa0,1) # X red / Y failure
    r.label('report')
    if magic:
        r.emit(0xa9,0); r.abs(0x8d,0xde00)
    r.emit(0xa9,0); r.abs(0x8d,0xff00) # system ROM back, external ROM hidden
    r.emit(0x8a,0x48,0x98,0x48) # save color and result on stack
    r.emit(0xa9,147); r.abs(0x20,0xffd2) # clear active screen
    r.emit(0x68); r.rel(0xd0,'badmsg')
    r.emit(0xa2,0); r.abs(0x4c,'print')
    r.label('badmsg'); r.emit(0xa2,0); r.abs(0x4c,'printbad')
    # CHROUT might clobber X, preserve it.
    for label,msg in [('print','good'),('printbad','bad')]:
        r.label(label); r.abs(0xbd,msg); r.rel(0xf0,'done')
        r.emit(0x48,0x8a,0x48,0xba); r.abs(0xbd,0x0102) # char from stack
        r.abs(0x20,0xffd2); r.emit(0x68,0xaa,0x68,0xe8); r.rel(0xd0,label)
    r.label('done'); r.emit(0x68); r.abs(0x8d,0xd020); r.label('hang'); r.abs(0x4c,'hang')
    r.label('good'); r.data.extend((b'C128 MAGIC DESK: BANKS 0/1 OK' if magic else b'C128 GENERIC: ROM OK')+b'\r\0')
    r.label('bad'); r.data.extend(b'C128 TEST FAILED\r\0')
    ram=r.finish(); assert len(ram)<256
    c=Code(0x8000)
    c.abs(0x4c,'start'); c.abs(0x4c,'start'); c.emit(1,0x43,0x42,0x4d)
    c.label('start'); c.emit(0x78,0xa2,0xff,0x9a,0xd8)
    c.emit(0xa9,0xe3,0x85,1,0xa9,0x37,0x85,0)
    c.emit(0xa9,0x0a); c.abs(0x8d,0xff00)
    for a in (0xff8a,0xff84,0xff81): c.abs(0x20,a)
    c.emit(0x78,0xa2,0)
    c.label('copy'); c.abs(0xbd,'payload'); c.abs(0x9d,0x1300); c.emit(0xe8,0xe0,len(ram)); c.rel(0xd0,'copy'); c.abs(0x4c,0x1300)
    c.label('payload'); c.data.extend(ram)
    b=bytearray(c.finish().ljust(16384,b'\xff')); b[-1]=0x35
    banks=[bytes(b)]
    if magic:
        b1=bytearray(b'\xff'*16384); b1[-1]=0xca; banks.append(bytes(b1))
    name='POC2_MAGIC_DESK_128' if magic else 'POC1_GENERIC_C128'
    (OUT/(name+'.crt')).write_bytes(crt(4 if magic else 0,banks,name))

if __name__=='__main__':
    make(False); make(True)
