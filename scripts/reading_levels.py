"""Writes the reading section (Nota okuma) into exercises.json: 16 levels, a mixed section with big tests,
and the rhythm exercise where the student picks the figures. The pieces themselves are made in the browser
(makeRead in index.html) from the figures listed here, so every exercise can give new notes any time.
Figures are written on a 16th grid ('x' note, '-' held, '.' rest, 'X' accent, 'f' flam, 'd' drag, 'F' accented flam);
each level is stored on the coarsest grid its figures allow. Run from the repo root: python3 scripts/reading_levels.py"""
import json
P='exercises.json'
d=json.load(open(P))
def T(tr,nl,en): return {"tr":tr,"nl":nl,"en":en}

Q,QR,H,HR,W='x---','....','x-------','........','x---------------'
DH='x-----------'
E,ERE,EER='x-x-','..x-','x-..'
DQE,SYN,EDQ='x-----x-','x-x---x-','x-x-----'
S4,ESS,SSE,SES,DES,SDE='xxxx','x-xx','xxx-','xx-x','x--x','xx--'
SR=['.xxx','..xx','.x.x','x.xx','xx.x']
ACC=['Xxxx','xXxx','xxXx','xxxX','XxxX','X-x-','x-X-','X---']

def down(cells):
    """coarsest grid (16ths=4, eighths=2, quarters=1) on which every figure can be written"""
    for f in (4,2):
        if all(all(i%f==0 or ch=='-' or (ch=='.' and c[0][i-i%f]=='.') for i,ch in enumerate(c[0])) for c in cells):
            return [[ ''.join(ch for i,ch in enumerate(c[0]) if i%f==0)]+c[1:] for c in cells],4//f
    return cells,4

