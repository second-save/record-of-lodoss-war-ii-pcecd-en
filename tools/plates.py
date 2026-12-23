"""plates.py: the party names and status words of the status boxes are drawn tiles (4 sectors at sector 447, 32 bytes a
tile, the picture is bit plane 3).  English is redrawn inside each plate's own tiles with the narrow font, proportionally."""
import font
SECTOR=447
PLATES={181:(4,'Slayn'),192:(4,'Spark'),197:(5,'Greevus'),202:(4,'Orson'),208:(5,'Aldonova'),213:(3,'Leaf'),218:(4,'Shiris'),
 224:(5,'Garrack'),229:(3,'Parn'),234:(4,'Redrick'),240:(3,'Ryna'),245:(3,'Deed'),
 190:(2,'Lev'),238:(2,'Cnf'),248:(2,'Psn'),250:(2,'Ill'),252:(2,'Stn'),254:(2,'Slp')}
NARROW=dict(a='20 54 54 78',c='38 44 44',d='38 44 44 7F',e='38 54 54 18',f='08 7E 09',k='7F 10 6C',l='7F',n='7C 04 04 78',o='38 44 44 38',
 p='FC 24 24 18',r='7C 08 04',s='48 54 54 24',t='04 3F 44',u='3C 40 40 7C',h='7F 04 04 78',y='1C A0 A0 7C')      # 4-pixel lower case: a name has to fit its plate
def cols(t):
    out=[]
    for c in t:
        g=[int(x,16) for x in (NARROW.get(c) or font.COLS.replace('\n','|').split('|')[ord(c)-32]).split()]
        while g and not g[0]: g=g[1:]
        while g and not g[-1]: g=g[:-1]
        out+=g+[0]
    return out[:-1]
def patch(iso):
    for t,(n,name) in PLATES.items():
        c=cols(name); assert len(c)<=8*n,(name,len(c)); c+=[0]*(8*n-len(c)); o=SECTOR*2048+t*32
        assert any(iso[o+17:o+32:2]),t
        for k in range(n):
            for r in range(8):      # font row r is bit r of a column; the plate keeps a blank first row like the originals
                b=sum(0x80>>i for i in range(8) if c[8*k+i]>>r&1)
                iso[o+k*32+2*r:o+k*32+2*r+2]=b'\xff\xff'; iso[o+k*32+16+2*r:o+k*32+18+2*r]=bytes((0xff,b))
    return len(PLATES)
