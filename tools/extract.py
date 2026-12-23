"""extract.py ISO OUT.json: text tables of Record of Lodoss War II (PC Engine CD).

Text is 16-bit little-endian Shift-JIS, FFFE = new line, FFFF = end.  Strings sit in blobs reached through tables of
16-bit offsets relative to the start of their file (files start on a sector)."""
import sys,re,json,hashlib,collections,os,bisect
import numpy as np
UNIT=rb'(?:[\x40-\xfc][\x81-\x9f\xe0-\xea]|\xfe\xff)'
BLOB=re.compile(rb'(?:(?:'+UNIT+rb')+\xff\xff)+')
def dec(b):
    """string bytes (without the terminator) -> text; '\n' for FFFE"""
    out=''
    for i in range(0,len(b),2):
        w=b[i]|b[i+1]<<8
        if w==0xfffe: out+='\n'
        else:
            try: out+=bytes([w>>8,w&255]).decode('sjis')
            except UnicodeDecodeError: out+='<%04x>'%w
    return out
def blobs(a):
    """[(start, [string start...], end)] for runs of strings that look like Japanese text"""
    out=[]; pos=0
    while True:
        m=BLOB.search(a,pos)
        if not m: break
        s=m.group(); st=[m.start()]; i=0
        while i<len(s):
            if s[i:i+2]==b'\xff\xff' and i+2<len(s): st.append(m.start()+i+2)
            i+=2
        if '<' not in dec(s.replace(b'\xff\xff',b'')[:400]): out.append((m.start(),st,m.end())); pos=m.end()
        else: pos=m.start()+1
    return out