# level: (title, cells [[fig, weight, sticking?]], focus figs, options)
L=[]
def lvl(title,cells,focus=(),**o): L.append(dict(title=title,cells=cells,focus=list(focus),**o))
lvl(T('Dörtlük nota ve dörtlük sus','Kwartnoten en kwartrusten','Quarter notes and quarter rests'),[[Q,3],[QR,1.2]])
lvl(T('İkilik ve birlik nota','Halve en hele noten','Half and whole notes'),[[Q,3],[QR,1],[H,2],[HR,1],[W,.6]],[H,HR,W],half=True,rests=2)
lvl(T('Sekizlik notalar','Achtste noten','Eighth notes'),[[Q,2],[QR,1],[H,1],[E,4]],[E],half=True)
lvl(T('Sekizlik sus','Achtste rusten','Eighth rests'),[[Q,2],[QR,1],[E,2],[ERE,3],[EER,2],[H,1]],[ERE,EER],half=True)
lvl(T('Bağlı notalar','Overgebonden noten','Tied notes'),[[Q,3],[QR,1],[E,3],[H,1],[ERE,1]],[],half=True,tie=(.75,.45,.4))
lvl(T('Noktalı dörtlük ve senkop','Gepunteerde kwart en syncope','Dotted quarter and syncopation'),[[Q,2],[E,2],[QR,1],[DQE,3],[SYN,3],[EDQ,1.5],[ERE,1],[H,1]],[DQE,SYN,EDQ],half=True,tie=(.15,.15,.15))
lvl(T('Ölçüler: 3/4, 2/4 ve 5/4','Maatsoorten: 3/4, 2/4 en 5/4','Time signatures: 3/4, 2/4 and 5/4'),[[Q,3],[QR,1],[H,1],[DH,1],[E,3],[ERE,1.5],[EER,1],[DQE,1],[SYN,1]],[],half=True,meters=('3/4','2/4','5/4'))
lvl(T('Onaltılıklar','Zestiende noten','Sixteenth notes'),[[Q,2],[E,2],[S4,4],[QR,1],[H,1],[ERE,1]],[S4],half=True)
lvl(T('Sekizlik ve onaltılık','Achtsten en zestienden','Eighths and sixteenths'),[[Q,1],[E,2],[S4,2],[ESS,4],[SSE,4],[QR,1]],[ESS,SSE])
lvl(T('Noktalı sekizlik','Gepunteerde achtste','Dotted eighth'),[[DES,4],[SDE,2],[SES,3],[E,1],[S4,1],[ESS,1],[SSE,1],[Q,1],[QR,.6]],[DES,SDE,SES])
lvl(T('Onaltılık suslar','Zestiende rusten','Sixteenth rests'),[[SR[0],3],[SR[1],2],[SR[2],2],[SR[3],2],[SR[4],2],[S4,1],[ESS,1],[SSE,1],[Q,1],[QR,.6],[ERE,1]],SR)
lvl(T('Sekizlik triplet','Achtste triolen','Eighth-note triplets'),[['xxx',4],['x--',2],['...',1],['x-x',2],['xx-',1],['.xx',1]],['xxx','x-x','xx-','.xx'],sub=3,st='alt')
lvl(T('Onaltılık triplet','Zestiende triolen','Sixteenth-note triplets'),[['xxxx--',4],['x--xxx',3],['xxxxxx',2],['x--x--',2],['x-----',1],['......',.6]],['xxxx--','x--xxx','xxxxxx'],sub=6,st='alt')
lvl(T('6/8 ölçü','6/8-maat','6/8 time'),[['x-x',3],['xxx',2],['x--',2],['xx-',1],['.xx',1],['...',1],['x-----',1]],['x-x','xxx'],sub=3,ts='6/8',half=True)
lvl(T('Aksan ve dinamik','Accenten en dynamiek','Accents and dynamics'),[[ACC[0],4],[ACC[1],2],[ACC[2],2],[ACC[3],2],[ACC[4],1],[ACC[5],2],[ACC[6],1],[ACC[7],1],[QR,.5]],ACC,st='alt',dyn1=True)
lvl(T('Süslemeli okuma: flam, drag, rulo','Lezen met versieringen: flam, drag, roffel','Reading with ornaments: flam, drag, roll'),[['f---',2,'R   '],['f-x-',2,'R L '],['d---',2,'R   '],['d-x-',1,'R L '],[E,2],[S4,1],['xxxxX---',2,'RRLLR   '],['FxFx',1,'RRLL'],[Q,1],[QR,.5]],['f---','f-x-','d---','d-x-','xxxxX---','FxFx'],st='alt')
TEMPO=[(60,100)]*7+[(50,80)]*4+[(60,92),(45,72),(46,72),(50,84),(50,76)]
GROUP=lambda n:1 if n<=5 else 2 if n<=11 else 3

old_intro={t['id']:t['intro'] for t in d['topics'] if t['cat']=='okuma'}
old_theory={t['id']:t.get('theory') for t in d['topics'] if t['cat']=='okuma'}
NEWN=lambda n:n if n<=4 else n+1           # old level -> new level (ties come in at 5)
intro={NEWN(n):old_intro['okuma-%d'%n] for n in range(1,16)}
theory={NEWN(n):old_theory['okuma-%d'%n] for n in range(1,16)}
intro[1]=T('Her vuruş bir dörtlük: 1, 2, 3, 4 diye say, her sayıda bir nota. Dörtlük sus, o vuruşta çalmadan saymaya devam etmek demek. Sayımı yüksek sesle söyle; susta da sayı devam eder. Trampette çal, ama önce alkışlayarak ya da “ta” diyerek de oku.',
 'Elke tel is een kwart: tel 1, 2, 3, 4, op elke tel een noot. Een kwartrust betekent: op die tel niet spelen maar wel doortellen. Tel hardop; ook in de rust gaat de tel door. Speel op de snare, maar lees het eerst ook eens door te klappen of “ta” te zeggen.',
 'Every beat is a quarter note: count 1, 2, 3, 4, one note on each count. A quarter rest means you keep counting without playing on that beat. Count out loud; the count goes on in the rest too. Play it on the snare, but also read it by clapping or saying “ta” first.')
