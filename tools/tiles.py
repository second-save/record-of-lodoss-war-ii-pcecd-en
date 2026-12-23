"""tiles.py: the lists drawn with the 8x8 tile font (items, spells, monsters... in menus and shops).

A name is a string of tile-map words (tile | $F100) ended by 0000, reached through a table of file offsets placed
right before the names.  The font has capitals, digits and katakana, so English names are written in capitals.
The same lists exist as Shift-JIS text with the same lengths, which gives the tile of every katakana."""
import re,collections
TB=re.compile(rb'(?:(?:[\x01-\xff]\xf1)+\x00\x00){3,}')
ASC={'+':0x0f,' ':0x01,'-':0x69,**{str(i):0x10+i for i in range(10)},**{chr(65+i):0x1a+i for i in range(26)}}
SHORT=dict(SWORD='SWD',ARMOR='ARM',SHIELD='SHLD',STAFF='STF',POTION='POT',AMULET='AMLT',CROSSBOW='XBOW',SHORT='SHT',LONG='LNG',
 LIGHT='LT',HEAVY='HVY',GREAT='GRT',LEATHER='LTHR',PLATE='PLT',CHAIN='CHN',SCALE='SCL',RING='RNG',PROTECT='PROT',RESIST='RES',
 BOOTS='BTS',GIANT='GNT',DRAGON='DRGN',KNIGHT='KNT',SOLDIER='SLDR',WARRIOR='WAR',MASTER='MSTR',ELEMENTAL='ELEM',SUMMON='SUM',
 PROTECTION='PROT',FIRE='FIR',STORM='STRM',CURE='CUR',WEAPON='WPN',SPIRIT='SPRT',SHADOW='SHDW',HOLY='HLY',MAIL='ML',
 CASTLE='CSTL',KINGDOM='KDM',FOREST='FRST',CAVE='CAV',TEMPLE='TMPL',ISLAND='ISL',MOUNTAIN='MT',THE='',OF='')
def blobs(a):
    """[dict(base, tile=True, start, end, strings=[(start, position of its 0000, [pointer positions])])]"""
    out=[]; w=lambda p:a[p]|a[p+1]<<8
    for m in TB.finditer(a):
        s,e=m.span(); st=[s]+[i+2 for i in range(s,e-2,2) if a[i:i+2]==b'\0\0']; S=set(st)
        base=next((x-w(s-2) for x in st if x-w(s-2)>=0 and (x-w(s-2))%2048==0),None)
        if base is None or s-base>=0x10000: continue
        refs=collections.defaultdict(list); t=s
        while t-2>=base and base+w(t-2) in S: t-=2; refs[base+w(t)].append(t)
        if len(refs)>=3 and all(x in refs for x in st):
            out.append(dict(base=base,tile=True,start=s,end=e,strings=[(x,(st[i+1] if i+1<len(st) else e)-2,refs[x]) for i,x in enumerate(st)]))
    return out
def learn(a,text,tile,dec):
    """{tile: character} from the lists that exist in both forms (same number of names, same lengths)"""
    by=collections.defaultdict(list); votes=collections.defaultdict(collections.Counter)
    for b in text:
        if not b.get('pre'): by[(b['base'],tuple((e-p)//2 for p,e,r in b['strings']))].append(b)
    for b in tile:
        for o in by.get((b['base'],tuple((e-p)//2 for p,e,r in b['strings'])),[])[:1]:
            for (p,e,r),(q,f,_) in zip(b['strings'],o['strings']):
                for i,c in enumerate(dec(a[q:f])): votes[a[p+2*i]][c]+=1
    return {t:c.most_common(1)[0][0] for t,c in votes.items()}
def fit(t,n):
    """English name -> capitals of the tile font, at most n characters"""
    t=''.join(c for c in t.upper().replace("'",'') if c in ASC).strip()
    if len(t)<=n: return t
    t=re.sub(r' \+','+',' '.join(x for x in (SHORT.get(x,x) for x in t.split(' ')) if x))
    while len(t)>n:      # then the vowels of the longest word, from its end; then the spaces; then the end
        ws=t.split(' '); i=max(range(len(ws)),key=lambda i:len(re.sub(r'\+.*','',ws[i]))); m=list(re.finditer('[AEIOU]',ws[i][1:].split('+')[0]))
        if m and len(ws[i])>3: k=m[-1].start()+1; ws[i]=ws[i][:k]+ws[i][k+1:]; t=' '.join(ws)
        elif ' ' in t: t=t.replace(' ','',1)
        else: t=t[:n]
    return t
def encode(t): return b''.join(bytes((ASC[c],0xf1)) for c in t)
if __name__=='__main__':
    assert fit('Dagger +1',10)=='DAGGER+1' or fit('Dagger +1',10)=='DAGGER +1'
    for x in ('Bastard Sword +1','Leather Armor +2','Will-o\'-Wisp','Kastuul Crown','Giant Buster','Circlet of Knowledge'): print(x,'->',fit(x,10))
