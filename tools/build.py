"""build.py: patched data tracks + cue in build/disc from the original Japanese disc (ORIG = folder holding the .cue)."""
import os,sys,shutil,json
sys.path.insert(0,os.path.dirname(__file__))
import disc,patch,tiles,credits,plates
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME='Record of Lodoss War II (Japan)'
ORIG=os.environ.get('ORIG',os.path.join(ROOT,'..',NAME,NAME))
MAIN=3*2048,75*2048      # the main program: sector 3, 75 sectors
def build(extra=None):
    os.makedirs(f'{ROOT}/build',exist_ok=True)
    iso=bytearray(disc.read_iso(f'{ORIG}/{NAME} (Track 02).bin'))
    m=bytearray(iso[MAIN[0]:MAIN[0]+MAIN[1]]); patch.patch(m); iso[MAIN[0]:MAIN[0]+MAIN[1]]=m
    if os.path.exists(f'{ROOT}/script/en.json'):
        import insert
        rep,notes=insert.apply(iso,json.load(open(f'{ROOT}/script/en.json'))); print(dict(rep))
        json.dump(notes,open(f'{ROOT}/build/notes.json','w'),indent=0)
    print('credit pages',credits.patch(iso)); print('name plates',plates.patch(iso))
    for o,jp,t in ((0x7CD1,'70f171f182f190f101f1','ITEMS'),(0x7CDB,'4cf169f17bf168f19df1','POTNS')):     # the shop's two shelves, tile words inside the main program
        assert bytes(iso[o:o+10])==bytes.fromhex(jp),hex(o); iso[o:o+10]=tiles.encode(t)
    if extra: extra(iso)
    out=f'{ROOT}/build/disc'; os.makedirs(out,exist_ok=True)
    for t in range(1,12):
        f=f'{NAME} (Track {t:02d}).bin'
        if t in (2,11):   # track 11 is a spare copy of the start of track 2
            if os.path.lexists(f'{out}/{f}'): os.remove(f'{out}/{f}')
            print('track',t,disc.write_track(f'{ORIG}/{f}',f'{out}/{f}',iso),'sectors changed')
        elif not os.path.lexists(f'{out}/{f}'): os.symlink(os.path.abspath(f'{ORIG}/{f}'),f'{out}/{f}')
    shutil.copy(f'{ORIG}/{NAME}.cue',f'{out}/{NAME}.cue')
    return iso
if __name__=='__main__': build()