def tables(a):
    """[dict(base, blob=(start,end), strings=[[start, [positions of the table words that point at it]]])] and the blobs without a table.
    A table is a run of at least 3 words (2 when the blob has 2 strings) pointing at string starts of the blob."""
    res=[]; lost=[]; N=len(a)
    W16=lambda p:a[p]|a[p+1]<<8
    for b0,st,b1 in blobs(a):
        ends={b0}|{i+2 for i in range(b0,b1,2) if a[i:i+2]==b'\xff\xff'}       # every place a string can start
        true=set(ends)
        ends|=set(range(b0,min(st[1] if len(st)>1 else b1,b0+64),2))            # bytes in front of the text may pass for text
        best=None
        for base in range((b0-0xffff+2047)//2048*2048,b0+1,2048):
            if base<0: continue
            fe=min(N,base+0x10000); want=np.array(sorted(x-base for x in ends if x<b1 and x-base<0x10000),dtype=np.int64)
            runs=[]
            for par in (0,1):
                w=np.frombuffer(a[base+par:fe-((fe-base-par)%2)],dtype='<u2').astype(np.int64); hit=np.isin(w,want)
                idx=[int(i) for i in np.nonzero(hit)[0]]; tr={x-base for x in true}; nxt=st[1]-base if len(st)>1 else -1
                # a start among the bytes in front only counts as the entry just before the one of the second string
                idx=[i for i in idx if int(w[i]) in tr or (i+1<len(w) and int(w[i+1])==nxt)]; k=0
                while k<len(idx):
                    j=k
                    while j+1<len(idx) and idx[j+1]==idx[j]+1: j+=1
                    t=base+par+2*idx[k]; n=j-k+1
                    v=[int(x) for x in w[idx[k]:idx[j]+1]]
                    if not (base+min(v)<=t<b1) and n>=3 and len(set(v))>=2: runs.append((t,n))
                    k=j+1
            score=sum(n for t,n in runs)
            if runs and (best is None or score>best[0]): best=(score,base,runs)
        if not best: lost.append((b0,b1,len(st))); continue
        _,base,runs=best; refs=collections.defaultdict(list)
        for t,n in runs:
            for i in range(n): refs[base+W16(t+2*i)].append(t+2*i)
        for x in [x for x in refs if x not in true and x!=min(refs)]: del refs[x]      # chance hits in the bytes before the text
        first=min(refs); starts=sorted({first}|{x for x in true if first<x<b1})
        res.append(dict(base=base,blob=(first,b1),strings=[[x,refs.get(x,[])] for x in starts]))
    return res,lost
NAME=re.compile(rb'(?:[\x40-\xfc][\x81-\x9f\xe0-\xea]){1,16}\xff\xff')
def records(a,bases):
    """place and people lists: a table of offsets (any order) to records [id][x][y][name][FFFF] that follow it.
    -> [dict(base, pre=3, strings=[(record, position of its FFFF, [pointer positions])])]"""
    out=[]
    for base in sorted(bases):
        f=a[base:base+0x10000]; R={}
        for m in NAME.finditer(f):
            for r in (m.start()-3,m.start()-1):          # the last two bytes of a record head can pass for a character
                if r>=0 and r+3<m.end()-2: R.setdefault(r,m.end()-2)
        if len(R)<3: continue
        b=np.frombuffer(f,dtype=np.uint8).astype(np.int64); w=b[:-1]|b[1:]<<8
        empty=[r-1 for r in R if r>0 and f[r-1]==0xFF]   # an offset may lead to an FF byte: no entry
        hit=np.nonzero(np.isin(w,np.array(list(R)+empty)))[0]; hs=set(int(x) for x in hit); done=set()
        for t in sorted(hs):
            if t in done: continue
            run=[t]
            while run[-1]+2 in hs: run.append(run[-1]+2)
            done.update(run); te=run[-1]+2
            tg=[int(w[x]) for x in run]; real=sorted({x for x in tg if x in R})
            if len(real)<3 or any(not 0<=x-te<1024 for x in tg): continue
            # only a record directly followed by the next one moves; the others keep their place
            refs=collections.defaultdict(list)
            for x,v in zip(run,tg):
                if v in R: refs[v].append(base+x)
            mv=[(x,y) for x,y in zip(real,real[1:]) if y==R[x]+2]      # a shop keeps its place: its stock list follows the name and is found some other way
            if len(mv)<2: continue
            out.append(dict(base=base,pre=3,start=base+real[0],end=base+R[real[-1]]+2,strings=[(base+x,base+R[x],refs[x]) for x,y in mv],
                            trail={base+x:y-R[x]-2 for x,y in mv},rest=[(base+x+3,base+R[x]) for x in real if x not in dict(mv)]))
    return out
def key(jp): return hashlib.sha1(jp.encode()).hexdigest()[:12]      # the script file names strings by a hash of the original
def end(a,p):
    """position of the FFFF unit that ends the string at p"""
    while a[p:p+2]!=b'\xff\xff': p+=2
    return p
def layout(a):
    """(blobs, fixed): blobs=[dict(base, start, end, strings=[(pos, end, [pointer positions])])] can be repacked;
    fixed=[(pos, end)] are strings nothing found points at: they can only be replaced in place"""
    res,lost=tables(a); blobs=[]; fixed=[]; seen=set()
    for r in res:
        ss=[(x,end(a,x),rf) for x,rf in r['strings']]
        if any(not rf for x,e,rf in ss[1:]) :      # a string without a pointer: something else may address it, nothing moves
            fixed+=[(x,e) for x,e,rf in ss]
        else: blobs.append(dict(base=r['base'],start=ss[0][0],end=r['blob'][1],strings=ss))
    # doubtful pointers pin their text: a word claimed by two blobs, or a "pointer" inside the text of a blob
    iv=sorted((b['start'],b['end']) for b in blobs); st=[x[0] for x in iv]
    def intext(p):
        j=bisect.bisect_right(st,p)-1
        return j>=0 and p<iv[j][1]
    cnt=lambda b:sum(len(rf) for x,e,rf in b['strings'])
    own=collections.defaultdict(list)
    for b in blobs:
        for x,e,rf in b['strings']:
            for r in rf: own[r].append(b)
    bad=[]
    for b in blobs:                  # of two blocks claiming a word, the one with the long table is believed
        n=cnt(b)
        for x,e,rf in b['strings']:
            if any(intext(r) or any(o is not b and (n<8 or cnt(o)*4>=n) for o in own[r]) for r in rf): bad.append(b); break
    for b in bad: blobs.remove(b); fixed+=[(x,e) for x,e,rf in b['strings']]
    for b0,b1,n in lost:
        x=b0
        while x<b1: e=end(a,x); fixed.append((x,e)); x=e+2
    used=set()
    for b in blobs:
        for x,e,rf in b['strings']: used.update(rf)
    recs=[]; top=0
    for r in sorted(records(a,{r['base'] for r in res}),key=lambda r:r['start']):
        if r['start']>=top and not any(intext(x) for x in (r['start'],r['end']-1)) and not any(x in used or intext(x) for p,e,rf in r['strings'] for x in rf):
            recs.append(r); top=r['end']
    st2=[r['start'] for r in recs]
    def inrec(p):
        j=bisect.bisect_right(st2,p)-1
        return j>=0 and p<recs[j]['end']
    fixed=[(x,e) for x,e in fixed if not inrec(x) and not inrec(e)]+[x for r in recs for x in r['rest']]
    return blobs+recs,fixed
if __name__=='__main__':
    a=open(sys.argv[1],'rb').read(); blobs,fixed=layout(a); out={}
    for hard,l in ((False,[(x+b.get('pre',0),e) for b in blobs for x,e,rf in b['strings']]),(True,fixed)):
        for x,e in sorted(l):
            jp=dec(a[x:e]); d=out.setdefault(key(jp),dict(jp=jp,max=e-x,at=x))
            if hard: d['hard']=True
    json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
    print('blobs',len(blobs),'strings',sum(len(b['strings']) for b in blobs),'fixed',len(fixed),'unique',len(out),'hard',sum('hard' in d for d in out.values()),'chars',sum(len(d['jp']) for d in out.values()))
