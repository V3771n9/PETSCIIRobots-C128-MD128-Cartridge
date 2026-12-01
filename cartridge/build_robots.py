"""Attack of the PETSCII Robots - C128 Native Cartridge Edition 1.0.
Source release, derived from the working POC5D.
Build with Python 3.8+ and ACME 0.97. No third-party Python dependencies.
"""
from pathlib import Path
import argparse, re, shutil, struct, subprocess, hashlib, tempfile, json
from base_crt import Code, crt
HERE=Path(__file__).resolve().parent
BASE=0x0e00
BANK=16384
# Each record: ROM bank, ROM source high byte, RAM destination low/high,
# RAM MMU configuration, length low/high, reserved. X = record offset.
def record(bank, src, dest, ram, size):
    assert src%256==0 and 0<size<65536 and 0<=bank<64 and ram in (0,1)
    assert dest>=0x1000 or ram==0
    assert dest+size<=0xff00 and not (dest<0xe000 and dest+size>0xd000)
    assert not (dest<0x1000 and dest+size>BASE)
    return bytes((bank,src>>8,dest&255,dest>>8,0x0e|ram*0x40,size&255,size>>8,0))

def runtime(records, magic, diagnostic=False, boot=None):
    c=Code(BASE)
    # Entry: X=offset in resident table. Restores MMU, flags except carry.
    c.emit(0x08,0x78,0xd8) # PHP SEI CLD
    c.abs(0xad,0xff00); c.emit(0x48)
    for off,target in [(0,'rombank'),(1,'src_hi'),(2,'dst_lo'),(3,'dst_hi'),(4,'cfg'),(5,'countlo'),(6,'counthi')]:
        # table is indexed with a constant offset in instruction operand
        c.emit(0xbd); c.fix.append((len(c.data),'table'+str(off),False)); c.emit(0,0)
        c.abs(0x8d,target)
    c.emit(0xa9,0); c.abs(0x8d,'src_lo')
    c.emit(0xa9,0x0a); c.abs(0x8d,0xff00)
    if magic:
        c.abs(0xad,'rombank'); c.abs(0x8d,0xde00)
    c.label('loop')
    c.emit(0xa9,0x0a); c.abs(0x8d,0xff00)
    c.emit(0xad); c.label('src_lo'); c.emit(0); c.label('src_hi'); c.emit(0x80)
    c.emit(0xa2); c.label('cfg'); c.emit(0x0e); c.abs(0x8e,0xff00)
    c.emit(0x8d); c.label('dst_lo'); c.emit(0); c.label('dst_hi'); c.emit(0)
    # Count down before pointer increments, so the last byte never changes bank unnecessarily.
    c.abs(0xad,'countlo'); c.rel(0xd0,'dec'); c.abs(0xce,'counthi')
    c.label('dec'); c.abs(0xce,'countlo'); c.abs(0xad,'countlo'); c.abs(0x0d,'counthi'); c.rel(0xf0,'done')
    c.abs(0xee,'dst_lo'); c.rel(0xd0,'dst_ok'); c.abs(0xee,'dst_hi'); c.label('dst_ok')
    c.abs(0xee,'src_lo'); c.rel(0xd0,'loop'); c.abs(0xee,'src_hi')
    if magic:
        c.abs(0xad,'src_hi'); c.emit(0xc9,0xc0); c.rel(0xd0,'loop')
        c.emit(0xa9,0x80); c.abs(0x8d,'src_hi'); c.abs(0xee,'rombank'); c.abs(0xad,'rombank'); c.abs(0x8d,0xde00)
    c.abs(0x4c,'loop')
    c.label('done'); c.emit(0x68); c.abs(0x8d,0xff00); c.emit(0x28,0x18,0x60)
    for v in ('rombank','countlo','counthi'): c.label(v); c.emit(0)
    c.label('table'); c.data.extend(b''.join(records))
    for i in range(7): c.labels['table'+str(i)]=c.labels['table']+i
    c.label('start')
    if diagnostic:
        # Copy the entire original map into distinct RAM banks at the same address.
        for x in (0,8): c.emit(0xa2,x); c.abs(0x20,BASE)
        # Verify each byte against cartridge, both banks. X/Y not used as pointers.
        c.label('check'); c.emit(0xa9,0x0a); c.abs(0x8d,0xff00)
        c.emit(0xad); c.label('vsrc'); c.emit(0,0x90)
        c.emit(0xa2,0x0e); c.abs(0x8e,0xff00)
        c.emit(0xcd); c.label('v0'); c.emit(0,0x9d); c.rel(0xd0,'bad0')
        c.emit(0xa2,0x4e); c.abs(0x8e,0xff00)
        c.emit(0xcd); c.label('v1'); c.emit(0,0x9d); c.rel(0xd0,'bad1')
        for n in ('vsrc','v0','v1'):
            c.abs(0xee,n); c.rel(0xd0,n+'ok'); c.abs(0xee,c.labels[n]+1); c.label(n+'ok')
        c.abs(0xad,'vsrc'); c.rel(0xd0,'check'); c.abs(0xad,c.labels['vsrc']+1); c.emit(0xc9,0xb3); c.rel(0xd0,'check')
        # Distinguish the banks: invert first byte of RAM1, confirm RAM0 unchanged.
        c.abs(0xad,0x9d00); c.emit(0x49,0xff); c.abs(0x8d,0x9d00); c.emit(0xa2,0x0e); c.abs(0x8e,0xff00); c.abs(0xcd,0x9d00); c.rel(0xf0,'bad1')
        c.emit(0xa2,0x4e); c.abs(0x8e,0xff00); c.emit(0x49,0xff); c.abs(0x8d,0x9d00)
        c.emit(0xa2,5,0xa0,0); c.abs(0x4c,'report')
        c.label('bad0'); c.emit(0xa2,2,0xa0,1); c.abs(0x4c,'report')
        c.label('bad1'); c.emit(0xa2,2,0xa0,2)
        c.label('report'); c.emit(0xa9,0x0e); c.abs(0x8d,0xff00); c.abs(0x8e,0xd020)
        # VIC text screen, fixed 40-col. Explicit screen and color RAM.
        for a,v in [(0xd011,0x1b),(0xd016,8),(0xd018,0x15),(0xd021,0)]: c.emit(0xa9,v); c.abs(0x8d,a)
        c.abs(0xad,0xdd00); c.emit(0x09,3); c.abs(0x8d,0xdd00)
        # Also write the same screen codes to the initialized VDC text screen.
        for reg in (18,19):
            c.emit(0xa9,reg); c.abs(0x8d,0xd600); c.label('vdcwait'+str(reg)); c.abs(0x2c,0xd600); c.rel(0x10,'vdcwait'+str(reg)); c.emit(0xa9,0); c.abs(0x8d,0xd601)
        c.emit(0xa9,31); c.abs(0x8d,0xd600)
        c.emit(0x98,0x0a,0x0a,0x0a,0x0a,0x0a,0xaa,0xa0,0)
        c.label('textloop'); c.abs(0xbd,'messages'); c.abs(0x99,0x0400); c.label('vdcdatawait'); c.abs(0x2c,0xd600); c.rel(0x10,'vdcdatawait'); c.abs(0x8d,0xd601); c.emit(0xa9,1); c.abs(0x99,0xd800); c.emit(0xe8,0xc8,0xc0,32); c.rel(0xd0,'textloop')
        c.label('hang'); c.abs(0x4c,'hang')
        c.label('messages')
        for msg in ['POC3 RAM0 RAM1 OK 8960 BYTES','POC3 ERROR RAM0','POC3 ERROR RAM1 / BANK ALIAS']:
            c.data.extend(bytes(ord(x)&0x3f if x.isalpha() else ord(x) for x in msg.ljust(32)))
    else:
        c.emit(0xa2,0); c.abs(0x20,BASE); c.emit(0xa9,0); c.abs(0x8d,0xff00); c.abs(0x8d,0x0df0); c.emit(0x58); c.abs(0x4c,boot)
    result=c.finish()
    assert BASE+len(result)<=0x1000,(len(result),hex(BASE+len(result)))
    return result,c.labels['start']