intro[5]=T('Bağ (eğri çizgi), iki notayı tek bir nota yapar: ilk notayı çalarsın, bağlı ikinci notayı çalmaz, sayarak beklersin. Bağ çoğu zaman vuruşu ya da ölçü çizgisini aşan uzun bir notayı yazmak için kullanılır. Davulda ses uzamasa da sayım uzar: bağlı notanın sayısını içinden söyle, elini kaldırma.',
 'Een boog verbindt twee noten tot één: je speelt de eerste noot, de tweede (overgebonden) noot speel je niet, je telt hem uit. Een boog schrijft meestal een lange noot die over de tel of de maatstreep loopt. Op de drums klinkt de noot niet langer, maar de tel wel: zeg de tel van de overgebonden noot in jezelf en speel hem niet.',
 'A tie (curved line) joins two notes into one: you play the first note, you don’t play the tied second note, you count through it. A tie usually writes a long note that runs over the beat or the bar line. On drums the sound doesn’t get longer, but the count does: say the count of the tied note to yourself and don’t play it.')
intro[7]=T('Ölçü işaretindeki üstteki sayı bir ölçüdeki vuruş sayısını söyler. 3/4’te 1 2 3, 2/4’te 1 2, 5/4’te 1 2 3 4 5 sayılır; 1 her zaman ölçünün başı. Ritimler bildiğin ritimler, sadece ölçünün uzunluğu değişiyor. 3/4’te noktalı ikilik bütün ölçüyü doldurur.',
 'Het bovenste getal van de maatsoort zegt hoeveel tellen er in een maat zitten. In 3/4 tel je 1 2 3, in 2/4 1 2, in 5/4 1 2 3 4 5; 1 is altijd het begin van de maat. De ritmes ken je al, alleen de lengte van de maat verandert. In 3/4 vult een gepunteerde halve de hele maat.',
 'The top number of the time signature tells how many beats are in a bar. In 3/4 you count 1 2 3, in 2/4 1 2, in 5/4 1 2 3 4 5; 1 is always the start of the bar. The rhythms are ones you know; only the length of the bar changes. In 3/4 a dotted half fills the whole bar.')
intro[15]=T('Aksan (>) o notayı daha yüksekten ve güçlü çal demek; diğer notalar alçaktan. Dinamik işaretleri bütün cümlenin ses seviyesini söyler: p kısık, mp orta kısık, mf orta güçlü, f güçlü. Aksanlar her dinamikte duyulmalı: p’de de aksan diğer notalardan yüksek.',
 'Een accent (>) betekent: speel die noot hoger en harder, de andere noten laag. Dynamiektekens geven het volume van de hele zin: p zacht, mp half zacht, mf half luid, f luid. Accenten moet je in elke dynamiek horen: ook in p is het accent luider dan de rest.',
 'An accent (>) means play that note from higher up and stronger, the other notes low. Dynamic marks give the volume of the whole phrase: p soft, mp medium soft, mf medium loud, f loud. You should hear the accents at every dynamic: even in p the accent stands out.')
theory[5]='nota-degerleri';theory[7]=theory.get(7) or 'yapi-taslari'
# the lesson that explains each level's new thing (12 Dec: triplets went to rests, 6/8 to note values; 16 has no lesson yet)
theory={1:'nota-degerleri',2:'nota-degerleri',3:'nota-degerleri',4:'sus-noktali',5:'nota-degerleri',6:'sus-noktali',
        7:'olcu-isaretleri',8:'nota-degerleri',9:'nota-degerleri',10:'sus-noktali',11:'sus-noktali',12:'shuffle',
        13:'shuffle',14:'olcu-isaretleri',15:'nota-okuma',16:None}

TIP1=T('Bu seviyenin yeni figürü bolca geçer. Önce davul sesini kapat, sadece tıkla oku; takılırsan sesi aç ve dinle. Çalmadan önce alkışlayarak ya da sayarak söyle. “↻ Yeni nota” her basışta yeni bir etüt getirir.',
 'Het nieuwe figuur van dit niveau komt vaak voor. Zet eerst het drumgeluid uit en lees alleen met de klik; lukt het niet, zet het geluid aan en luister. Klap of zeg het ritme eerst voordat je speelt. “↻ Nieuwe noten” geeft elke keer een nieuwe etude.',
 'This level’s new figure comes up a lot. Turn the drum sound off first and read with only the click; if you get stuck, turn it on and listen. Clap or say the rhythm before you play it. “↻ New notes” gives a new etude every time.')
