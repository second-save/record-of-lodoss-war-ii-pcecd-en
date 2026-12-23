"""Main-program patch: English glyphs for the text printer.

Every text cell is fetched through one stub, $5507: JMP EX_GETFNT (12x12 kanji, 2 bytes a row at ($FA)).
A text unit whose high byte is below $80 is two ASCII characters instead (low byte = left one), drawn side by
side in the cell with our 5x8 font.  The code and the font sit in the $FF padding at the end of four banks of the
main program (bank $68 + n is the n-th 8K of the file; the game keeps the bank numbers at $26FB+n)."""
import font
AREAS=((8,0x1F11,239),(11,0x1F68,152),(2,0x1F7D,131),(1,0x1F82,126))     # bank index, offset in bank, bytes free; code is in the first
def link(blocks):
    """blocks: {origin: 'hex bytes, name: labels, @name absolute, >name relative, <name low byte'} -> {origin: bytes}, labels"""
    lab={}; out={}
    for final in (0,1):
        for org,src in blocks.items():
            b=bytearray()
            for t in ' '.join(l.split(';')[0] for l in src.split('\n')).split():
                if t.endswith(':'): lab[t[:-1]]=org+len(b)
                elif t[0]=='@': b+=lab.get(t[1:],0).to_bytes(2,'little')
                elif t[0]=='<': b.append(lab.get(t[1:],0)&255)
                elif t[0]=='>':
                    d=lab.get(t[1:],0)-(org+len(b)+1); assert not final or -128<=d<128, t
                    b.append(d&255)
                else: b+=bytes.fromhex(t)
            out[org]=bytes(b)
    return out,lab
def code(cnt=(0,0,0,0),lo=(0,0,0,0)):
    h=lambda t:' '.join('%02X'%x for x in t)
    return link({
     0x5FE3: '''A5F9 30 >bios   ;LDA $F9 / BMI bios      Shift-JIS lead byte: the BIOS font
       08 78 4340 48 AD0327 5340   ;PHP / SEI / TMA #$40 / PHA / LDA $2703 (bank $70) / TAM #$40
       20 @G 68 5340 28 62 60   ;JSR G / PLA / TAM #$40 / PLP / CLA / RTS
       bios: 4C60E0''',
     0xC000+AREAS[0][1]: '''G: DA 5A 4320 48   ;PHX / PHY / TMA #$20 / PHA
       62 A017 z: 91FA 88 10 >z   ;CLA / LDY #23 / STA ($FA),Y / DEY / BPL z      clear the 12 rows
       A5F8 297F 82 20 @D   ;LDA $F8 / AND #$7F / CLX / JSR D          left character
       A205 A5F8 10 >nw A20A   ;LDX #5 / LDA $F8 / BPL nw / LDX #10      bit 7 of the left one: right character 2 px further (16 px cells)
       nw: A5F9 20 @D   ;right character
       68 5320 7A FA 60   ;PLA / TAM #$20 / PLY / PLX / RTS
       D: 8E @J 38 E921 C95D B0 >ret   ;STX J / SEC / SBC #$21 / CMP #93 / BCS ret       blank
       82 ar: DD @CNT 90 >go FD @CNT E8 80 >ar   ;CLX / CMP CNT,X / BCC go / SBC CNT,X / INX / BRA ar    which font area
       go: 8D @T 0A 0A 18 69 T: 00 18 7D @LO 8D @P1   ;P1 = LO,X + 5*index
       BC @BK B9FB26 5320   ;LDY BK,X / LDA $26FB,Y / TAM #$20
       cl: A2 J: 00 AD P1: 00 BF BC @OFF   ;LDX #j / LDA column / LDY OFF,X
       rl: 4A 90 >nx 48 B1FA 1D @MASK 91FA 68   ;LSR / BCC nx / PHA / LDA ($FA),Y / ORA MASK,X / STA ($FA),Y / PLA
       nx: C8 C8 C900 D0 >rl   ;INY / INY / CMP #0 / BNE rl
       EE @P1 EE @J AD @J C905 F0 >ret C90A F0 >ret C90F D0 >cl   ;next column until j is 5, 10 or 15
       ret: 60
       MASK: 80 40 20 10 08 02 01 80 40 20 01 80 40 20 10
       OFF: 04 04 04 04 04 04 04 05 05 05 04 05 05 05 05
       CNT: %s BK: %s LO: %s
       F0:'''%(h(cnt),h(x[0] for x in AREAS),h(lo))})