def bootstrap(payload,start,after_basic=False):
    c=Code(0x8000)
    c.abs(0x4c,'entry'); c.abs(0x4c,'entry'); c.emit(0xff if after_basic else 1,0x43,0x42,0x4d)
    c.label('entry'); c.emit(0x78,0xa2,0xff,0x9a,0xd8)
    c.emit(0xa9,0xe3,0x85,1,0xa9,0x37,0x85,0)
    c.emit(0xa9,0x0a); c.abs(0x8d,0xff00)
    if not after_basic:
        for a in (0xff8a,0xff84,0xff81): c.abs(0x20,a)
    c.emit(0x78,0xa9,0x0a); c.abs(0x8d,0xff00)
    c.emit(0xa9,5); c.abs(0x8d,0xd506) # 4KB bottom common, VIC bank 0
    # Two fixed-size loops; addresses patched after header assembled.
    for page in range((len(payload)+255)//256):
        c.emit(0xa2,0); c.label('copy'+str(page)); c.abs(0xbd,'data'+str(page)); c.abs(0x9d,BASE+page*256); c.emit(0xe8); c.rel(0xd0,'copy'+str(page))
    c.abs(0x4c,start)
    for page in range((len(payload)+255)//256):
        c.label('data'+str(page)); c.data.extend(payload[page*256:(page+1)*256].ljust(256,b'\0'))
    return c.finish()

def make_poc3(src,out):
    data=(src/'level-a-128').read_bytes()[2:]; assert len(data)==0x2300
    rec=[record(0,0x9000,0x9d00,b,len(data)) for b in (0,1)]
    payload,start=runtime(rec,False,True)
    bank=bootstrap(payload,start).ljust(0x1000,b'\xff')+data
    assert len(bank)<=BANK
    out.write_bytes(crt(0,[bank.ljust(BANK,b'\xff')],'POC3 C128 RAM0 RAM1'))
    print('POC3:',out, 'resident bytes',len(payload))

FILES=[('boot-128',0,0x1c01,0x19ff),('loader-128',0,0x8c00,0x400),('intro-128',0,0x2000,0x3000),('graphics-128',0,0x3600,0x5600),('common-128',0,0x0b00,0x2f0),('faces-128',1,0x2000,0x3000),('game0-128',0,0x1300,0x2300),('music-128',0,0x9000,0x4000),('game1-128',1,0x1000,0x8b00),('tileset-128',1,0x9b00,0x200),('sprites-128',1,0xe400,46*64),('level-a-128',1,0x9d00,0x2300)]
FILES += [(f'level-{chr(97+i)}-128',1,0x9d00,0x2300) for i in range(1,15)]
# Source-level edits only; original code and resources preserved in separate tree.
REPL={'boot.asm':{'LOADER_FILE':1},'loader.asm':{'INTRO_FILE':2,'GRAPHICS_FILE':3,'COMMON_FILE':4,'FACES_FILE':5,'GAME0_FILE':6,'SOUND_FILE':7,'GAME1_FILE':8,'TILE_FILE':9,'SPRITE_FILE':10}}
def patch(src,dst):
    if src.resolve()==dst.resolve(): raise ValueError('Source and destination must differ')
    dst.mkdir(parents=True,exist_ok=True)
    for f in src.iterdir():
        if f.is_file() and f.suffix.lower() not in ('.sym','.exe','.bat','.crt'): shutil.copy2(f,dst/f.name)
    def edit(name,fun):
        f=dst/name; s=f.read_text(encoding='latin1'); f.write_text(fun(s),encoding='latin1')
    # Preserve the original 15-map selection.
    for name,mapping in REPL.items():
        def replace(s):
            for key,i in mapping.items():
                s,n=re.subn(r'(?m)^([ \t]*)\+LDCFILE '+key+r', [^\n]+$',lambda m:m[1]+f'LDX #{i*8}\n'+m[1]+'JSR $0E00',s); assert n==1,(name,key,n)
            return s
        edit(name,replace)
    def mapedit(s):
        # Sum all 8960 bytes of each original map, for an independent RAM check.
        sums=[]
        for name,_,_,_ in FILES[11:]:
            raw=(src/name).read_bytes()
            assert len(raw)==0x2302, (name,len(raw))
            sums.append(sum(raw[2:])&0xffff)
        def byte_table(values): return ','.join(f'${v:02X}' for v in values)
        code = """  LDA SELECTED_MAP
  CMP #15
  BCC P5_MAP_VALID
  JMP P5_MAP_FAIL
P5_MAP_VALID:
  ASL
  ASL
  ASL
  CLC
  ADC #88
  TAX
  JSR $0E00
  PHP
  SEI
  CLD
  LDA #$00
  STA P5_SUM_LO
  STA P5_SUM_HI
  LDA #$9D
  STA P5_MAP_READ+2
  LDX #$00
P5_MAP_READ:
  LDA $9D00,X
  CLC
  ADC P5_SUM_LO
  STA P5_SUM_LO
  BCC P5_MAP_NOCARRY
  INC P5_SUM_HI
P5_MAP_NOCARRY:
  INX
  BNE P5_MAP_READ
  INC P5_MAP_READ+2
  LDA P5_MAP_READ+2
  CMP #$C0
  BNE P5_MAP_READ
  LDY SELECTED_MAP
  LDA P5_SUM_LO
  CMP P5_EXPECT_LO,Y
  BNE P5_MAP_FAIL
  LDA P5_SUM_HI
  CMP P5_EXPECT_HI,Y
  BNE P5_MAP_FAIL
  PLP
  CLC
  RTS
P5_MAP_FAIL:
  SEI
  LDA #$E1
  STA $0DF0
  LDA #$02
  STA $D020
P5_MAP_HALT:
  JMP P5_MAP_HALT
P5_SUM_LO: !BYTE 0
P5_SUM_HI: !BYTE 0
P5_EXPECT_LO: !BYTE """+byte_table([v&255 for v in sums])+"\nP5_EXPECT_HI: !BYTE "+byte_table([v>>8 for v in sums])
        # Replace the original disk loader and retain a checksum guard.
        s,n=re.subn(r'(?m)^([ \t]*)\+LDVFILE MAPNAME, 11, FAR_ADDR_MAP, SIZE_MAP[ \t]*\n[ \t]*RTS[ \t]*$',lambda m:code,s); assert n==1
        return s
    edit('game1.asm',mapedit)
    # Guard graphics routines which hide the KERNAL. Preserve the caller's
    # IRQ mask instead of doing an unconditional CLI (can be called in IRQ).
    def guard(s, name):
        a=s.index(name+':'); b=s.index('RTS',a)+3
        block=s[a:b]
        start=re.compile(r'(?m)^([ \t]*)\+PH MMU(?:[^\n]*)$')
        end=re.compile(r'(?m)^([ \t]*)\+PL MMU(?:[^\n]*)$')
        block,n=start.subn(lambda m:m[1]+'PHP\n'+m[1]+'SEI\n'+m[0],block)
        assert n==1,(name,'PH',n)
        block,n=end.subn(lambda m:m[0]+'\n'+m[1]+'PLP',block)
        assert n==1,(name,'PL',n)
        return s[:a]+block+s[b:]
    edit('game0.asm',lambda s:guard(s,'HR_PLOT_CHAR_HELPER'))
    def vicguard(s):
        for name in ('COPY_6','MC_PLOT_CHAR_HELPER','COPY_CHAR_HELPER','DECOMPRESS_MCBM'):
            s=guard(s,name)
        return s
    edit('vic.asm',vicguard)
    # Original uppercase include is fine on Windows; make Linux case work too.
    edit('game1.asm',lambda s:s.replace('"BACKGROUND_TASKS.ASM"','"background_tasks.asm"'))
    for name in ('boot.asm','loader.asm','game0.asm','game1.asm','vic.asm'):
        edit(name,lambda s: '; C128 Native Cartridge Edition 1.0 - modified from the original C128 sources.\n'+s)
    edit('game1.asm',lambda s:s.replace('; The following routine loads the map from disk','; Load selected map from cartridge ROM into RAM1 and verify checksum'))

def pack(src,out,after_basic=False):
    rec=[]; banks=[b'']; lines=[]
    for name,ram,dest,limit in FILES:
        raw=(src/name).read_bytes(); data=raw[2:]
        if not 0<len(data)<=limit: raise ValueError(f'{name}: {len(data)} bytes exceeds limit {limit}')
        # Assembled modules must be placed exactly at their assembled address.
        # Original level and tile data intentionally use relocated LOAD.
        header=int.from_bytes(raw[:2], "little")
        if name in ("boot-128","loader-128","intro-128","graphics-128","common-128","faces-128","game0-128","game1-128","sprites-128","music-128") and header != dest:
            raise ValueError(f"{name}: PRG header ${header:04X} differs from destination ${dest:04X}")
        b=len(banks); rec.append(record(b,0x8000,dest,ram,len(data)))
        banks.extend(data[i:i+BANK].ljust(BANK,b'\xff') for i in range(0,len(data),BANK))
        lines.append(f'{name:15} ROM {b:02}-{len(banks)-1:02} RAM{ram}:${dest:04X} {len(data):5} bytes (PRG ${header:04X})')
    bootraw=(src/'boot-128').read_bytes(); assert bootraw[6]==0x9e and bootraw[7:11].isdigit(),bootraw[:14]
    boot=int(bootraw[7:11]); assert 0x1c01<=boot<0x3600
    payload,start=runtime(rec,True,False,boot)
    banks[0]=bootstrap(payload,start,after_basic).ljust(BANK,b'\xff')
    while len(banks)&(len(banks)-1): banks.append(b'\xff'*BANK)
    assert len(banks)<=64
    image=crt(4,banks,'ROBOTS C128 V1.0 '+('BASIC' if after_basic else 'EARLY'))
    verify_crt(image,banks,rec,src,after_basic)
    out.write_bytes(image)
    out.with_suffix('.map.txt').write_text('\n'.join(lines)+f'\nROM: {len(banks)*16} KiB; routine: {len(payload)} bytes at $0E00; after BASIC: {after_basic}\n',encoding='utf-8')
    print('\n'.join(lines)); print('Created',out,len(banks)*16,'KiB')

def verify_crt(image,banks,records,src,after_basic):
    """Read back serialized CRT and compare each file to its assembled PRG."""
    assert image[:16]==b'C128 CARTRIDGE  '
    assert struct.unpack_from('>IHH',image,16)==(64,0x0200,4)
    assert len(image)==64+len(banks)*(BANK+16)
    parsed=[]
    for i in range(len(banks)):
        pos=64+i*(BANK+16)
        assert image[pos:pos+4]==b'CHIP'
        assert struct.unpack_from('>IHHHH',image,pos+4)==(BANK+16,0,i,0x8000,BANK)
        parsed.append(image[pos+16:pos+16+BANK])
    assert parsed==banks
    assert parsed[0][6:10]==bytes([0xff if after_basic else 1,0x43,0x42,0x4d])
    for (name,ram,dest,limit),rec in zip(FILES,records):
        assert rec[2]+256*rec[3]==dest and rec[4]==(0x0e|ram*0x40)
        data=(src/name).read_bytes()[2:]
        assert len(data)==rec[5]+256*rec[6]
        assert b''.join(parsed[rec[0]:])[:len(data)]==data,name

MODULES=('graphics','faces','intro','sprites','game0','game1','common','loader','boot')

def build(src,acme,out):
    src=src.resolve(); acme=acme.resolve(); out=out.resolve()
    if not (src/'const.inc').is_file(): raise ValueError('Source directory must contain const.inc')
    if not acme.is_file(): raise ValueError('ACME executable not found: '+str(acme))
    out.mkdir(parents=True,exist_ok=True)
    # Compile in a fresh tree, never use old PRGs/symbols from a prior build.
    with tempfile.TemporaryDirectory(prefix='robots-v1-',dir=out) as tmp:
        tmp=Path(tmp); dst=tmp/'fuentes_compiladas'
        shutil.copytree(src,dst,ignore=shutil.ignore_patterns('*.sym','*.crt','*.exe','__pycache__',*(f'{f}-128' for f in MODULES)))
        for f in MODULES:
            print('Compilando',f,flush=True)
            subprocess.run([str(acme),f+'.asm'],cwd=dst,check=True)
        outputs=[]
        for mode,after_basic in [('BASIC',True),('EARLY',False)]:
            crtpath=tmp/('PETSCII_ROBOTS_C128_V1_0_'+mode+'.crt')
            pack(dst,crtpath,after_basic)
            outputs += [crtpath,crtpath.with_suffix('.map.txt')]
        # Only publish after both builds and structural verification succeed.
        manifest={'version':'1.0','format':'Magic Desk 128 (CRT type 4)','sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in outputs}}
        (tmp/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
        outputs.append(tmp/'manifest.json')
        finalsrc=out/'fuentes_compiladas'
        if finalsrc.exists(): shutil.rmtree(finalsrc)
        shutil.move(str(dst),str(finalsrc))
        for p in outputs: shutil.copy2(p,out/p.name)
    print('Build 1.0 OK:',out)

def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
    p=sub.add_parser('prepare',help='Apply 1.0 source changes to an original source tree')
    p.add_argument('source',type=Path); p.add_argument('destination',type=Path)
    p=sub.add_parser('build',help='Compile the already patched 1.0 sources')
    p.add_argument('acme',type=Path); p.add_argument('--source',type=Path,default=HERE/'fuentes_v1.0'); p.add_argument('--out',type=Path,default=HERE/'salida')
    a=ap.parse_args()
    if a.cmd=='prepare':
        if a.destination.exists() and any(a.destination.iterdir()): raise ValueError('Use a new, empty destination')
        patch(a.source.resolve(),a.destination.resolve())
    else: build(a.source,a.acme,a.out)
if __name__=='__main__': main()