TIP2=T('Yeni figür önceki seviyelerle karışık. 4 ölçülük cümleleri hisset: her cümlenin sonunda kısa bir duruş var, ilk ölçüdeki motif sonra yine gelir. Dinamik işaretleri varsa (p kısık, mf orta, f güçlü) cümleyi o seste çal.',
 'Het nieuwe figuur door de vorige niveaus heen. Voel de zinnen van 4 maten: elke zin eindigt met een korte rust en het motief uit de eerste maat komt terug. Staan er dynamiektekens (p zacht, mf half luid, f luid), speel de zin dan op dat volume.',
 'The new figure mixed with the earlier levels. Feel the 4-bar phrases: every phrase ends with a short stop, and the motif from the first bar comes back. If there are dynamics (p soft, mf medium, f loud), play the phrase at that volume.')
TIPS=T('Sınav: bu seviye ve öncekiler karışık. Hedef tempoda iki kez üst üste hatasız çalarsan sonraki seviyeye geç. Her basışta yeni bir sınav gelir; ezberleyemezsin, okumak zorundasın.',
 'Toets: dit niveau en de vorige door elkaar. Speel je hem twee keer achter elkaar foutloos op doeltempo, ga dan naar het volgende niveau. Elke keer komt er een nieuwe toets; uit je hoofd leren kan niet, je moet lezen.',
 'Test: this level and the earlier ones mixed. If you can play it twice in a row without mistakes at the goal tempo, move on to the next level. Every press gives a new test; you can’t memorise it, you have to read it.')
ET=lambda t,s:{k:t[k]+' · '+s[k] for k in t}
S_E1,S_E2,S_SV=T('Etüt 1','Etude 1','Etude 1'),T('Etüt 2','Etude 2','Etude 2'),T('Seviye sınavı','Niveautoets','Level test')

def down_one(p,S):
    f=4//S
    return ''.join(ch for i,ch in enumerate(p) if i%f==0)
def straight(i): return L[i].get('sub') is None
exs=[];tops=[]
for i,lv in enumerate(L):
    n=i+1;b0,b1=TEMPO[i]
    def gen(stage):
        cells=[list(c) for c in lv['cells']]
        if stage>1 and straight(i) and n not in (15,16):
            have={c[0] for c in cells}
            for j in range(max(0,i-3),i):  # mix in the three levels before
                if straight(j) and j not in (14,15):
                    for c in L[j]['cells']:
                        if c[0] not in have: cells.append([c[0],round(c[1]*.5,2)]+c[2:]);have.add(c[0])
        ts=lv.get('ts','4/4')
        if lv.get('meters'): ts=lv['meters'][stage-1]
        B=int(ts.split('/')[0]) if ts!='6/8' else 2
        if lv.get('sub'): S=lv['sub']
        else:
            cells,S=down(cells)
        cells=[c for c in cells if len(c[0])/S<=B]
        g={"ts":ts,"sub":S,"cells":cells}
        if lv['focus']:
            fs={down_one(f,S) if not lv.get('sub') else f for f in lv['focus']}
            g["focus"]=[c[0] for c in cells if c[0] in fs]
        if stage==1 and lv['focus']: g["boost"]=3
        if lv.get('half'): g["half"]=True
        if lv.get('rests'): g["rests"]=lv['rests']
        if lv.get('st'): g["st"]=lv['st']
        if lv.get('tie'): g["tie"]=lv['tie'][stage-1]
        if (stage>1 and n>=3) or lv.get('dyn1'): g["dyn"]=True
        return g
    for stage,suf,tip,nb in ((1,'1',TIP1,8),(2,'2',TIP2,16),(3,'sinav',TIPS,16)):
        g=gen(stage)
        e={"id":"oku-%d-%s"%(n,suf),"cat":"okuma","builder":"read","notation":"read","level":GROUP(n),"ts":g["ts"],"sub":g["sub"],
           "bpm":b0,"goal":b1,"nb":nb,"nbs":[8,16],"gen":g,"title":ET(lv['title'],(S_E1,S_E2,S_SV)[stage-1]),"tip":tip}
        if stage==3: e["test"]=True
        exs.append(e)
    tops.append({"id":"okuma-%d"%n,"cat":"okuma","no":n,"level":GROUP(n),"title":lv['title'],"intro":intro[n],
                 "steps":[{"ex":"oku-%d-1"%n},{"ex":"oku-%d-2"%n}],"test":"oku-%d-sinav"%n,
                 "tags":"okuma reading lezen nota etüt etude "+lv['title']['tr']+" "+lv['title']['en'],"theory":theory.get(n)})

