"""insert.py: put the English script (script/en.json, keyed by a hash of the Japanese) into the disc image."""
import collections,re,os,extract,tiles
NAME='￥＄♂♀¢£'; NUM='∴∞'      # replaced by the game with a name / a number
W=32                           # characters in a line of the message window
DIRS=((0xd2cf,92),(0xd487,101),(0xd6b5,150))       # file tables of the main program: [lba16][sectors][0]
def wrap(t,w=W):
    """break the lines longer than w at spaces"""
    out=[]
    for line in t.split('\n'):
        cur=None; n=0
        for word in line.split(' '):
            k=sum(12 if c in NAME else 6 if c in NUM else 0 if c=='§' else 1 for c in word)
            if cur is not None and n+1+k>w: out.append(cur); cur=word; n=k
            elif cur is None: cur=word; n=k
            else: cur+=' '+word; n+=1+k
        out.append(cur)
    return '\n'.join(out)
def encode(t):
    """text -> string bytes without the terminator: two ASCII characters a unit, anything else is one Shift-JIS unit"""
    b=bytearray(); run=0
    for c in t:
        if ' '<=c<='~': b.append(ord(c)); run+=1; continue
        if run%2: b.append(32)
        run=0
        if c=='\n': b+=b'\xfe\xff'
        else: s=c.encode('sjis'); assert len(s)==2,c; b+=bytes((s[1],s[0]))
    if run%2: b.append(32)
    return bytes(b)
def files(iso):
    """{first sector: sectors} of the files the main program knows"""
    m=iso[3*2048:3*2048+0x10000]
    return {m[s+4*i]|m[s+4*i+1]<<8:m[s+4*i+2] for s,n in DIRS for i in range(n)}
