"""Intro cast pages and ending staff roll: fixed pages of 12x12 cells stored as little-endian words after opcode $36,
0000 ends a page.  A page keeps its number of cells; a cell becomes two ASCII characters (see patch.py).
Rows are 16 cells (full-screen pages) or 14 cells (the scrolling roll).  PAGES: ISO offset -> {row: text}.
Name readings are the usual ones where the person is known, a best guess otherwise."""
A='Adesso e Fortuna'
PAGES={
 0x8f060:{2:'  CAST',4:'          Takeshi Kusao',6:'          Yumi Touma',8:'          Shuichi Ikeda',10:'          Hideyuki Tanaka'},
 0x8f28f:{4:'          Shinichiro Ohta',6:'          Ikuya Sawaki',8:'          Nobuhiko Kazama'},
 0x8f4be:{4:'          Yukimasa Kishino',6:'          Junko Hagimori',8:'          Yuko Nagashima'},
 0x8f6ed:{4:'          Takeshi Aono',6:'          Akira Kamiya',8:'          Ichiro Nagai'},
 0x18b0f2a:{2:'  Design',4:'          Mutsumi Ishikawa',6:'          Shin Sasaki',8:'          Tomoyuki Moriyama',10:'          Chie Nakamura',12:'          Madoka Watanabe'},
 0x18b112c:{2:'  Design',4:'          Mika Yamaguchi',6:'          Shinichi Nakamura',8:'          Tatsuya Otani',10:'          Yasushi Honma',12:'          Tetsuhide Iwawaki'},
 0x18b132e:{2:'  Design',4:'          Taro Wakabayashi',6:'          Takayuki Saito',8:'          Isao Oguchi',10:'          Yuichi Sano'},
 0x18b1530:{2:'  Design',4:'          Kazuhiro Narita',6:'          Kunihiko Nishikimi',8:'          Kunikichi Kuniyoshi',10:'          Sugeta Sugata',12:'          Sosuke Kashiwabara'},
 0x18b2451:{2:'  Insert Song',4:'"'+A+':',5:'      Flame and Eternity"',7:'    Lyrics/Music  Akino Arai',8:'    Arrangement   Mitsuo Hagita',9:'    Vocals        sherry'},
 0x18b2653:{2:'  Insert Song',4:'    "Fantasia of the Wind"',6:'    Lyrics/Music  Akino Arai',7:'    Arrangement   Mitsuo Hagita',8:'    Vocals        sherry'},
 0x18b2855:{2:'  Original Work / Supervision',4:'      Group SNE',6:'              Hitoshi Yasuda',8:'              Ryo Mizuno',10:'              Hiroshi Takayama'},
 0x18b2b9f:{2:'  Copyright / Production',5:'      Group SNE',7:'      Kadokawa Shoten',9:'      Humming Bird Soft',11:'      HUDSON SOFT'},
 0x18b348d:{0:'CAST'},
 0x18b34ab:{0:' Parn       Takeshi Kusao',1:' Deedlit    Yumi Touma'},
 0x18b351d:{0:' Kashue     Shuichi Ikeda',1:' Slayn      Hideyuki Tanaka'},
 0x18b358f:{0:' Spark      Shinichiro Ohta',1:' Garrack    Ikuya Sawaki',2:' Aldonova   Nobuhiko Kazama'},
 0x18b3601:{0:' Greevus    Yukimasa Kishino',1:' Ryna       Junko Hagimori',2:' Leaf       Yuko Nagashima'},
 0x18b3673:{0:' Wagnard    Takeshi Aono',1:' Ashram     Akira Kamiya',2:' Narration  Ichiro Nagai'},
 0x18b3775:{0:'STAFF'},
 0x18b3793:{0:'Executive Producer'},0x18b37b1:{0:'          Yuji Kudo'},
 0x18b3823:{0:'Program'},0x18b3841:{0:'          Yasuhiko Takeda',1:'          Masato Takahashi'},
 0x18b38b3:{0:'Planning and Direction'},0x18b38d1:{0:'          Takashi Shiba'},
 0x18b3943:{0:'Story'},0x18b3961:{0:'          Kiyotaka Ueda'},
 0x18b39d3:{0:'Message'},0x18b39f1:{0:'          Akihiko Imai'},
 0x18b3a63:{0:'System Design'},
 0x18b3a81:{0:'          Tetsutomo Era',1:'          Teruhito Abe',2:'          Yoshitake Matsukage'},
 0x18b3af3:{0:'          Makoto Kobayashi',1:'          Mikio Masuda',2:'          Mitsuru Endo'},
 0x18b3b65:{2:'          Mitsuru Endo'},
 0x18b3bbb:{0:'Design'},0x18b3bd9:{0:'          Noriyuki Shishikura'},
 0x18b3c4b:{0:'          Naoki Komiya',1:'          Takeshi Hasegawa',2:'          Naoki Narumi'},
 0x18b3cbd:{0:'          Hideyuki Nasu',1:'          Michihiro Honda',2:'          Shoji Imairi'},
 0x18b3d2f:{0:'Animation'},0x18b3d4d:{0:'    J.C.F',1:'  St. RareTrick'},
 0x18b3dbf:{0:'Sound Producer'},0x18b3ddd:{0:'          Keisuke Mitsui'},
 0x18b3e4f:{0:'Sound Director'},0x18b3e6d:{0:'          Shinichiro Sato'},
 0x18b3edf:{0:'Sound Engineer'},0x18b3efd:{0:'          Shiro Sakamoto'},
 0x18b3f6f:{0:'Music'},0x18b3f8d:{0:'          Takashi Tsumaki',1:'      BANG HEADS'},
 0x18b3fff:{0:'PSG'},0x18b401d:{0:'      BANG HEADS'},
 0x18b408f:{0:'Sound Management'},0x18b40ad:{0:'          Shinji Yoshikawa'},
 0x18b411f:{0:'Narration Cooperation'},0x18b413d:{0:'      Aoni Production',1:'              Toshio Furuichi',2:'      Studio Tavac'},
 0x18b41af:{0:'Special Thanks'},0x18b41cd:{0:'  Victor Musical Industries'},
 0x18b423f:{0:'          Jun Kimoto',1:'          Mikio Ueyama',2:'          Keigo Yasuda'},
 0x18b42b1:{0:'          Kaori Shiromizu',1:'          Yutaka Nagayama',2:'          Yutaka Sato'},
 0x18b4323:{0:'          Kenta Matsumoto',1:'          Takeshi Sawaguchi',2:'          Norihiro Kanie'},
 0x18b4395:{0:'          Teruyuki Fujita',1:'          Masako Ishikawa',2:'          Chikako Nakahama'},
 0x18b4407:{0:'Director'},0x18b4425:{0:'          Hitoshi Kozaki'},
 0x18b4497:{0:'Producer'},0x18b44b5:{0:'          Masanori Wake'},
}
def cells(iso,o):
    """number of cells of the page at o (kanji, or one of the game's own drawn characters: words 1..8)"""
    n=0
    while ((0x81<=iso[o+1]<=0x9F or 0xE0<=iso[o+1]<=0xEA) and 0x40<=iso[o]<=0xFC) or (iso[o+1]==0 and 1<=iso[o]<=8): o+=2; n+=1
    return n
def patch(iso):
    for o,rows in PAGES.items():
        n=cells(iso,o); assert n>=14 and bytes(iso[o+2*n:o+2*n+2])==b'\0\0' and iso[o-1] in (0x36,0),hex(o)
        w=14 if n%16 else 16; b=bytearray(b'\x40\x81'*n)
        for r,t in rows.items():
            if w==14 and t.startswith(' '*10): t=t[2:]            # the roll is narrower than the pages
            assert r<n//w and len(t)<=2*w,(hex(o),t); t=t.ljust(2*w)
            for c in range(w):
                if t[2*c:2*c+2]!='  ': b[2*(r*w+c):2*(r*w+c)+2]=bytes([ord(t[2*c])|0x80,ord(t[2*c+1])])     # bit 7: spread over the 16 px cell
        iso[o:o+2*n]=b
    return len(PAGES)
if __name__=='__main__':
    import sys; iso=bytearray(open(sys.argv[1],'rb').read()); print(patch(iso),'pages')