# mixed reading and big tests: everything that can share a grid
def union(idx,extra=()):
    cells=[];have=set()
    for j in idx:
        for c in L[j]['cells']:
            if c[0] not in have: cells.append(list(c));have.add(c[0])
    for c in extra:
        if c[0] not in have: cells.append(list(c));have.add(c[0])
    return cells
K1,S1=down(union(range(0,7)));K1=[c for c in K1 if len(c[0])/S1<=4]
K2,S2=down(union(range(2,11)))
up=lambda p:''.join(ch+('-' if ch!='.' else '.') for ch in p)
K3=[[up(c[0]),c[1]] for c in L[11]['cells']]+[list(c) for c in L[12]['cells']]
K4,S4_=down(union(list(range(7,11))+[14,15]))
MIX=[("oku-k-1",T('Karışık 1: dörtlükten senkoba','Gemengd 1: van kwart tot syncope','Mixed 1: quarters to syncopation'),{"ts":"4/4","sub":S1,"cells":K1,"half":True,"tie":.25,"dyn":True},(60,100),1),
     ("oku-k-2",T('Karışık 2: onaltılıklar','Gemengd 2: zestienden','Mixed 2: sixteenths'),{"ts":"4/4","sub":S2,"cells":K2,"half":True,"tie":.2,"dyn":True},(50,84),2),
     ("oku-k-3",T('Karışık 3: triplet','Gemengd 3: triolen','Mixed 3: triplets'),{"ts":"4/4","sub":6,"cells":K3,"st":"alt","dyn":True},(50,80),3),
     ("oku-k-4",T('Karışık 4: aksan ve süslerle','Gemengd 4: met accenten en versieringen','Mixed 4: with accents and ornaments'),{"ts":"4/4","sub":S4_,"cells":K4,"st":"alt","tie":.1,"dyn":True},(50,80),3)]
TIPK=T('Bütün seviyelerin figürleri karışık geliyor. Her basışta yeni bir parça: her gün bir tane oku. Önce alkışla ya da say, sonra çal.',
 'De figuren van alle niveaus door elkaar. Elke keer een nieuw stuk: lees er elke dag één. Klap of tel eerst, speel dan.',
 'Figures from all the levels, mixed. A new piece every time: read one every day. Clap or count first, then play.')
TIPB=T('Büyük sınav: 16 ölçü, bu bölümün bütün figürleri. Hedef tempoda iki kez üst üste hatasız çalabiliyorsan o bölümü bitirdin. Her basışta yeni bir sınav gelir.',
 'Grote toets: 16 maten, alle figuren van dit deel. Speel je hem twee keer achter elkaar foutloos op doeltempo, dan heb je dit deel af. Elke keer komt er een nieuwe toets.',
 'Big test: 16 bars, every figure of this part. If you can play it twice in a row without mistakes at the goal tempo, you have finished that part. Every press gives a new test.')
steps=[];BT=[]
for id_,title,g,(b0,b1),lv in MIX:
    exs.append({"id":id_,"cat":"okuma","builder":"read","notation":"read","level":lv,"ts":g["ts"],"sub":g["sub"],"bpm":b0,"goal":b1,"nb":16,"nbs":[8,16],"gen":g,"title":title,"tip":TIPK})
    steps.append({"ex":id_})