def cached(a):
    """extract.layout(a), kept in build/ between builds (it only depends on the original disc and on extract.py)"""
    import pickle,hashlib,os
    h=hashlib.sha1(a[:1<<20]+open(extract.__file__,'rb').read()).hexdigest()[:12]
    f=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'build',f'layout-{h}.pkl')
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    r=extract.layout(a); pickle.dump(r,open(f,'wb')); return r
def apply(iso,en):
    """iso: bytearray of the data track, changed in place; returns (counts, notes)"""
    a=bytes(iso); blobs,fixed=cached(a); rep=collections.Counter(); notes=[]
    def tr(pos,end):
        jp=extract.dec(a[pos:end]); t=en.get(extract.key(jp))
        return (jp,None) if t is None else (jp,encode(wrap(t)))
    ext=files(a); tail={}
    for l,c in ext.items():          # zeros at the end of a file are room for text
        e=(l+c)*2048; z=e
        while z>l*2048 and a[z-1]==0: z-=1
        if e-z>=64: tail[l]=[z+16+(z%2),e]
    owner=lambda base:next((l for l in tail if l*2048<=base<tail[l][1]),None)
    sure=set()                       # strings whose start is certain
    tb=tiles.blobs(a); tmap=tiles.learn(a,blobs,tb,extract.dec); rep['tile characters known']=len(tmap)
    blobs=blobs+tb
    groups=collections.defaultdict(list)
    for b in blobs:
        if not ('pre' in b and os.environ.get('NOREC')): groups[b['base']].append(b)      # NOREC=1: leave the name records alone (debugging)
    for base,bl in groups.items():   # the text of one file shares its room: a pointer reaches 64K from the base
        data=[]                      # [bytes to write, original bytes, Japanese, position, pointers]
        for b in bl:
            pre=b.get('pre',0)       # bytes of a record in front of its name
            for pos,end,refs in b['strings']:
                stop=end+2+b.get('trail',{}).get(pos,0)
                if b.get('tile'):    # a name in tiles: capitals, no longer than the longest Japanese name of its list
                    jp=''.join(tmap.get(a[i],'?') for i in range(pos,end,2)); t=en.get(extract.key(jp)); rep['tile names']+=1; rep['tile names translated']+=t is not None
                    d=a[pos:stop] if t is None else tiles.encode(tiles.fit(t,max((e-p)//2 for p,e,r in b['strings'])))+a[end:stop]
                    data.append([d,a[pos:stop],jp,pos,refs,t]); continue
                jp=extract.dec(a[pos+pre:end]); t=en.get(extract.key(jp)); sure.add(jp)
                rep['strings']+=1; rep['translated']+=t is not None
                d=a[pos:stop] if t is None else a[pos:pos+pre]+encode(t if pre else wrap(t))+a[end:stop]
                data.append([d,a[pos:stop],jp,pos,refs])
        t=tail.get(owner(base)); segs=[]
        for d in sorted(data,key=lambda d:d[3]):
            if segs and segs[-1][1]>=d[3]: segs[-1][1]=max(segs[-1][1],d[3]+len(d[1]))
            else: segs.append([d[3],d[3]+len(d[1])])
        def place():
            """address of every distinct string (longest first, first room that fits), or None when they do not fit"""
            room=[list(x) for x in segs]+([[t[0],min(t[1],base+0x10000)]] if t and t[0]>=base else []); at={}
            for d in sorted({d[0] for d in data},key=len,reverse=True):
                r=next((r for r in room if r[0]+len(d)<=r[1] and r[0]-base<0x10000),None)
                if r is None: return None
                at[d]=r[0]; r[0]+=len(d)
            return at,room[-1][0] if len(room)>len(segs) else None
        r=place()
        if r is None:                # too much text: first the tile names shrink to the length of the Japanese ones
            for d in data:
                if len(d)>5 and d[5] is not None and len(d[0])>len(d[1]): d[0]=tiles.encode(tiles.fit(d[5],len(d[1])//2-1))+d[1][-2:]; rep['tile names shortened']+=1
            r=place()
        while r is None:             # too much text: the longest translations go back to Japanese, and are reported
            i=max((i for i in range(len(data)) if data[i][0]!=data[i][1]),key=lambda i:len(data[i][0]))
            notes.append(('no room',extract.key(data[i][2]),hex(data[i][3]))); rep['no room']+=1; data[i][0]=data[i][1]; r=place()
        at,q=r
        if q is not None: t[0]=q
        for x,y in segs: iso[x:y]=b'\xff'*(y-x)
        for d,p in at.items(): iso[p:p+len(d)]=d
        for d in data:
            for x in d[4]: iso[x:x+2]=(at[d[0]]-base).to_bytes(2,'little')
    sure|={extract.dec(a[p:e]) for p,e in fixed if a[p-2:p]==b'\xff\xff'}
    forced={'83d58c3c61f3', 'cdac7d1c0e95', 'aafe9e409c43', '6cf877b30833'}      # short messages written inside the scripts, after a command byte (hashes, as in the script)
    text=lambda p:re.fullmatch('[\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef]',extract.dec(a[p:p+2]))
    for pos,end in fixed:            # nothing known points at these: same place, same room
        if a[pos-2:pos]!=b'\xff\xff':    # the start is a guess: bytes in front may be text, or the first bytes may not be
            c=[p for p in range(max(pos-80,0),end,2) if b'\xff\xff' not in a[p:pos] and (extract.dec(a[p:end]) in sure or extract.key(extract.dec(a[p:end])) in forced) and tr(p,end)[1] is not None]
            if c: pos=c[0]
            elif text(pos-2) and a[pos-5:pos-3]!=b'\xff\xff': rep['fixed, start unknown']+=1; notes.append(('start?',extract.key(extract.dec(a[pos:end])),hex(pos))); continue
        jp,d=tr(pos,end); rep['fixed']+=1
        if d is None: continue
        if len(d)>end-pos and extract.key(jp)+'~' in en: d=encode(en[extract.key(jp)+'~'])     # a short form for cramped places
        if len(d)>end-pos: notes.append(('cut',extract.key(jp),hex(pos),len(d),end-pos)); rep['cut']+=1; d=d[:end-pos]
        iso[pos:end+2]=d+b'\xff'*(end+2-pos-len(d)); rep['fixed, translated']+=1
    for b in blobs:                  # self-check: every pointer leads to a whole string
        if b.get('tile'): continue
        for pos,end,refs in b['strings']:
            for x in refs:
                p=b['base']+(iso[x]|iso[x+1]<<8)+b.get('pre',0); assert extract.end(iso,p)<p+4096
    return rep,notes
if __name__=='__main__':
    assert encode('Hi ￥!\nA')==b'Hi \x20\x8f\x81! \xfe\xffA ' and wrap('aaa bbb ccc',7)=='aaa bbb\nccc' and wrap('a\n\nb')=='a\n\nb'
    print('ok')