def patch(main):
    """main: bytearray of the main program (sector 3, 75 sectors, bank $68 first)"""
    cols=[bytes(int(x,16) for x in g.split()) for g in font.COLS.replace('\n','|').split('|')][1:94]     # '~' is left out: no room
    blocks,lab=code(); n=len(blocks[0xC000+AREAS[0][1]])
    room=[(AREAS[0][2]-n)//5]+[x[2]//5 for x in AREAS[1:]]; assert sum(room)>=93,room
    lo=[(AREAS[0][1]+n)&255]+[x[1]&255 for x in AREAS[1:]]
    assert all(l+5*r<=256 for l,r in zip(lo,room))            # the column address is computed in 8 bits
    blocks,lab=code(room,lo)
    def put(bank,off,data,size):
        o=bank*0x2000+off; assert len(data)<=size and set(main[o:o+size])=={0xFF},(bank,len(data),size)
        main[o:o+len(data)]=data
    assert main[0x1507:0x150A]==bytes.fromhex('4c60e0')
    put(0,0x1FE3,blocks[0x5FE3],29); main[0x1507:0x150A]=bytes.fromhex('4ce35f')
    k=0
    for i,(bank,off,size) in enumerate(AREAS):
        f=b''.join(cols[k:k+room[i]]); k+=room[i]
        put(bank,off,(blocks[0xC000+off]+f) if i==0 else f,size)
    menus(main); yesno(main); labels(main)
# Command menus: lists of [character][y][x][colour] ended by FFFF, in bank $70.  offset in the main program -> rows.
# A row keeps its y and first x; a cell is 12 pixels.  Rows are no wider than the widest Japanese row of their menu.
MENUS={0x10449:('Heal','Item','Magic','Order','Camp'),0x10491:('Use','Equip','Give','Drop'),
 0x104c0:('Save','Load','Status','Tactics','Info','Message'),0x10530:('Talk','Heal','Item','Magic','Order','Camp'),
 0x10582:('Talk','Stay'),0x10598:('Heal','Talk'),0x105ae:('Buy','Sell','Wear','Give','Talk'),
 0x105e2:('Charge','Normal','Strongest first','Casters first'),
 0x10652:('Summon + attack','Summon + support','Attack magic','No magic'),
 0x106e0:('Heal + attack','Heal + support','Heal + weapon','Healing only','No magic'),
 0x10787:('Atk.','Mag.','Item','Move','Def.'),0x107bb:('Done',),0x107d1:('Both','Condition','LP and MP'),
 0x10819:('Auto','Fight','Tactics','Status','Order','Run'),0x10889:('Talk',),0x10895:('Attack','Defense','Healing','Summon','Support')}
def yesno(main):
    """the yes/no box: two rows of five tile-map words in the 8x8 font"""
    o=0x649b; T=lambda t:b''.join(bytes(({' ':1}.get(c) or 0x1a+ord(c)-65,0xf1)) for c in t)
    assert main[o:o+20]==bytes.fromhex('01f14df14ef101f101f101f14ef14ef14ff101f1')
    main[o:o+20]=T(' YES  NO  ')
LABELS={0xfa44:'FILE',0xfa4e:'SKL',0xfa56:'CRUSH',0xfa62:'SLASH',0xfa6e:'STAB',0xfa7a:'SHOT',0xfaa8:'MAGIC ITEM'}   # katakana labels in the 8x8 font, 0000 ends
def labels(main):
    for o,t in LABELS.items():
        n=main.index(b'\0\0',o)-o>>1; assert len(t)<=n and all(main[o+1+2*i]==0xf1 for i in range(n)),hex(o)
        main[o:o+2*n]=b''.join(bytes(({' ':1}.get(c) or 0x1a+ord(c)-65,0xf1)) for c in t.ljust(n))
def menus(main):
    for o,rows in MENUS.items():
        e=o; old=[]
        while main[e:e+2]!=b'\xff\xff': old.append(main[e+2:e+5]); e+=5
        ys=sorted({r[0] for r in old}); assert len(ys)==len(rows) and all(r[2]==0x0e for r in old),hex(o)
        wide=max(sum(r[0]==y for r in old) for y in ys); new=b''
        for y,t in zip(ys,rows):
            x0=min(r[1] for r in old if r[0]==y); b=encode(t); assert len(b)<=2*wide,(hex(o),t)
            for i in range(0,len(b),2): new+=b[i:i+2]+bytes((y,x0+6*i,0x0e))
        assert len(new)<=e-o,(hex(o),len(new),e-o)
        main[o:e+2]=new+b'\xff'*(e+2-o-len(new))
def encode(t):
    """ASCII text -> text units; odd length is padded with a space"""
    b=t.encode('ascii'); assert all(32<=x<127 for x in b),t
    return b+b' '*(len(b)%2)
if __name__=='__main__':
    m=bytearray(open(__import__('sys').argv[1],'rb').read()); patch(m); print('ok',code()[1])