for k,(src,title) in enumerate([(0,T('Büyük sınav 1: dörtlükten senkoba','Grote toets 1: van kwart tot syncope','Big test 1: quarters to syncopation')),
                                (1,T('Büyük sınav 2: onaltılıklar','Grote toets 2: zestienden','Big test 2: sixteenths')),
                                (3,T('Büyük sınav 3: hepsi','Grote toets 3: alles','Big test 3: everything'))]):
    id_,_,g,(b0,b1),lv=MIX[src]
    e={"id":"oku-bs-%d"%(k+1),"cat":"okuma","builder":"read","notation":"read","level":lv,"ts":g["ts"],"sub":g["sub"],"bpm":b0,"goal":b1,"nb":16,"nbs":[16],"gen":dict(g),"title":title,"tip":TIPB,"test":True}
    exs.append(e);steps.append({"ex":e["id"]})
tops.append({"id":"okuma-karisik","cat":"okuma","no":17,"level":3,"title":T('Karışık okuma ve büyük sınavlar','Gemengd lezen en grote toetsen','Mixed reading and big tests'),
  "intro":T('Bütün seviyeler bitince ya da aralarında: her şeyin karışık geldiği okuma parçaları ve üç büyük sınav. Her alıştırma her basışta yeni nota getirir.',
            'Als alle niveaus klaar zijn, of tussendoor: leesstukken waarin alles door elkaar komt, en drie grote toetsen. Elke oefening geeft elke keer nieuwe noten.',
            'When all the levels are done, or in between: reading pieces with everything mixed, and three big tests. Every exercise gives new notes every time.'),
  "steps":steps,"tags":"okuma reading karışık gemengd mixed sınav toets test büyük grote big"})
# rhythmic solfège: its own section. Count and understand the notes before playing them: clap or say the rhythm.
# Short pieces (4 bars) at 60, from easy to hard; each level adds a figure, the new one comes in every bar.
SOLTIP=T('Önce çal tuşuna basıp dinle. Sonra tıkla birlikte alkışla ve sayıyı yüksek sesle söyle: notalarda alkış ve sesli sayı, suslarda sadece içinden sayı. Takılırsan tempoyu düşür. Rahatça sayabildiğinde “↻ Yeni ritim” ile yeni bir tane oku. Trampete, sayabildiğin ritmi taşı.',
 'Druk eerst op play en luister. Klap daarna mee met de klik en tel hardop: bij de noten klappen en hardop tellen, bij de rusten alleen in jezelf tellen. Lukt het niet, zet het tempo lager. Kun je het rustig tellen, lees dan een nieuw ritme met “↻ Nieuw ritme”. Neem pas naar de snare mee wat je kunt tellen.',
 'Press play first and listen. Then clap along with the click and count out loud: clap and say the count on the notes, count silently in the rests. If you get stuck, lower the tempo. When you can count it easily, read a new one with “↻ New rhythm”. Only take to the snare what you can count.')
SOL=[(T('Dörtlük nota ve dörtlük sus','Kwartnoten en kwartrusten','Quarter notes and rests'),['q','qr'],[],0),
     (T('İkilik ve birlik nota','Halve en hele noten','Half and whole notes'),['q','qr','h','hr','w'],['h','hr','w'],0),
     (T('Sekizlik nota','Achtste noten','Eighth notes'),['q','qr','h','e'],['e'],0),
     (T('Sekizlik sus','Achtste rusten','Eighth rests'),['q','qr','e','er'],['er'],0),
     (T('Onaltılık nota','Zestiende noten','Sixteenth notes'),['q','qr','e','s'],['s'],0),
     (T('Sekizlik ve onaltılık','Achtsten en zestienden','Eighths and sixteenths'),['q','qr','e','s','ess','sse'],['ess','sse'],0),
     (T('Onaltılık, sekizlik, onaltılık','Zestiende, achtste, zestiende','Sixteenth, eighth, sixteenth'),['q','e','er','s','ess','sse','ses'],['ses'],0),
     (T('Noktalı dörtlük ve senkop','Gepunteerde kwart en syncope','Dotted quarter and syncopation'),['q','qr','e','er','dq','syn'],['dq','syn'],0),
     (T('Noktalı sekizlik','Gepunteerde achtste','Dotted eighth'),['q','e','s','ess','sse','des'],['des'],0),
     (T('Onaltılık sus','Zestiende rusten','Sixteenth rests'),['q','e','s','ess','sse','sr'],['sr'],0),
     (T('Bağlı notalar','Overgebonden noten','Tied notes'),['q','qr','e','er','s','ess','sse','dq'],[],1),
     (T('Triplet','Triolen','Triplets'),['q','qr','tri'],['tri'],0),
     (T('Hepsi karışık','Alles door elkaar','Everything mixed'),['q','qr','h','e','er','dq','syn','s','ess','sse','ses','des','sr'],[],1)]
