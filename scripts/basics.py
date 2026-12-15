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

t = json.load(open(TJ))
t['lessons'] = [OTURUS if l['id'] == 'oturus' else l for l in t['lessons']]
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
print('basics: lesson oturus', len(OTURUS_STEPS), 'steps; topic baslangic')
