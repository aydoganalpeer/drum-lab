"""Moeller topic (spec 5, Alper 15 Dec 2026): first in Teknik ve rudimentler ("Önce bu"), the explainer video and
play-along steps in Alper's order: Down–Up, then Down–Tap–Up; each with the right hand, the left hand and both.
Every step has anim 'moeller': the exercise page draws the play-along figure from the notes (accents X, sticking).
Safe to run again. After it: musescore.py apply, levels6.py, easier.py."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / 'exercises.json'
d = json.load(open(P))

TIP_DU = {'tr': 'Vuruşta Down: aksanı yukarıdan bırak, baget derinin 2–5 cm üstünde dursun. “Ve”de Up: hafif vur ve kolu kaldırarak bir sonraki aksana hazırlan. Önce “Yavaş izle”, sonra figürle birlikte çal.',
          'nl': 'Op de tel Down: laat het accent van boven vallen, de stok stopt 2–5 cm boven het vel. Op “en” Up: speel zacht en til de arm op voor het volgende accent. Eerst “Langzaam kijken”, dan samen met de figuur spelen.',
          'en': 'On the beat, Down: drop the accent from high and stop the stick 1–2 in above the head. On the “and”, Up: play softly and lift the arm for the next accent. First “Watch slowly”, then play along with the figure.'}
TIP_DTU = {'tr': 'Bir kol dalgasında üç nota: Down (aksan, alçakta dur), Tap (alçaktan alçağa), Up (hafif vur, kol kalkar). “1 trip let” diye say. Önce “Yavaş izle”.',
           'nl': 'Drie noten in één golf van de arm: Down (accent, laag stoppen), Tap (van laag naar laag), Up (zacht spelen, de arm gaat omhoog). Tel “1 trip let”. Eerst “Langzaam kijken”.',
           'en': 'Three notes in one wave of the arm: Down (accent, stop low), Tap (low to low), Up (play softly, the arm lifts). Count “1 trip let”. First “Watch slowly”.'}
BOTH = {'tr': ' İki elde: çalmayan el alçakta bekler, sırası gelmeden kalkar.',
        'nl': ' Met twee handen: de hand die niet speelt wacht laag en gaat pas vlak voor zijn beurt omhoog.',
        'en': ' With both hands: the hand that is not playing waits low and lifts just before its turn.'}
HANDS = [('r', 'R', {'tr': 'sağ el', 'nl': 'rechterhand', 'en': 'right hand'}),
         ('l', 'L', {'tr': 'sol el', 'nl': 'linkerhand', 'en': 'left hand'}),
         ('rl', None, {'tr': 'iki el', 'nl': 'twee handen', 'en': 'both hands'})]


def ex(kind, key, hand, label):
    du = kind == 'du'
    name = 'Down–Up' if du else 'Down–Tap–Up'
    sn = 'XxXxXxXx' if du else 'XxxXxxXxxXxx'
    st = hand * len(sn) if hand else ('RRRRLLLL' if du else 'RRRLLLRRRLLL')
    lab = dict(label)
    if not hand: lab = {k: v + (' (RRRR LLLL)' if du else ' (RRR LLL)') for k, v in label.items()}
    tip = TIP_DU if du else TIP_DTU
    if not hand: tip = {k: tip[k] + BOTH[k] for k in tip}
    return {'id': f'moe-{kind}-{key}', 'cat': 'rudiment', 'level': 1 if du else 2, 'ts': '4/4', 'sub': 2 if du else 3,
            'bpm': 60 if du else 50, 'goal': 100 if du else 90, 'anim': 'moeller',
            'title': {k: f'{name}: {lab[k]}' for k in lab}, 'tip': tip,
            'lines': [{'bars': [{'SN': sn}], 'st': st}], 'easy': []}


EXS = [ex(kind, key, hand, label) for kind in ('du', 'dtu') for key, hand, label in HANDS]

CH = [(3.6, {'tr': 'Oturuş', 'nl': 'Houding', 'en': 'Posture'}), (16.6, {'tr': 'Kamçı', 'nl': 'Zweep', 'en': 'The whip'}),
      (27.1, {'tr': 'Down–Up', 'nl': 'Down–Up', 'en': 'Down–Up'}), (49.1, {'tr': 'Down–Tap–Up', 'nl': 'Down–Tap–Up', 'en': 'Down–Tap–Up'}),
      (60.7, {'tr': 'Triplet', 'nl': 'Triolen', 'en': 'Triplets'}), (83.1, {'tr': 'Dikkat', 'nl': 'Let op', 'en': 'Watch out'})]

TOPIC = {
    'id': 'moeller', 'cat': 'rudiment', 'no': 0, 'mark': '★', 'first': True, 'level': 1,
    'title': {'tr': 'Moeller tekniği', 'nl': 'De moellertechniek', 'en': 'The Moeller technique'},
    'intro': {
        'tr': 'Moeller, kolun kamçı gibi hareketiyle tek bir hareketten birden çok nota çıkarma tekniği. Tempo yükselince hi-hat’te sekizlikleri ve tek elle onaltılıkları bu teknik olmadan çalamazsın; aksanlar da kendiliğinden gelir.\nÖnce videoyu izle, sonra adımları sırayla çal. Figür seninle aynı anda çalar; karşıdan görünüm ayna gibidir: senin sağ elin ekranın sağında.',
        'nl': 'Moeller is de techniek waarmee je met één zweepbeweging van de arm meerdere noten speelt. Als het tempo omhooggaat, speel je achtsten op de hi-hat en zestienden met één hand niet zonder deze techniek; de accenten komen er vanzelf bij.\nKijk eerst de video en speel dan de stappen op volgorde. De figuur speelt tegelijk met je mee; het vooraanzicht is gespiegeld: jouw rechterhand staat rechts op het scherm.',
        'en': 'Moeller is the technique of getting several notes out of one whip-like motion of the arm. Once the tempo goes up, you cannot play eighths on the hi-hat or one-handed sixteenths without it, and the accents come by themselves.\nWatch the video first, then play the steps in order. The figure plays along with you; the front view is a mirror: your right hand is on the right of the screen.'},
    'box': {'h': {'tr': 'Sabır işi', 'nl': 'Een kwestie van geduld', 'en': 'It takes patience'},
            'p': {'tr': 'Günde 5–10 dakika yeter. İlk haftalar yavaş gelir, bu normal. Yavaş tempoda, gevşek ve düzenli çalışırsan birkaç ayda oturur.',
                  'nl': '5–10 minuten per dag is genoeg. De eerste weken gaat het langzaam, dat is normaal. Speel langzaam, ontspannen en regelmatig, en binnen een paar maanden zit het erin.',
                  'en': '5–10 minutes a day is enough. The first weeks feel slow, and that is normal. Play slowly, loosely and every day, and within a few months it settles.'}},
    'video': {'src': 'media/moeller.mp4', 'poster': 'media/moeller.jpg', 'chapters': [[t, n] for t, n in CH]},
    'steps': [{'ex': e['id']} for e in EXS],
}

d['exercises'] = [e for e in d['exercises'] if not e['id'].startswith('moe-')] + EXS
d['topics'] = [t for t in d['topics'] if t['id'] != 'moeller']
i = next(k for k, t in enumerate(d['topics']) if t['cat'] == 'rudiment')
d['topics'].insert(i, TOPIC)
json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
print('moeller:', [e['id'] for e in EXS])