steps=[]
for k,(title,figs,fnew,tie) in enumerate(SOL):
    id_="solfej-%d"%(k+1)
    e={"id":id_,"cat":"solfej","builder":"rhythm","notation":"read","level":1 if k<4 else 2 if k<10 else 3,"ts":"4/4","sub":4,"bpm":60,"goal":90,
       "preset":figs,"fnew":fnew,"nb":8 if k==len(SOL)-1 else 4,"title":{l:"%d · %s"%(k+1,title[l]) for l in title},"tip":SOLTIP}
    if tie: e["tie"]=True
    exs.append(e);steps.append({"ex":id_})
exs.append({"id":"ritim-sec","cat":"solfej","builder":"rhythm","notation":"read","level":1,"ts":"4/4","sub":4,"bpm":70,"goal":110,"preset":['q','qr','e','s'],
  "title":T('Kendin seç: hangi figürler gelsin?','Kies zelf: welke figuren?','Pick your own: which figures?'),
  "tip":T('Hangi figürlerin geleceğini seç; örneğin sadece dörtlük nota, dörtlük sus, sekizlik ve onaltılık. Her basışta o figürlerle yeni bir ritim gelir. Önce alkışla ve sayarak söyle, sonra istersen trampette çal.',
          'Kies welke figuren er komen, bijvoorbeeld alleen kwartnoten, kwartrusten, achtsten en zestienden. Elke keer komt er een nieuw ritme met die figuren. Klap en tel het eerst hardop, speel het daarna eventueel op de snare.',
          'Pick which figures come up, for example only quarter notes, quarter rests, eighths and sixteenths. Every press gives a new rhythm with them. Clap it and count it out loud first, then play it on the snare if you like.')})
steps.append({"ex":"ritim-sec"})
tops.append({"id":"ritim-solfej","cat":"solfej","no":1,"level":1,"title":T('Ritmik solfej','Ritmische solfège','Rhythmic solfège'),
  "intro":T('Çalmadan önce saymayı ve notayı anlamayı öğren: her ritmi önce dinle, sonra alkışla ve sayarak söyle. Seviyeler kolaydan zora gider, her seviye bir figür ekler ve yeni figür her ölçüde gelir. Nota okuma (trampet) ayrı bir bölüm; burada amaç ritmi saymak.',
            'Leer tellen en de noten begrijpen voordat je speelt: luister eerst naar elk ritme, klap het dan en tel hardop. De niveaus gaan van makkelijk naar moeilijk; elk niveau voegt een figuur toe en het nieuwe figuur komt in elke maat. Noten lezen (snare) is een apart deel; hier gaat het om ritmes tellen.',
            'Learn to count and understand the notes before you play: listen to each rhythm first, then clap it and count out loud. The levels go from easy to hard; each adds a figure, and the new figure comes in every bar. Snare reading is a separate section; here the point is counting rhythms.'),
  "steps":steps,"tags":"ritim ritme rhythm solfej solfège alkış klappen clap söyle zeggen say okuma reading figür ta"})

# put it all in: old reading exercises and topics out, paths point at the new ids
oldex={e['id'] for e in d['exercises'] if e.get('cat') in ('okuma','solfej')}
d['exercises']=[e for e in d['exercises'] if e['id'] not in oldex]+exs
d['topics']=[t for t in d['topics'] if t.get('cat') not in ('okuma','solfej')]+tops
def mapid(kind,v):
    import re
    if kind=='d':
        m=re.fullmatch(r'okuma-(\d+)',v)
        return 'okuma-%d'%NEWN(int(m.group(1))) if m else v
    m=re.fullmatch(r'oku-(\d+)-(1|2|3|yeni|sinav)',v)
    if not m: return v
    n=NEWN(int(m.group(1)));sfx={'1':'1','2':'2','3':'2','yeni':'1','sinav':'sinav'}[m.group(2)]
    return 'oku-%d-%s'%(n,sfx)
