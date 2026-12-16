"""Başlangıç (spec 6, Alper 15 Dec 2026): sitting, pedals and grip as step-by-step lessons with the 3D figure (LES in
index.html), written into theory.json (lessons 'oturus', 'bas-davul-teknigi', 'baget-tutusu') and a topic 'baslangic'
first in Teknik ve rudimentler (exercises.json). Lesson 1 (oturus) now; 2 and 3 stay "soon" until they are built.
Method only from the reference videos Alper sent; no names. Safe to run again."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TJ, EJ = ROOT / 'theory.json', ROOT / 'exercises.json'
CUT = ['tom', 'ftom', 'ride', 'crash', 'hh']   # the side view shows the drummer, snare and kick only
BODY = ['snare', 'kick', 'pedals'] + CUT        # sitting on the throne alone


def S(view, fit, h, p, notes=(), hide=(), anim=None, rest=False):
    st = {'view': view, 'fit': fit, 'h': h, 'p': p, 'notes': list(notes), 'hide': list(hide)}
    if rest: st['rest'] = True
    if anim: st['anim'] = anim
    return st


OTURUS_STEPS = [
    S('side', 'body', {'tr': 'Tabure yüksekliği', 'nl': 'Hoogte van de kruk', 'en': 'Throne height'},
      {'tr': 'Önce sadece tabureye otur, ayakların yerde. Kalça dizden biraz yüksek olsun: uyluklar dize doğru hafif aşağı iner, diz 90°’den biraz açık. Bu yükseklik pedallar ve trampet için başlangıç noktası.',
       'nl': 'Ga eerst alleen op de kruk zitten, voeten op de grond. Je heupen iets hoger dan je knieën: je dijen lopen licht naar beneden, je knie iets ruimer dan 90°. Vanaf deze hoogte zet je de pedalen en de snare.',
       'en': 'First sit on the throne alone, feet on the floor. Hips a little higher than the knees: the thighs slope slightly down, the knee a little more open than 90°. This height is the starting point for the pedals and the snare.'},
      ['hipKnee', 'knee'], BODY, rest=True),
    S('front', 'body', {'tr': 'Dört destek', 'nl': 'Vier steunpunten', 'en': 'Four supports'},
      {'tr': 'İki ayak ve iki oturma kemiği. Ağırlığını bu dördüne dengeli dağıt: ne pedallara yüklen ne geriye kaykıl. Kalça kaslarını gevşek bırak; sıkınca yükselirsin ve gövden daha az döner.',
       'nl': 'Twee voeten en twee zitbotjes. Verdeel je gewicht gelijk over deze vier: hang niet op de pedalen en zak niet naar achteren. Houd je bilspieren los; span je ze aan, dan kom je omhoog en draai je minder makkelijk.',
       'en': 'Two feet and two sit bones. Spread your weight evenly over these four: don’t lean into the pedals or slump back. Keep your glutes relaxed; squeeze them and you rise up and turn less easily.'},
      ['supports'], BODY, rest=True),
    S('side', 'body', {'tr': 'Dik ve rahat', 'nl': 'Rechtop en ontspannen', 'en': 'Upright and relaxed'},
      {'tr': 'Taburenin ön yarısına otur, sırtını dayama. Gövden kalçanın tam üstünde: tam kambur ile tam dik arasındaki rahat orta nokta. Çene değil göğüs yukarı, sanki yakandan hafifçe çekiliyorsun. Omuzlar aşağıda.',
       'nl': 'Zit op de voorste helft van de kruk, zonder rugleuning. Je romp recht boven je heupen: het ontspannen midden tussen helemaal krom en helemaal recht. Niet je kin maar je borst omhoog, alsof je zachtjes aan je kraag omhoog wordt getrokken. Schouders laag.',
       'en': 'Sit on the front half of the throne, no backrest. Your trunk right over your hips: the relaxed middle between fully slumped and fully straight. Not your chin but your chest goes up, as if your collar were gently pulled up. Shoulders down.'},
      ['back', 'chest'], BODY, rest=True),
    S('top', 'kit', {'tr': 'Önce pedallar', 'nl': 'Eerst de pedalen', 'en': 'Pedals first'},
      {'tr': 'Pedalları ayağının kendiliğinden durduğu yere koy, sonra davulları onlara getir. Kick sağ ayağın, hi-hat pedalı sol ayağın altında. İkisi de dizinin biraz önünde ve aşağı yukarı simetrik: gövden bir yana burulmasın.',
       'nl': 'Zet de pedalen waar je voeten vanzelf staan en breng dan de trommels naar ze toe. De kick onder je rechtervoet, het hi-hatpedaal onder je linker. Allebei iets voor je knie en ongeveer symmetrisch: je romp draait niet naar één kant.',
       'en': 'Put the pedals where your feet fall naturally, then bring the drums to them. Kick under the right foot, hi-hat pedal under the left. Both a little in front of the knee and roughly symmetrical, so your trunk doesn’t twist to one side.'},
      ['pedals'], ['snare', 'tom', 'ftom', 'ride', 'crash'], rest=True),
    S('side', 'snare', {'tr': 'Trampet', 'nl': 'Snare', 'en': 'Snare'},
      {'tr': 'Trampet bacaklarının arasında, dizlerinin hemen önünde ve düz; derisi uyluk hizasının 2–5 cm üstünde. Bagetler ortasına rahatça uzanmalı: ne kollarını uzatmalısın ne dirseklerini sıkıştırmalısın.',
       'nl': 'De snare tussen je benen, vlak voor je knieën en vlak; het vel 2–5 cm boven je dijen. De stokken komen makkelijk bij het midden: je strekt je armen niet en je drukt je ellebogen niet in.',
       'en': 'The snare between your legs, just in front of the knees, and flat; its head 1–2 in above the thighs. The sticks reach the centre easily: no stretched arms, no squeezed elbows.'},
      ['snareH'], CUT),
    S('front', 'hh', {'tr': 'Hi-hat', 'nl': 'Hi-hat', 'en': 'Hi-hat'},
      {'tr': 'Hi-hat trampetin solunda, yaklaşık 20 cm (bagetin yarısı kadar) yukarıda. Sağ el hi-hat’e uzanınca eller çaprazlanır; sol el altta trampete rahat vurabilmeli.',
       'nl': 'De hi-hat links van de snare, ongeveer 20 cm (een halve stok) hoger. Speelt je rechterhand de hi-hat, dan kruisen je handen; je linkerhand moet er onderdoor makkelijk de snare raken.',
       'en': 'The hi-hat left of the snare, about 8 in (half a stick) higher. When the right hand plays the hi-hat the hands cross; the left hand must reach the snare easily underneath.'},
      ['hhH'], ['ride', 'crash', 'ftom', 'tom', 'kick']),
    S('top', 'kit', {'tr': 'Tomlar ve ziller', 'nl': 'Toms en bekkens', 'en': 'Toms and cymbals'},
      {'tr': 'Gövdeni sağa sola çevir: bagetin ucunun çizdiği yay senin rahat bölgen. Tom, floor tom, ride ve crash bu yayın üstünde ya da hemen yanında olmalı. Eğilip uzanmak zorundaysan çalgıyı taşı, kendini değil.',
       'nl': 'Draai je romp naar links en rechts: de boog die de stokpunt maakt is je comfortzone. Tom, floor tom, ride en crash staan op of vlak bij die boog. Moet je leunen of reiken, verplaats dan het instrument, niet jezelf.',
       'en': 'Turn your trunk left and right: the arc the stick tip draws is your comfort zone. Tom, floor tom, ride and crash sit on or just beside that arc. If you have to lean or reach, move the instrument, not yourself.'},
      ['window', 'names'], [], 'yaw'),
    S('side', 'upper', {'tr': 'Kollar', 'nl': 'Armen', 'en': 'Arms'},
      {'tr': 'Omuzlar aşağıda ve gevşek, dirsekler gövdenin yanında. Baget trampetin ortasına vurduğunda dirsek 90–110° arası. Baget derinin hemen üstünde, ucu hafif aşağıda.',
       'nl': 'Schouders laag en los, ellebogen naast je romp. Raakt de stok het midden van de snare, dan staat je elleboog tussen 90 en 110°. De stok vlak boven het vel, de punt iets naar beneden.',
       'en': 'Shoulders down and loose, elbows by your sides. When the stick hits the centre of the snare, the elbow is between 90 and 110°. The stick just above the head, its tip slightly down.'},
      ['elbow'], CUT),
    S('side', 'body', {'tr': 'Denge testi', 'nl': 'Balanstest', 'en': 'Balance test'},
      {'tr': 'Taburede otururken iki ayağını pedallardan hafifçe kaldır. Öne ya da arkaya düşmüyorsan ağırlığın taburenin ortasında. Düşüyorsan oturduğun yeri ayarla.',
       'nl': 'Til op de kruk allebei je voeten een beetje van de pedalen. Val je niet naar voren of naar achteren, dan zit je gewicht midden op de kruk. Val je wel, verschuif dan waar je zit.',
       'en': 'Sitting on the throne, lift both feet a little off the pedals. If you don’t tip forward or back, your weight is over the middle of the throne. If you do, adjust where you sit.'},
      ['balance'], BODY, 'lift', rest=True),
    S('front', 'all', {'tr': 'Tam set', 'nl': 'Het hele drumstel', 'en': 'The whole kit'},
      {'tr': 'Sıra: önce tabure, sonra pedallar, trampet, hi-hat, en son tomlar ve ziller. Seti vücuduna göre kur, vücudunu sete göre değil. Çalmaya başlamadan omuzlarını bir kez gevşet ve bu duruşa dön.',
       'nl': 'De volgorde: eerst de kruk, dan de pedalen, de snare, de hi-hat, als laatste toms en bekkens. Bouw het drumstel om je lichaam heen, niet je lichaam om het drumstel. Laat voor je begint je schouders even zakken en kom terug in deze houding.',
       'en': 'The order: throne first, then pedals, snare, hi-hat, toms and cymbals last. Fit the kit to your body, not your body to the kit. Before you play, let your shoulders drop once and come back to this position.'},
      ['names']),
]

OTURUS = {'id': 'oturus', 'title': {'tr': 'Oturuş ve set düzeni', 'nl': 'Zithouding en opstelling', 'en': 'Posture and kit setup'},
          'intro': {'tr': 'Önce oturuşu kur, sonra seti sana göre yerleştir. Adım adım, üç yönden.',
                    'nl': 'Eerst je houding, dan het drumstel om je heen. Stap voor stap, van drie kanten.',
                    'en': 'First your posture, then the kit around you. Step by step, from three sides.'},
          'blocks': [{'t': 'fig', 'steps': OTURUS_STEPS}]}

KICKV = ['snare', 'tom', 'ftom', 'ride', 'crash', 'hh', 'legL', 'pedL']   # the right leg and the kick pedal
HHV = ['snare', 'tom', 'ftom', 'ride', 'crash', 'kick', 'legR', 'pedR']    # the left leg and the hi-hat pedal


def P(view, fit, h, p, notes, hide, anim=None, ped=None, beater=None):
    st = S(view, fit, h, p, notes, hide, anim, rest=True)
    st['ped'] = ped or {'R': 'up', 'L': 'up'}
    if beater: st['beater'] = beater
    return st


PEDAL_STEPS = [
    P('side', 'kickleg', {'tr': 'Ayak pedalda', 'nl': 'Voet op het pedaal', 'en': 'Foot on the pedal'},
      {'tr': 'Sağ ayağı kick pedalının üstüne koy: ayak pedalla aynı çizgide, parmak kökleri tahtanın üst yarısında. Ayak dizin biraz önünde durur; bacak rahat, ne gergin ne sıkışık.',
       'nl': 'Zet je rechtervoet op het bassdrumpedaal: de voet in één lijn met het pedaal, de bal van je voet op de bovenste helft van de plank. De voet staat iets voor de knie; het been ontspannen, niet gestrekt en niet gepropt.',
       'en': 'Put your right foot on the kick pedal: the foot in line with the pedal, the ball of the foot on the upper half of the board. The foot sits a little in front of the knee; the leg relaxed, not stretched and not cramped.'},
      ['kneeFoot'], KICKV),
    P('side', 'kickleg', {'tr': 'Heel up: topuk havada', 'nl': 'Heel up: hiel omhoog', 'en': 'Heel up'},
      {'tr': 'Topuğu kaldır, ağırlık ayağın ön tarafında (parmak köklerinde). Önce bu tekniği öğreniyoruz: daha güçlü ve hızlı çalar, çoğu davulcu bununla çalar.',
       'nl': 'Til je hiel op, het gewicht op de voorkant van je voet (de bal). Deze techniek leren we eerst: krachtiger en sneller, de meeste drummers spelen zo.',
       'en': 'Lift your heel; the weight is on the front of the foot (the ball). We learn this technique first: it is stronger and faster, and most drummers play this way.'},
      ['heelUp'], KICKV),
    P('side', 'kickleg', {'tr': 'Vuruş bacaktan gelir', 'nl': 'De slag komt uit het been', 'en': 'The stroke comes from the leg'},
      {'tr': 'Diz biraz kalkar, ayak tahtaya düşer: vuruş bilekten değil bacaktan gelir. Pedala bastırmıyorsun, ayağı bırakıyorsun. Kalça ve baldır gevşek. Önce yavaş, 60 BPM.',
       'nl': 'De knie gaat iets omhoog, de voet valt op de plank: de slag komt niet uit de enkel maar uit het been. Je drukt het pedaal niet, je laat je voet vallen. Heup en kuit ontspannen. Eerst langzaam, 60 BPM.',
       'en': 'The knee lifts a little and the foot drops onto the board: the stroke comes from the leg, not the ankle. You don’t push the pedal, you let the foot fall. Hips and calf relaxed. Slowly first, 60 BPM.'},
      ['count'], KICKV, 'kick'),
    P('side', 'kickleg', {'tr': 'Bırak (release)', 'nl': 'Loslaten (release)', 'en': 'Release'},
      {'tr': 'Vurduktan sonra ayağın ağırlığını hafifçe kaldır, tokmak deriden geri gelsin: ses açık ve uzun. Çoğu zaman böyle çalarsın.',
       'nl': 'Haal na de slag een beetje gewicht van je voet, zodat de klopper terugkomt van het vel: de klank is open en lang. Zo speel je meestal.',
       'en': 'After the stroke take a little weight off the foot so the beater comes back off the head: the sound is open and long. This is how you play most of the time.'},
      ['beater', 'count'], KICKV, 'kick', beater='release'),
    P('side', 'kickleg', {'tr': 'Göm (bury)', 'nl': 'Vasthouden (bury)', 'en': 'Bury'},
      {'tr': 'Vurduktan sonra ayağı tahtada bırak, tokmak deride kalsın: ses kısa ve dolu. İkisini de bilerek çalabilmelisin; tokmak kendiliğinden deride kalmasın, sen seç.',
       'nl': 'Laat na de slag je voet op de plank, zodat de klopper op het vel blijft: de klank is kort en vol. Je moet allebei bewust kunnen spelen; laat de klopper niet vanzelf op het vel liggen, kies het zelf.',
       'en': 'After the stroke leave the foot on the board so the beater stays on the head: the sound is short and full. You should be able to play both on purpose; don’t let the beater rest on the head by accident, choose it.'},
      ['beater', 'count'], KICKV, 'kick', beater='bury'),
    P('side', 'kickleg', {'tr': 'Heel down', 'nl': 'Heel down', 'en': 'Heel down'},
      {'tr': 'Topuk tahtada, hareket bilekten: sessiz ve yumuşak çalarken kullanılır, güç daha az. Heel up oturduktan sonra bunu da çalış.',
       'nl': 'De hiel op het pedaal, de beweging uit de enkel: voor zacht en stil spelen, met minder kracht. Oefen dit als heel up goed zit.',
       'en': 'The heel on the pedal, the motion from the ankle: for quiet, soft playing, with less power. Practise it once heel up sits well.'},
      ['ankle', 'count'], KICKV, 'kick', ped={'R': 'down', 'L': 'up'}),
    P('sideL', 'hhleg', {'tr': 'Hi-hat pedalı', 'nl': 'Hi-hatpedaal', 'en': 'Hi-hat pedal'},
      {'tr': 'Sol ayak hi-hat pedalında. Basınca ziller kapanır: kısa, net ses. Ayağı hafifçe kaldırınca açılır. Kapalı tutarken ayağın ağırlığı yeter, sıkma.',
       'nl': 'Je linkervoet op het hi-hatpedaal. Druk je, dan gaan de bekkens dicht: een korte, strakke klank. Til je de voet een beetje op, dan gaan ze open. Om hem dicht te houden is het gewicht van je voet genoeg, niet knijpen.',
       'en': 'Your left foot on the hi-hat pedal. Press and the cymbals close: a short, tight sound. Lift the foot a little and they open. To keep it closed the weight of your foot is enough, don’t squeeze.'},
      ['hhState'], HHV, 'hhoc'),
    P('sideL', 'hhleg', {'tr': 'Ayakla hi-hat: 2 ve 4', 'nl': 'Hi-hat met de voet: 2 en 4', 'en': 'Hi-hat with the foot: 2 and 4'},
      {'tr': 'Hi-hat’i ayakla çal: 2’de ve 4’te pedala bas, aralarda ayağı kaldır. Topuk havada, hareket yine bacaktan. Sesli say: 1 2 3 4.',
       'nl': 'Speel de hi-hat met je voet: druk op 2 en 4, til je voet daartussen op. Hiel omhoog, de beweging weer uit het been. Tel hardop: 1 2 3 4.',
       'en': 'Play the hi-hat with your foot: press on 2 and 4, lift the foot in between. Heel up, the motion again from the leg. Count out loud: 1 2 3 4.'},
      ['hhState', 'count'], HHV, 'chick'),
]

PEDALS = {'id': 'bas-davul-teknigi', 'title': {'tr': 'Bas davul ve hi-hat pedalı', 'nl': 'Bassdrum en hi-hatpedaal', 'en': 'Bass drum and hi-hat pedal'},
          'intro': {'tr': 'Ayakların tekniği: heel up ile bas davul, bırakma ve gömme, heel down, hi-hat pedalı. Sonra metronomla birlikte çal.',
                    'nl': 'De techniek van je voeten: bassdrum met heel up, loslaten en vasthouden, heel down, het hi-hatpedaal. Daarna samen met de metronoom spelen.',
                    'en': 'The technique of your feet: the bass drum with heel up, release and bury, heel down, the hi-hat pedal. Then play along with the metronome.'},
          'blocks': [{'t': 'fig', 'steps': PEDAL_STEPS},
                     {'t': 'h', 'text': {'tr': 'Metronomla birlikte çal', 'nl': 'Speel mee met de metronoom', 'en': 'Play along with the metronome'}},
                     {'t': 'ex', 'anim': 'pedal', 'cap': {'tr': 'Kick 4’lük: her vuruşta bir. 60 BPM’de başla, ayak gevşek kalsın.', 'nl': 'Kick in kwarten: één per tel. Begin op 60 BPM, de voet blijft los.', 'en': 'Kick in quarter notes: one per beat. Start at 60 BPM, keep the foot loose.'},
                      'ex': {'ts': '4/4', 'sub': 2, 'bpm': 60, 'lines': [{'bars': [{'BD': 'x-x-x-x-'}]}]}},
                     {'t': 'ex', 'anim': 'pedal', 'cap': {'tr': 'İki ayak: kick 1 ve 3’te, hi-hat ayağı 2 ve 4’te.', 'nl': 'Twee voeten: kick op 1 en 3, de hi-hatvoet op 2 en 4.', 'en': 'Both feet: kick on 1 and 3, the hi-hat foot on 2 and 4.'},
                      'ex': {'ts': '4/4', 'sub': 2, 'bpm': 60, 'lines': [{'bars': [{'BD': 'x---x---', 'HF': '--x---x-'}]}]}}]}

t = json.load(open(TJ))
def Hd(view, h, p, notes=(), anim=None, **kw):
    st = {'view': view, 'h': h, 'p': p, 'notes': list(notes)}
    if anim: st['anim'] = anim
    st.update(kw)
    return st


GRIP_STEPS = [
    Hd('balance', {'tr': 'Bagetin dengesi', 'nl': 'De balans van de stok', 'en': 'The balance of the stick'},
       {'tr': 'Bageti iki parmağının arasında gevşek tut ve trampete düşür. Arka uçtan ya da ortadan tutarsan az seker. Yaklaşık üçte birden tutunca en çok seker: denge noktası burası. Kendi bagetinle dene, en çok sektiği yeri bul.',
        'nl': 'Houd de stok los tussen twee vingers en laat hem op de snare vallen. Houd je hem bij het achtereind of in het midden vast, dan stuitert hij weinig. Op ongeveer een derde stuitert hij het meest: daar ligt het balanspunt. Probeer het met je eigen stok en zoek de plek waar hij het meest stuitert.',
        'en': 'Hold the stick loosely between two fingers and drop it on the snare. Held at the butt end or in the middle it bounces little. About a third up it bounces the most: that is the balance point. Try it with your own stick and find the spot where it bounces most.'},
       anim='bounce'),
    Hd('fulcrum', {'tr': 'Başparmak ve işaret parmağı', 'nl': 'Duim en wijsvinger', 'en': 'Thumb and index finger'},
       {'tr': 'Denge noktasında bageti başparmağının iç yüzü ile işaret parmağının ilk boğumu arasında tut. Burası menteşe: baget burada döner. Sadece tut, sıkma.',
        'nl': 'Houd de stok op het balanspunt tussen de binnenkant van je duim en het eerste kootje van je wijsvinger. Dat is het scharnier: hier draait de stok. Alleen vasthouden, niet knijpen.',
        'en': 'At the balance point, hold the stick between the pad of your thumb and the first joint of your index finger. This is the hinge: the stick pivots here. Just hold it, don’t squeeze.'},
       ),
    Hd('hand', {'tr': 'Diğer parmaklar', 'nl': 'De andere vingers', 'en': 'The other fingers'},
       {'tr': 'Orta, yüzük ve serçe parmak bagetin etrafına gevşekçe sarılır. Bagete değerler ama onu sıkmazlar; baget aralarında rahatça dönebilmeli.',
        'nl': 'Middel-, ring- en pink liggen los om de stok. Ze raken hem, maar knijpen niet; de stok moet er vrij tussen kunnen draaien.',
        'en': 'The middle, ring and little fingers wrap loosely around the stick. They touch it but don’t squeeze; the stick must be free to pivot between them.'},
       ['loose'], cam=[146, -18], roll=0, cam3=[180, -25, 16]),
    Hd('hand', {'tr': 'Arka uç avuçta', 'nl': 'Het achtereind in je hand', 'en': 'The butt end in your palm'},
       {'tr': 'Bagetin arka ucu avucunun etli kısmında, serçe parmak tarafında durur ve biraz dışarı çıkar. Bileğini bükünce baget onunla birlikte hareket eder.',
        'nl': 'Het achtereind ligt in het vlezige deel van je hand, aan de kant van je pink, en steekt er een stukje uit. Buig je je pols, dan beweegt de stok mee.',
        'en': 'The butt end sits in the fleshy heel of your hand, on the little-finger side, and sticks out a little. When you bend your wrist the stick moves with it.'},
       ['butt'], cam=[-150, 20], roll=0, cam3=[200, 15, 16]),
    Hd('hand', {'tr': 'Sıkma', 'nl': 'Niet knijpen', 'en': 'Don’t squeeze'},
       {'tr': 'Başparmak ile işaret parmağı arasında küçük bir boşluk olabilir, sorun değil. Asıl sorun bageti sıkmak: parmaklar kilitlenir, baget sekemez, ses boğulur, el çabuk yorulur. Bageti düşürmeyecek kadar tut, fazlasını değil.',
        'nl': 'Een kleine opening tussen duim en wijsvinger is geen probleem. Het probleem is knijpen: je vingers zitten vast, de stok kan niet stuiteren, de klank smoort en je hand wordt snel moe. Houd hem net vast genoeg om hem niet te laten vallen, niet meer.',
        'en': 'A small gap between thumb and index finger is fine. The problem is squeezing: the fingers lock, the stick can’t bounce, the sound chokes and your hand tires quickly. Hold it just enough not to drop it, no more.'},
       ['state'], 'tight', cam=[146, -18], roll=0, cam3=[180, -25, 16]),
    Hd('grips', {'tr': 'Üç tutuş', 'nl': 'Drie grepen', 'en': 'Three grips'},
       {'tr': 'Elin dönüşüne göre üç tutuş var. German: avuç aşağı, bilekten güç. French: başparmak yukarı, parmaklarla kontrol. American: ikisinin arası; elin sırtı çoğunlukla yukarıda, biraz dışa dönük. Biz American ile başlıyoruz; diğerlerini sonra, ses ve tempo isteyince kullanırsın.',
        'nl': 'Hoe je je hand draait geeft drie grepen. German: handpalm omlaag, kracht uit de pols. French: duim omhoog, controle met de vingers. American: ertussenin; de rug van je hand vooral naar boven, iets naar buiten gedraaid. We beginnen met American; de andere gebruik je later, als klank en tempo erom vragen.',
        'en': 'How you turn your hand gives three grips. German: palm down, power from the wrist. French: thumb up, control with the fingers. American: in between; the back of the hand mostly up, turned a little outwards. We start with American; you use the others later, when the sound and tempo call for them.'}),
    Hd('side', {'tr': 'Temiz ses: geri sekme', 'nl': 'Een schone klank: terugstuiteren', 'en': 'A clean sound: the rebound'},
       {'tr': 'Bageti yukarıdan bırak; deriye değsin ve geri seksin, elin bagetin geri dönüşünü takip etsin. Ses açık ve temiz çıkar. Vurmuyorsun, bırakıyorsun.',
        'nl': 'Laat de stok van boven vallen; hij raakt het vel en stuitert terug, je hand volgt hem omhoog. De klank is open en schoon. Je slaat niet, je laat vallen.',
        'en': 'Let the stick fall from up high; it touches the head and bounces back, and your hand follows it up. The sound is open and clean. You don’t hit, you let go.'},
       ['strokeLab'], 'stroke', stroke='full', fit='upper', hide=['tom', 'ftom', 'ride', 'crash', 'hh']),
    Hd('top', {'tr': 'Hep ortaya, hep aynı yere', 'nl': 'Altijd in het midden, op dezelfde plek', 'en': 'Always the centre, the same spot'},
       {'tr': 'İki bagetin ucu da trampetin ortasına, her seferinde aynı noktaya düşsün. Ortası en dolu ve en net sesi verir; kenara kaydıkça ses incelir ve değişir. Hep aynı yere vurursan her vuruş aynı sesi verir: düzgün çalmanın temeli bu. Kulağınla kontrol et: ses değişiyorsa vuruş yerin kayıyordur.',
        'nl': 'Laat de punten van beide stokken in het midden van de snare vallen, elke keer op dezelfde plek. Het midden geeft de volste en helderste klank; naar de rand toe wordt de klank dunner en anders. Speel je steeds op dezelfde plek, dan klinkt elke slag hetzelfde: dat is de basis van gelijk spelen. Controleer het met je oren: verandert de klank, dan verschuift je slagplek.',
        'en': 'Let the tips of both sticks land in the centre of the snare, on the same spot every time. The centre gives the fullest, clearest sound; towards the rim the sound gets thinner and changes. Play the same spot every time and every stroke sounds the same: that is the base of even playing. Check it with your ears: if the sound changes, your spot is drifting.'},
       ['center'], 'stroke', stroke='full', alt=True, fit='center', hide=['tom', 'ftom', 'ride', 'crash', 'hh']),
    Hd('side', {'tr': 'Yanlış: bastırmak', 'nl': 'Fout: drukken', 'en': 'Wrong: pressing'},
       {'tr': 'Vurduktan sonra bageti deride tutma, deriye bastırma: ses boğulur ve kısa çıkar. Değ ve bırak.',
        'nl': 'Houd de stok na de slag niet op het vel en druk hem er niet in: de klank smoort en wordt kort. Raak en laat los.',
        'en': 'Don’t keep the stick on the head after the stroke and don’t press it in: the sound chokes and is short. Touch and let go.'},
       ['strokeLab'], 'stroke', stroke='press', fit='upper', hide=['tom', 'ftom', 'ride', 'crash', 'hh']),
    Hd('side', {'tr': 'Yanlış: sıkmak', 'nl': 'Fout: knijpen', 'en': 'Wrong: squeezing'},
       {'tr': 'Bageti sıkı tutunca geri sekemez; onu kolunla kaldırman gerekir. Ses sert ve kısa olur, kol çabuk yorulur.',
        'nl': 'Knijp je de stok, dan kan hij niet terugstuiteren en moet je hem met je arm optillen. De klank wordt hard en kort, je arm wordt snel moe.',
        'en': 'Squeeze the stick and it can’t bounce back; you have to lift it with your arm. The sound is harsh and short, and the arm tires quickly.'},
       ['strokeLab'], 'stroke', stroke='tight', fit='upper', hide=['tom', 'ftom', 'ride', 'crash', 'hh']),
]

GRIP = {'id': 'baget-tutusu', 'title': {'tr': 'Baget tutuşu ve temel vuruş', 'nl': 'Stokken vasthouden en de basisslag', 'en': 'Holding the sticks and the basic stroke'},
        'intro': {'tr': 'Bagetin dengesi, doğru tutuş ve temiz ses: Moeller’den ve her şeyden önce.',
                  'nl': 'De balans van de stok, de juiste greep en een schone klank: vóór Moeller en al het andere.',
                  'en': 'The balance of the stick, the right grip and a clean sound: before Moeller and everything else.'},
        'blocks': [{'t': 'fig', 'steps': GRIP_STEPS},
                   {'t': 'h', 'text': {'tr': 'Yavaş dörtlükler', 'nl': 'Langzame kwarten', 'en': 'Slow quarter notes'}},
                   {'t': 'p', 'text': {'tr': 'Sağ sol sağ sol, her vuruş aynı yükseklikten, trampetin ortasına, hep aynı yere ve aynı sesle. 60 BPM’de başla; 40–60 BPM’de tamamen düzgün olunca hızlan. Figürle birlikte çal.',
                                       'nl': 'Rechts links rechts links, elke slag van dezelfde hoogte, in het midden van de snare, steeds op dezelfde plek en met dezelfde klank. Begin op 60 BPM; ga pas sneller als het op 40–60 BPM helemaal gelijk is. Speel mee met de figuur.',
                                       'en': 'Right left right left, every stroke from the same height, in the centre of the snare, on the same spot and with the same sound. Start at 60 BPM; go faster only once it is completely even at 40–60 BPM. Play along with the figure.'}},
                   {'t': 'ex', 'anim': 'moeller', 'cap': {'tr': 'Dörtlükler: R L R L', 'nl': 'Kwarten: R L R L', 'en': 'Quarter notes: R L R L'},
                    'ex': {'ts': '4/4', 'sub': 1, 'bpm': 60, 'stroke': 'full', 'lines': [{'bars': [{'SN': 'xxxx'}], 'st': 'RLRL'}]}}]}

NEWL = {'oturus': OTURUS, 'bas-davul-teknigi': PEDALS, 'baget-tutusu': GRIP}
t['lessons'] = [NEWL.get(l['id'], l) for l in t['lessons']]
# the three Başlangıç lessons last in the theory list, in the topic's order (prev / next follow it)
B3 = ['oturus', 'bas-davul-teknigi', 'baget-tutusu']
t['lessons'] = [l for l in t['lessons'] if l['id'] not in B3] + [next(l for l in t['lessons'] if l['id'] == i) for i in B3]
json.dump(t, open(TJ, 'w'), ensure_ascii=False, indent=1)

d = json.load(open(EJ))
TOPIC = {'id': 'baslangic', 'cat': 'rudiment', 'no': -1, 'mark': '1', 'first': True, 'level': 1,
         'badge': {'tr': '1. adım', 'nl': 'Stap 1', 'en': 'Step 1'},
         'title': {'tr': 'Başlangıç: oturuş, pedallar, tutuş', 'nl': 'Begin: zitten, pedalen, grip', 'en': 'Getting started: posture, pedals, grip'},
         'intro': {'tr': 'Davula oturmak, pedallara basmak ve bageti tutmak: her şeyin temeli. Üç ders, her biri adım adım çizimle ve ölçüleriyle.',
                   'nl': 'Zitten, de pedalen spelen en de stokken vasthouden: de basis van alles. Drie lessen, elk stap voor stap met tekening en maten.',
                   'en': 'Sitting, playing the pedals and holding the sticks: the base of everything. Three lessons, each step by step with drawings and measures.'},
         'lessons': ['oturus', 'bas-davul-teknigi', 'baget-tutusu'], 'steps': []}
d['topics'] = [x for x in d['topics'] if x['id'] != 'baslangic']
i = next(k for k, x in enumerate(d['topics']) if x['cat'] == 'rudiment')
d['topics'].insert(i, TOPIC)
json.dump(d, open(EJ, 'w'), ensure_ascii=False, indent=1)
print('basics: oturus', len(OTURUS_STEPS), 'steps, pedals', len(PEDAL_STEPS), 'steps, grip', len(GRIP_STEPS), 'steps; topic baslangic')