# The paths were moved to the new level numbers once, on 11 Dec 2026. Doing it again shifts them by one level each run
# (that is what broke the reading path; scripts/fix_reading_links.py put it back), so it only runs on purpose.
REMAP_PATHS=False
for mode in (d['paths'] if REMAP_PATHS else []):
    P_=d['paths'][mode]
    if not isinstance(P_,list): continue
    for pth in P_:
        for st in pth.get('steps',[]) if isinstance(pth,dict) else []:
            out=[];seen=set()
            for it in st['items']:
                k=list(it.keys())[0]
                if isinstance(it[k],str): it={k:mapid(k,it[k])}
                key=json.dumps(it,sort_keys=True)
                if key not in seen: seen.add(key);out.append(it)
            st['items']=out
# reading path: ties before dotted notes, and a last step with the mixed pieces
for pth in d['paths']['pro']:
    if pth['id']=='okuma':
        s3=pth['steps'][2]
        if {"d":"okuma-5"} not in s3['items']: s3['items'].insert(0,{"d":"okuma-5"})
        s3['title']=T('Bağlı notalar, noktalı dörtlük ve senkop','Overgebonden noten, gepunteerde kwart en syncope','Tied notes, dotted quarter and syncopation')
        if not any({"d":"okuma-karisik"} in s['items'] for s in pth['steps']):
            pth['steps'].append({"title":T('Karışık okuma ve büyük sınavlar','Gemengd lezen en grote toetsen','Mixed reading and big tests'),
              "note":T('Her şey karışık: her gün yeni bir parça oku, sonra büyük sınavlar.','Alles door elkaar: lees elke dag een nieuw stuk, daarna de grote toetsen.','Everything mixed: read a new piece every day, then the big tests.'),
              "items":[{"d":"okuma-karisik"},{"e":"oku-k-1"},{"e":"oku-k-2"},{"e":"oku-bs-1"},{"e":"oku-bs-2"}]})
d['categories']=[c for c in d['categories'] if c['id']!='solfej']
if True:
    i=[c['id'] for c in d['categories']].index('okuma')
    d['categories'].insert(i+1,{"id":"solfej","mode":"pro","name":T('Ritmik solfej','Ritmische solfège','Rhythmic solfège'),
      "desc":T('Çalmadan önce saymayı öğren: ritmi alkışla ve sayarak söyle. Dörtlükten triplete 13 seviye, her seferinde yeni ritim; figürleri kendin de seçebilirsin.',
               'Leer tellen voordat je speelt: klap het ritme en tel hardop. 13 niveaus van kwartnoot tot triool, steeds een nieuw ritme; je kunt de figuren ook zelf kiezen.',
               'Learn to count before you play: clap the rhythm and count out loud. 13 levels from quarter notes to triplets, a new rhythm every time; you can pick the figures yourself too.')})
c=[c for c in d['categories'] if c['id']=='okuma'][0]
c['desc']=T('16 seviye: dörtlükten bağlı notalara, triplet, 6/8, aksan ve süslere. Her seviyede iki etüt ve sınav, her seferinde yeni nota. Sonunda karışık okuma ve büyük sınavlar.',
 '16 niveaus: van kwartnoten tot overgebonden noten, triolen, 6/8, accenten en versieringen. Per niveau twee etudes en een toets, steeds nieuwe noten. Aan het eind gemengd lezen en grote toetsen.',
 '16 levels: from quarter notes to ties, triplets, 6/8, accents and ornaments. Each level has two etudes and a test, new notes every time. At the end mixed reading and big tests.')
open(P,'w').write(json.dumps(d,indent=1,ensure_ascii=False))
print(len(exs),'reading exercises,',len(tops),'topics')
