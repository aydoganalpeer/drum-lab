"""Ritim alfabesi topic (Groove ve koordinasyon) and its theory lesson, after Benny Greb's The Language of Drumming (book
and DVD). Alper, 25 Dec 2026: "araştır, bunun gibi egzersizler koy ve açıkla", then "notalarla göstermek yerine DVD'de
anlattığı gibi" -> agreed (02:11, "Yap"): the letters with the method's names (A ●--- … P ----, triplets Q ●-- … X ---,
as on the method's poster), the exercises shown as letter cards (index.html drawLetters, `letters` on the exercise; one
tap shows the notes), in the order of the method (letters, then dynamics, sticking and rudiments on the snare, then the
letters on the kit, then words and a sentence), and the method credited in the lesson and the topic.
His exercises are not copied (his work, and CLAUDE.md): the letter rows, words and groupings here are my own.
Run from the repo root: python3 scripts/rhythm_alphabet.py (safe to run twice), then the pipeline (CLAUDE.md)."""
import json

P = 'exercises.json'
d = json.load(open(P))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}

# the 16 sixteenth-note letters and the 8 triplet letters (● played, – not), names as in the method
L4 = {'A': 'x---', 'B': '-x--', 'C': '--x-', 'D': '---x', 'E': 'xx--', 'F': '-xx-', 'G': '--xx', 'H': 'x--x',
      'I': 'x-x-', 'J': '-x-x', 'K': 'xxx-', 'L': '-xxx', 'M': 'x-xx', 'N': 'xx-x', 'O': 'xxxx', 'P': '----'}
L3 = {'Q': 'x--', 'R': '-x-', 'S': '--x', 'T': 'xx-', 'U': '-xx', 'V': 'x-x', 'W': 'xxx', 'X': '---'}
Q4, Q3, HH8 = 'x---' * 4, 'x--' * 4, 'x-x-' * 4
BB, B13 = '----x-------x---', 'x-------x-------'      # snare on 2 and 4; kick on 1 and 3


def st_grid(bars, key='SN', left=False):
    """sticking by the count: right on 1 and &, left on e and a (left=True: the other way round)"""
    a, b = ('L', 'R') if left else ('R', 'L')
    return ''.join(''.join((a if s % 2 == 0 else b) if c != '-' else ' ' for s, c in enumerate(bar[key])) for bar in bars)


def st_alt(bars, key='SN'):
    """triplets hand to hand: R L R L through the bar"""
    return ''.join(''.join(('R' if s % 2 == 0 else 'L') if c != '-' else ' ' for s, c in enumerate(bar[key])) for bar in bars)


def snare(letters, flam=False):            # a bar of four letters on the snare, kick on every beat
    s = ''.join(L4[x] for x in letters)
    return {"SN": s.replace('x', 'f') if flam else s, "BD": Q4}


def X(i, lv, goal, title, tip, bars, letters, st=None, sub=4, bpm=60):
    line = {"bars": bars}
    if st: line["st"] = st
    return {"id": i, "cat": "temel", "level": lv, "ts": "4/4", "sub": sub, "bpm": bpm, "goal": goal, "title": title, "tip": tip,
            "letters": letters, "lines": [line]}


CAP_SN = {"lane": "SN", "cap": T("Trampetin harfleri, vuruş başına bir. Kick her vuruşta çalar.", "De letters van de snare, één per tel. De kick speelt op elke tel.", "The snare’s letters, one per beat. The kick plays every beat.")}
CAP_ACC = {"lane": "SN", "mode": "acc", "cap": T("Harf = aksanlar (güçlü notalar); aradaki onaltılıklar hafif çalınır. Kick her vuruşta.", "Letter = de accenten (harde noten); de zestienden ertussen speel je zacht. Kick op elke tel.", "Letter = the accents (loud notes); the sixteenths in between are played soft. Kick on every beat.")}
CAP_FLAM = {"lane": "SN", "cap": T("Harfin her noktası bir flam. Kick her vuruşta.", "Elke stip van de letter is een flam. Kick op elke tel.", "Every dot of the letter is a flam. Kick on every beat.")}
CAP_BD = {"lane": "BD", "cap": T("Bas davulun harfleri. Ostinato: hi-hat sekizlik, trampet 2 ve 4’te.", "De letters van de bassdrum. Ostinato: hi-hat in achtsten, snare op 2 en 4.", "The bass drum’s letters. Ostinato: eighth-note hi-hat, snare on 2 and 4.")}
CAP_HH = {"lane": "HH", "cap": T("Hi-hat’in harfleri. Kick 1 ve 3’te, trampet 2 ve 4’te.", "De letters van de hi-hat. Kick op 1 en 3, snare op 2 en 4.", "The hi-hat’s letters. Kick on 1 and 3, snare on 2 and 4.")}
CAP_GH = {"lane": "SN", "mode": "ghost", "cap": T("Ghost notaların harfleri. 2 ve 4’te aksanlı trampet (orada P), hi-hat sekizlik, kick 1 ve 3’te.", "De letters van de ghostnoten. Op 2 en 4 de snare met accent (daar P), hi-hat in achtsten, kick op 1 en 3.", "The ghost notes’ letters. The accented snare on 2 and 4 (P there), eighth-note hi-hat, kick on 1 and 3.")}

HOW = T("Önce davulsuz: ayağınla dörtlük say, harfi alkışla ve hecelerini söyle. Sonra trampette: kick her vuruşta saat gibi, eller sayıya göre (1 ve &’de sağ, e ve a’da sol); çalmadığın yerde el havada iner kalkar, böylece her nota yerine düşer.",
        "Eerst zonder drums: tel de kwarten met je voet, klap de letter en zeg de lettergrepen. Dan op de snare: de kick op elke tel als een klok, de handen volgens de telling (rechts op 1 en &, links op e en a); waar je niet speelt, beweegt de hand in de lucht, zo valt elke noot op zijn plek.",
        "First without drums: count quarters with your foot, clap the letter and say its syllables. Then on the snare: the kick on every beat like a clock, the hands by the count (right on 1 and &, left on e and a); where you don’t play, the hand moves in the air, so every note lands in its place.")
plus = lambda a, b: {k: a[k] + " " + b[k] for k in a}

E1 = [snare([x] * 4) for x in 'ABCD'] + [snare(list('ABCD'))]
E2 = [snare([x] * 4) for x in 'EFGHIJ'] + [snare(list('IJHF'))]
E3 = [snare([x] * 4) for x in 'KLMNOP'] + [snare(list('KLMN'))]
E4 = [snare(list(w)) for w in ('ABCD', 'EFGH', 'IJKL', 'MNOP')]
E5 = [{"SN": L3[x] * 4, "BD": Q3} for x in 'QRSTUVWX'] + [{"SN": ''.join(L3[x] for x in w), "BD": Q3} for w in ('QRST', 'UVWX')]
E6 = [{"SN": ''.join('X' if c == 'x' else 'x' for c in L4[x]) * 4, "BD": Q4} for x in 'ABCDIJHM']
E7 = [snare(list(w)) for w in ('ABCD', 'EFGH', 'IJKL', 'MNOP')]                      # the same letters, left hand leads
E8 = [snare([x] * 4, flam=True) for x in 'ACIHEJ']
# on the kit the letters are read in sixteenths on every beat, A to P, two bars each (Alper, 25 Dec 03:13, with the
# method's bass drum letters clip: ostinato hi-hat in eighths + snare on 2 and 4, the kick reads the alphabet)
AP = 'ABCDEFGHIJKLMNOP'
E9 = [{"HH": HH8, "SN": BB, "BD": L4[x] * 4} for x in AP for _ in range(2)]
E10 = [{"HH": L4[x] * 4, "SN": BB, "BD": B13} for x in AP for _ in range(2)]
E11 = [{"HH": HH8, "SN": L4[x].replace('x', 'g') + 'X---' + L4[x].replace('x', 'g') + 'X---', "BD": B13} for x in 'DBJGL']
E12 = [snare([p, q, p, q]) for p, q in ('AG', 'HF', 'IJ', 'EG', 'MB', 'NC')]


def every(n, nbars):                          # all sixteenths, an accent every n of them, until it is back on 1
    return [{"SN": ''.join('X' if (b * 16 + s) % n == 0 else 'x' for s in range(16)), "BD": Q4} for b in range(nbars)]


def groups(sizes_per_bar):                    # all sixteenths, an accent at the start of every group
    out = []
    for sizes in sizes_per_bar:
        s = ''.join('X' + 'x' * (n - 1) for n in sizes); assert len(s) == 16, sizes
        out.append({"SN": s, "BD": Q4})
    return out


E13, E14, E15 = every(3, 3), groups([[3, 3, 2, 3, 3, 2], [3, 3, 3, 3, 4], [2, 3, 3, 3, 3, 2]]), every(5, 5)
E16 = every(7, 7)
E17 = [snare(list(w)) for w in ('AMIE', 'HIAP', 'AMIE', 'KLOA')]

new = [
  X("alfabe-1", 2, 90, T("Harfler A–D: tek nota", "Letters A–D: één noot", "Letters A–D: one note"),
    plus(T("A, B, C, D: vuruşun dört onaltılığından (1 e & a) sadece biri. A 1’de, B e’de, C &’de, D a’da. Her ölçüde bir harf; son ölçüde dördü art arda.",
           "A, B, C, D: van de vier zestienden van een tel (1 e & a) maar één. A op 1, B op e, C op &, D op a. Elke maat één letter; in de laatste maat alle vier achter elkaar.",
           "A, B, C, D: just one of the four sixteenths of a beat (1 e & a). A on 1, B on e, C on &, D on a. One letter per bar; in the last bar all four in a row."), HOW),
    E1, CAP_SN, st_grid(E1)),
  X("alfabe-2", 2, 90, T("Harfler E–J: iki nota", "Letters E–J: twee noten", "Letters E–J: two notes"),
    plus(T("Dört yerden ikisi: E (1 e), F (e &), G (& a), H (1 a), I (1 &), J (e a). Her ölçüde bir harf, son ölçüde dördü karışık. G ve J’de vuruşun kendisinde nota yok, kick tek başına: en zorları.",
           "Twee van de vier plekken: E (1 e), F (e &), G (& a), H (1 a), I (1 &), J (e a). Elke maat één letter, in de laatste maat vier door elkaar. Bij G en J staat er op de tel zelf geen noot, de kick staat alleen: die zijn het lastigst.",
           "Two of the four spots: E (1 e), F (e &), G (& a), H (1 a), I (1 &), J (e a). One letter per bar, four of them mixed in the last bar. G and J have no note on the beat itself, the kick is on its own: they are the hardest."), HOW),
    E2, CAP_SN, st_grid(E2)),
  X("alfabe-3", 3, 90, T("Harfler K–P: üç ve dört nota, boş harf", "Letters K–P: drie en vier noten, de lege letter", "Letters K–P: three and four notes, the empty letter"),
    plus(T("Dört yerden üçü: K (1 e &), L (e & a), M (1 & a), N (1 e a); O dördü birden, P hiç: boş harf de alfabenin harfi, kick sayar. Son ölçüde K L M N art arda.",
           "Drie van de vier plekken: K (1 e &), L (e & a), M (1 & a), N (1 e a); O alle vier, P niets: ook de lege letter hoort bij het alfabet, de kick telt door. In de laatste maat K L M N achter elkaar.",
           "Three of the four spots: K (1 e &), L (e & a), M (1 & a), N (1 e a); O all four, P none: the empty letter is part of the alphabet too, the kick keeps counting. In the last bar K L M N in a row."), HOW),
    E3, CAP_SN, st_grid(E3)),
  X("alfabe-hepsi", 3, 100, T("A’dan P’ye: bütün alfabe", "Van A tot P: het hele alfabet", "A to P: the whole alphabet"),
    plus(T("16 harf dört ölçüde, her vuruşta bir: A B C D, E F G H, I J K L, M N O P. Onaltılıkla yazılan her ritim bu harflerden kurulur. Önce harfin adını söyleyerek yavaş; ezberleyince kartlara bakmadan.",
           "16 letters in vier maten, één per tel: A B C D, E F G H, I J K L, M N O P. Elk ritme in zestienden is uit deze letters gebouwd. Eerst langzaam terwijl je de letter zegt; als je ze kent, zonder naar de kaarten te kijken.",
           "16 letters in four bars, one per beat: A B C D, E F G H, I J K L, M N O P. Every rhythm in sixteenths is built from these letters. Slowly at first, saying each letter; once you know them, without looking at the cards."), HOW),
    E4, CAP_SN, st_grid(E4)),
  X("alfabe-triplet", 3, 90, T("Harfler Q–X: triplet", "Letters Q–X: triolen", "Letters Q–X: triplets"),
    T("Vuruş üçe bölününce (1 trip let) sekiz harf: Q (1), R (trip), S (let), T (1 trip), U (trip let), V (1 let), W (hepsi), X (boş). Her ölçüde bir harf, son iki ölçüde her vuruşta başka biri. Önce davulsuz alkışla ve “1 trip let” say; trampette eller hiç durmadan sağ–sol sırayla, çalmadığın yerde havada.",
      "Als je de tel in drieën deelt (1 trip let), krijg je acht letters: Q (1), R (trip), S (let), T (1 trip), U (trip let), V (1 let), W (alle drie), X (leeg). Elke maat één letter, in de laatste twee maten op elke tel een andere. Klap eerst zonder drums en tel “1 trip let”; op de snare wisselen de handen steeds rechts–links, in de lucht waar je niet speelt.",
      "Split the beat in three (1 trip let) and you get eight letters: Q (1), R (trip), S (let), T (1 trip), U (trip let), V (1 let), W (all three), X (empty). One letter per bar, a different one on every beat in the last two bars. Clap first without drums and count “1 trip let”; on the snare the hands keep alternating right–left, in the air where you don’t play."),
    E5, CAP_SN, st_alt(E5), sub=3),
  X("alfabe-aksan", 3, 100, T("Dinamik harfler: aksanla", "Dynamische letters: met accenten", "Dynamic letters: with accents"),
    T("Bütün onaltılıklar çalınır, harf aksanla duyulur: harfin noktaları güçlü ve yukarıdan, diğerleri hafif ve alçaktan. Sırayla A, B, C, D, I, J, H, M. Eller sayıya göre sağ–sol hiç değişmez; değişen sadece baget yüksekliği.",
      "Alle zestienden worden gespeeld en de letter hoor je als accenten: de stippen van de letter hard en van hoog, de rest zacht en van laag. Op volgorde A, B, C, D, I, J, H, M. De handen spelen steeds rechts–links volgens de telling; alleen de stokhoogte verandert.",
      "All the sixteenths are played and the letter is heard as accents: the letter’s dots loud and from high up, the rest soft and from low. In order A, B, C, D, I, J, H, M. The hands always play right–left by the count; only the stick height changes."),
    E6, CAP_ACC, st_grid(E6)),
  X("alfabe-sol", 3, 100, T("Sticking: alfabe sol elle", "Sticking: het alfabet met links", "Sticking: the alphabet left-handed"),
    T("Aynı 16 harf, bu kez sol el başlar: 1 ve &’de sol, e ve a’da sağ. Harfler değişmez, sadece eller yer değiştirir. Amaç iki elin de her harfi aynı rahatlıkla çalması: sağla başlayınca nasıl geliyorsa sol elle de öyle gelene kadar yavaş çal.",
      "Dezelfde 16 letters, nu begint de linkerhand: links op 1 en &, rechts op e en a. De letters blijven hetzelfde, alleen de handen ruilen. Het doel: beide handen spelen elke letter even makkelijk. Speel langzaam tot het met links net zo voelt als met rechts.",
      "The same 16 letters, this time the left hand leads: left on 1 and &, right on e and a. The letters stay the same, only the hands swap. The goal is that both hands play every letter just as easily: play slowly until leading with the left feels like leading with the right."),
    E7, CAP_SN, st_grid(E7, left=True)),
  X("alfabe-flam", 3, 80, T("Rudiment harfleri: flam", "Rudimentletters: flams", "Rudiment letters: flams"),
    T("Harfin her noktası bir flam: ana vuruştan hemen önce öbür elle çok hafif bir süs notası. Sırayla A, C, I, H, E, J. Ana vuruş sayıya göre (1 ve &’de sağ, e ve a’da sol), süs notası hep öbür el. İki nota aynı anda değil, hemen arka arkaya: “flam”.",
      "Elke stip van de letter is een flam: vlak voor de hoofdslag een heel zachte voorslag met de andere hand. Op volgorde A, C, I, H, E, J. De hoofdslag volgt de telling (rechts op 1 en &, links op e en a), de voorslag is altijd de andere hand. De twee noten niet tegelijk, maar vlak na elkaar: “flam”.",
      "Every dot of the letter is a flam: a very soft grace note with the other hand just before the main stroke. In order A, C, I, H, E, J. The main stroke follows the count (right on 1 and &, left on e and a), the grace note is always the other hand. The two notes not together but just after each other: “flam”."),
    E8, CAP_FLAM, st_grid(E8)),
  X("alfabe-kick", 4, 90, T("Set harfleri: bas davul", "Drumstelletters: bassdrum", "Kit letters: bass drum"),
    T("Eller bir ostinato çalar ve hiç değişmez: hi-hat sekizlik, trampet 2 ve 4’te. Altta bas davul alfabeyi onaltılık okur: her vuruşta aynı harf, her harf iki ölçü, A’dan P’ye. Önce ostinatoyu oturt, sonra kick’i ekle. Vuruşun kendisinde kick olmayan harflerde (B, C, D, F, G, J, L, P) eller saati tutar, kick araya düşer: orada yavaşla. Hedef 90 BPM.",
      "De handen spelen een ostinato dat nooit verandert: hi-hat in achtsten, snare op 2 en 4. Daaronder leest de bassdrum het alfabet in zestienden: op elke tel dezelfde letter, elke letter twee maten, van A tot P. Zet eerst het ostinato neer, voeg dan de kick toe. Bij letters zonder kick op de tel zelf (B, C, D, F, G, J, L, P) houden de handen de tijd en valt de kick ertussen: speel daar langzamer. Doel 90 BPM.",
      "The hands play an ostinato that never changes: eighth-note hi-hat, snare on 2 and 4. Underneath, the bass drum reads the alphabet in sixteenths: the same letter on every beat, each letter for two bars, A to P. Get the ostinato steady first, then add the kick. In the letters with no kick on the beat itself (B, C, D, F, G, J, L, P) the hands keep the time and the kick falls in between: slow down there. Goal 90 BPM."),
    E9, CAP_BD, bpm=70),
  X("alfabe-hh", 4, 90, T("Set harfleri: hi-hat", "Drumstelletters: hi-hat", "Kit letters: hi-hat"),
    T("Kick 1 ve 3’te, trampet 2 ve 4’te, hiç değişmez; hi-hat (sağ el) alfabeyi onaltılık okur: her vuruşta aynı harf, her harf iki ölçü, A’dan P’ye. Sağ el zamanı tutmadığı için saati kick ve trampet taşır, iç saatin güçlenir. Hedef 90 BPM.",
      "Kick op 1 en 3, snare op 2 en 4, die veranderen nooit; de hi-hat (rechterhand) leest het alfabet in zestienden: op elke tel dezelfde letter, elke letter twee maten, van A tot P. De rechterhand houdt de tijd niet, dus dragen kick en snare de tijd: zo wordt je innerlijke klok sterker. Doel 90 BPM.",
      "Kick on 1 and 3, snare on 2 and 4, they never change; the hi-hat (right hand) reads the alphabet in sixteenths: the same letter on every beat, each letter for two bars, A to P. The right hand isn’t keeping time, so the kick and snare carry it, and your inner clock gets stronger. Goal 90 BPM."),
    E10, CAP_HH, bpm=70),
  X("alfabe-ghost", 5, 90, T("Set harfleri: ghost nota", "Drumstelletters: ghostnoten", "Kit letters: ghost notes"),
    T("Trampet 2 ve 4’te aksanlı; 1’de ve 3’te sol el bir harfi ghost notayla (çok hafif, baget trampetin hemen üstünden) çalar. Sırayla D, B, J, G, L. Hi-hat sekizlik ve kick 1 ve 3’te hiç değişmez. Ghost duyulmayacak kadar hafif değil ama aksanın yanında fısıltı gibi.",
      "Snare met accent op 2 en 4; op 1 en 3 speelt de linkerhand een letter als ghostnoten (heel zacht, de stok vlak boven de snare). Op volgorde D, B, J, G, L. De hi-hat in achtsten en de kick op 1 en 3 veranderen nooit. Een ghostnoot is niet onhoorbaar, maar naast het accent klinkt hij als gefluister.",
      "Accented snare on 2 and 4; on 1 and 3 the left hand plays a letter as ghost notes (very soft, the stick just above the snare). In order D, B, J, G, L. The eighth-note hi-hat and the kick on 1 and 3 never change. A ghost note isn’t inaudible, but next to the accent it sounds like a whisper."),
    E11, CAP_GH),
  X("alfabe-kelime", 3, 90, T("Kelimeler: iki harf", "Woorden: twee letters", "Words: two letters"),
    plus(T("İki harf sırayla tekrar edince bir kelime olur: 1 ve 3’te bir harf, 2 ve 4’te başka biri. Her ölçüde bir kelime: AG, HF, IJ (bütün onaltılıklar), EG, MB, NC. Kelimeyi söyleyerek çal (“A G A G”); sonra kendi kelimelerini kur.",
           "Als twee letters elkaar afwisselen, ontstaat een woord: op 1 en 3 de ene letter, op 2 en 4 de andere. Elke maat een woord: AG, HF, IJ (alle zestienden), EG, MB, NC. Speel terwijl je het woord zegt (“A G A G”); bouw daarna je eigen woorden.",
           "When two letters take turns they make a word: one letter on 1 and 3, another on 2 and 4. One word per bar: AG, HF, IJ (all the sixteenths), EG, MB, NC. Play it while saying the word (“A G A G”); then build your own words."), HOW),
    E12, CAP_SN, st_grid(E12)),
  X("alfabe-3lu", 4, 100, T("Kelimeler: 3’lü gruplama", "Woorden: groepen van drie", "Words: groups of three"),
    T("Onaltılıkları hep çal, her üç notada bir aksan. Vuruş dört onaltılık, kelime üç: aksan her vuruşta başka harf olur (H C B…) ve ancak üç ölçüde bir 1’e döner. Kick her vuruşta, saymayı bırakma; aksanı “1 2 3, 1 2 3” diye de say. Eller sayıya göre sağ–sol.",
      "Speel steeds alle zestienden, om de drie noten een accent. De tel heeft vier zestienden, het woord drie: het accent wordt op elke tel een andere letter (H C B…) en komt pas na drie maten weer op 1. De kick speelt op elke tel, blijf tellen; tel het accent ook als “1 2 3, 1 2 3”. De handen rechts–links volgens de telling.",
      "Keep playing all the sixteenths, an accent every three notes. The beat has four sixteenths, the word three: the accent becomes a different letter on every beat (H C B…) and only lands on 1 again after three bars. The kick plays every beat, keep counting; also count the accent as “1 2 3, 1 2 3”. Hands right–left by the count."),
    E13, CAP_ACC, st_grid(E13)),
  X("alfabe-332", 4, 100, T("Kelimeler: 3+3+2", "Woorden: 3+3+2", "Words: 3+3+2"),
    T("Üçlü kelimeler ikiliyle bitince ölçüye sığar. 1. ölçü: 3+3+2, iki kez. 2. ölçü: 3+3+3+3+4. 3. ölçü: 2+3+3+3+3+2. Bu aksanları groove’larda, ataklarda ve Latin ritimlerinde sık duyarsın. Onaltılıkları hep çal, aksanı yukarıdan.",
      "Woorden van drie passen in een maat als ze eindigen met een woord van twee. Maat 1: 3+3+2, twee keer. Maat 2: 3+3+3+3+4. Maat 3: 2+3+3+3+3+2. Deze accenten hoor je vaak in grooves, fills en Latijnse ritmes. Speel steeds alle zestienden, het accent van hoog.",
      "Words of three fit a bar when they end with a word of two. Bar 1: 3+3+2, twice. Bar 2: 3+3+3+3+4. Bar 3: 2+3+3+3+3+2. You hear these accents a lot in grooves, fills and Latin rhythms. Keep playing all the sixteenths, the accent from high up."),
    E14, CAP_ACC, st_grid(E14)),
  X("alfabe-5li", 5, 100, T("Kelimeler: 5’li gruplama", "Woorden: groepen van vijf", "Words: groups of five"),
    T("Aynı fikir beşle: her beş onaltılıkta bir aksan. Aksanın 1’e dönmesi beş ölçü sürer. Önce aksanları “1 2 3 4 5” diye say, sonra vuruşu (kick) dinleyerek; ikisini birden duymak bu çalışmanın amacı.",
      "Hetzelfde idee met vijf: om de vijf zestienden een accent. Het duurt vijf maten voordat het accent weer op 1 valt. Tel eerst de accenten als “1 2 3 4 5”, daarna luisterend naar de tel (de kick); allebei tegelijk horen is het doel van deze oefening.",
      "The same idea with five: an accent every five sixteenths. It takes five bars for the accent to come back to 1. First count the accents as “1 2 3 4 5”, then listen to the beat (the kick); hearing both at once is the point of this exercise."),
    E15, CAP_ACC, st_grid(E15)),
  X("alfabe-7li", 5, 100, T("Kelimeler: 7’li gruplama", "Woorden: groepen van zeven", "Words: groups of seven"),
    T("Yedili kelime: her yedi onaltılıkta bir aksan, yedi ölçüde bir 1’e döner. Uzun bir cümle gibi: aksanı “1 2 3 4 5 6 7” diye say, kick’i hiç kaybetme. Beşliden sonra çalış.",
      "Een woord van zeven: om de zeven zestienden een accent, na zeven maten weer op 1. Als een lange zin: tel het accent als “1 2 3 4 5 6 7” en verlies de kick nooit. Oefen dit na de groepen van vijf.",
      "A word of seven: an accent every seven sixteenths, back on 1 after seven bars. Like a long sentence: count the accent as “1 2 3 4 5 6 7” and never lose the kick. Practise it after the groups of five."),
    E16, CAP_ACC, st_grid(E16)),
  X("alfabe-cumle", 3, 100, T("Cümle: harflerden dört ölçü", "Zin: vier maten letters", "Sentence: four bars of letters"),
    plus(T("Harfler ve kelimeler bir cümle olur: dört ölçü, her vuruşta bir harf (A M I E, H I A P, A M I E, K L O A). Önce harfleri yüksek sesle oku, sonra çal. Sonra kendi cümleni kur: her ölçüye dört harf seç ve yaz.",
           "Letters en woorden vormen een zin: vier maten, op elke tel een letter (A M I E, H I A P, A M I E, K L O A). Lees de letters eerst hardop, speel ze dan. Bouw daarna je eigen zin: kies voor elke maat vier letters en schrijf ze op.",
           "Letters and words make a sentence: four bars, a letter on every beat (A M I E, H I A P, A M I E, K L O A). Read the letters out loud first, then play them. Then build your own sentence: choose four letters for every bar and write them down."), HOW),
    E17, CAP_SN, st_grid(E17)),
]
ORD = ['alfabe-1', 'alfabe-2', 'alfabe-3', 'alfabe-hepsi', 'alfabe-triplet',            # letters
       'alfabe-aksan', 'alfabe-sol', 'alfabe-flam',                                       # snare: dynamics, sticking, rudiments
       'alfabe-kick', 'alfabe-hh', 'alfabe-ghost',                                        # on the kit
       'alfabe-kelime', 'alfabe-3lu', 'alfabe-332', 'alfabe-5li', 'alfabe-7li',            # words
       'alfabe-cumle']                                                                    # a sentence
new.sort(key=lambda e: ORD.index(e['id']))
steps = [e['id'] for e in new]
E = d['exercises']; mine = {e['id'] for e in new}
old = [e['id'] for e in E if e['id'] in mine]
at = [e['id'] for e in E].index(old[0]) if old else ([e['id'] for e in E].index('kick-hiphop') + 1)
E[:] = [e for e in E if e['id'] not in mine]
at = min(at, len(E)); E[at:at] = new                       # all of them together, in the method's order
CREDIT = T("Yöntem: Benny Greb, The Language of Drumming (kitap ve DVD). Harflerin adları ve sırası onun alfabesindeki gibi; egzersizler bizim.",
           "Methode: Benny Greb, The Language of Drumming (boek en dvd). De namen en de volgorde van de letters zijn als in zijn alfabet; de oefeningen zijn van ons.",
           "Method: Benny Greb, The Language of Drumming (book and DVD). The names and order of the letters are as in his alphabet; the exercises are our own.")
topic = {"id": "ritim-alfabesi", "cat": "temel", "no": 7, "level": 2,
  "title": T("Ritim alfabesi: harfler, kelimeler, cümleler", "Ritmisch alfabet: letters, woorden, zinnen", "Rhythm alphabet: letters, words, sentences"),
  "intro": T(
    "Davul bir dil gibi öğrenilir: önce harfler, sonra kelimeler, sonra cümleler. Vuruşu dört onaltılığa (1 e & a) bölünce her yer çalınır ya da çalınmaz: 16 harf, A’dan P’ye. Üçe bölünce (1 trip let) 8 harf daha, Q’dan X’e. Onaltılık ve triplet ile yazılan her ritim bu harflerden kurulur, vuruş başına bir harf.\nSıra yöntemdeki gibi: önce harfler (davulsuz alkışla, sonra trampette), sonra dinamik, sticking ve flam harfleri, sonra harfler sette (bas davul, hi-hat, ghost), sonra kelimeler (3’lü, 5’li, 7’li gruplamalar) ve bir cümle. Egzersizler harf kartlarıyla açılır; “Nota”ya dokununca aynısı notayla görünür.\n" + CREDIT['tr'],
    "Drummen leer je als een taal: eerst letters, dan woorden, dan zinnen. Deel een tel in vier zestienden (1 e & a) en elke plek wordt gespeeld of niet: 16 letters, van A tot P. In drieën (1 trip let) komen er 8 bij, van Q tot X. Elk ritme in zestienden of triolen is uit deze letters gebouwd, één letter per tel.\nDe volgorde is die van de methode: eerst de letters (klappen zonder drums, dan op de snare), dan dynamiek-, sticking- en flamletters, dan de letters op het drumstel (bassdrum, hi-hat, ghostnoten), dan woorden (groepen van drie, vijf en zeven) en een zin. De oefeningen openen met letterkaarten; tik op “Noten” om hetzelfde in noten te zien.\n" + CREDIT['nl'],
    "You learn drumming like a language: first letters, then words, then sentences. Split a beat into four sixteenths (1 e & a) and every spot is either played or not: 16 letters, A to P. Split it in three (1 trip let) and there are 8 more, Q to X. Every rhythm in sixteenths or triplets is built from these letters, one letter per beat.\nThe order is the method’s: first the letters (clapped without drums, then on the snare), then dynamic, sticking and flam letters, then the letters on the kit (bass drum, hi-hat, ghost notes), then words (groups of three, five and seven) and a sentence. The exercises open with letter cards; tap “Notation” to see the same in notes.\n" + CREDIT['en']),
  "theory": "ritim-alfabesi",
  "steps": [{"ex": s} for s in steps],
  "tags": "ritim alfabesi harf kelime cümle alfabe rhythm alphabet letters words syntax benny greb language of drumming ritmisch alfabet onaltılık triplet aksan flam ghost",
  "easy": [{"d": "kick16"}]}
TP = d['topics']; tids = [t['id'] for t in TP]
if 'ritim-alfabesi' in tids:
    topic['no'] = TP[tids.index('ritim-alfabesi')]['no']; TP[tids.index('ritim-alfabesi')] = topic
else:
    for t in TP:
        if t.get('cat') == 'temel' and t.get('no', 0) >= 7: t['no'] += 1
    TP.insert(tids.index('shuffle'), topic)
assert all(any(e['id'] == s for e in E) for s in steps)
json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)

TH = json.load(open('theory.json'))
EX = lambda bars, cap, letters, sub=4, st=None: {"t": "ex", "cap": cap, "ex": {"ts": "4/4", "sub": sub, "bpm": 60, "letters": letters, "lines": [dict({"bars": bars}, **({"st": st} if st else {}))]}}
lesson = {"id": "ritim-alfabesi", "title": T("Ritim alfabesi", "Het ritmische alfabet", "The rhythm alphabet"),
  "intro": T("Vuruş başına bir harf: A’dan P’ye 16 onaltılık harfi, Q’dan X’e 8 triplet harfi.", "Eén letter per tel: 16 zestiendenletters van A tot P, 8 triolenletters van Q tot X.", "One letter per beat: 16 sixteenth-note letters A to P, 8 triplet letters Q to X."),
  "blocks": [
    {"t": "p", "text": CREDIT},
    {"t": "p", "text": T(
      "Konuşmayı harflerle öğreniriz; davulda da aynısı olur. Bir vuruşu dört onaltılığa böl ve say: “1 e & a”. Bu dört yerin her biri ya çalınır (●) ya çalınmaz (–). Bütün ihtimaller 16 tane: tek notalı A B C D, iki notalı E F G H I J, üç notalı K L M N, dördü birden O ve hiç çalmamak P. Onaltılıkla yazılmış her ritim, vuruş vuruş bu harflerin art arda gelmesidir.",
      "Praten leer je met letters; op de drums gaat het net zo. Deel een tel in vier zestienden en tel: “1 e & a”. Elk van die vier plekken wordt gespeeld (●) of niet (–). Er zijn 16 mogelijkheden: met één noot A B C D, met twee E F G H I J, met drie K L M N, alle vier O, en niets P. Elk ritme in zestienden is, tel voor tel, een rij van deze letters.",
      "We learn to speak with letters; on the drums it works the same way. Split a beat into four sixteenths and count: “1 e & a”. Each of those four spots is either played (●) or not (–). There are 16 possibilities: one note A B C D, two notes E F G H I J, three notes K L M N, all four O, and nothing P. Every rhythm written in sixteenths is, beat by beat, a row of these letters.")},
    EX(E4, T("16 harf, vuruş başına bir.", "16 letters, één per tel.", "16 letters, one per beat."), CAP_SN, st=st_grid(E4)),
    {"t": "h", "text": T("Nasıl çalışılır?", "Hoe oefen je?", "How to practise")},
    {"t": "ul", "items": T(
      ["Önce davulsuz: ayağınla dörtlük say, harfi alkışla ve hecelerini söyle.",
       "Sonra trampette: kick her vuruşta, eller sayıya göre (1 ve &’de sağ, e ve a’da sol). Çalmadığın yerde el havada iner kalkar.",
       "Her harfi bir ölçü tekrar et, sonra dört harfi art arda. Metronomla yavaş başla, harfi bilince hızlan.",
       "Harfi bilince taşı: aksan yap, sol elle başla, flam’la çal, bas davula, hi-hat’e, ghost notaya koy."],
      ["Eerst zonder drums: tel de kwarten met je voet, klap de letter en zeg de lettergrepen.",
       "Dan op de snare: de kick op elke tel, de handen volgens de telling (rechts op 1 en &, links op e en a). Waar je niet speelt, beweegt de hand in de lucht.",
       "Herhaal elke letter een maat, daarna vier letters achter elkaar. Begin langzaam met de metronoom en ga sneller als je de letter kent.",
       "Ken je de letter, verplaats hem dan: maak er accenten van, begin met links, speel hem met flams, zet hem op de bassdrum, de hi-hat, als ghostnoten."],
      ["First without drums: count quarters with your foot, clap the letter and say its syllables.",
       "Then on the snare: the kick on every beat, the hands by the count (right on 1 and &, left on e and a). Where you don’t play, the hand moves in the air.",
       "Repeat each letter for a bar, then four letters in a row. Start slowly with the metronome and speed up once you know the letter.",
       "Once you know a letter, move it: make it accents, lead with the left, play it with flams, put it on the bass drum, the hi-hat, as ghost notes."])},
    {"t": "h", "text": T("Triplet harfleri", "Triolenletters", "Triplet letters")},
    {"t": "p", "text": T("Vuruşu üçe bölersen (“1 trip let”) üç yerden 8 harf çıkar: Q R S T U V W X. Shuffle, 6/8 ve swing bu harflerle yazılır.",
                         "Als je de tel in drieën deelt (“1 trip let”), geven drie plekken 8 letters: Q R S T U V W X. Shuffle, 6/8 en swing worden met deze letters geschreven.",
                         "If you split the beat in three (“1 trip let”), three spots give 8 letters: Q R S T U V W X. The shuffle, 6/8 and swing are written with these letters.")},
    EX(E5[8:], T("8 triplet harfi.", "8 triolenletters.", "8 triplet letters."), CAP_SN, sub=3, st=st_alt(E5[8:])),
    {"t": "h", "text": T("Kelimeler ve cümleler", "Woorden en zinnen", "Words and sentences")},
    {"t": "p", "text": T(
      "Harfler yan yana gelince kelime olur: 1 ve 3’te bir harf, 2 ve 4’te başka biri (A G A G). Kelime vuruştan farklı uzunlukta da olabilir: her üç onaltılıkta bir aksan vuruşun üstünden geçer, her vuruşta başka bir harf olur ve üç ölçüde bir 1’e döner. Kelimelerden cümleler kurulur: groove’lar, ataklar, sololar. Bir cümleyi okuyamıyorsan vuruş vuruş harflerine ayır.",
      "Letters naast elkaar vormen een woord: de ene letter op 1 en 3, een andere op 2 en 4 (A G A G). Een woord kan ook een andere lengte hebben dan de tel: een accent om de drie zestienden gaat over de tel heen, wordt op elke tel een andere letter en komt na drie maten weer op 1. Van woorden bouw je zinnen: grooves, fills, solo’s. Kun je een zin niet lezen, splits hem dan tel voor tel in letters.",
      "Letters side by side make a word: one letter on 1 and 3, another on 2 and 4 (A G A G). A word can also have a different length than the beat: an accent every three sixteenths crosses the beat, becomes a different letter on every beat and comes back to 1 after three bars. From words you build sentences: grooves, fills, solos. If you can’t read a sentence, split it into letters, beat by beat.")},
    EX(E13, T("3’lü gruplama: harfler aksanları gösterir.", "Groepen van drie: de letters tonen de accenten.", "Groups of three: the letters show the accents."), CAP_ACC, st=st_grid(E13)),
    {"t": "h", "text": T("Sette", "Op het drumstel", "On the kit")},
    EX([E9[2 * AP.index('M')]], T("Harf bas davulda: hi-hat ve trampet ostinatosunun altında her vuruşta M.", "De letter op de bassdrum: onder het ostinato van hi-hat en snare op elke tel M.", "The letter on the bass drum: M on every beat under the hi-hat and snare ostinato."), CAP_BD),
    {"t": "h", "text": T("Çalmaya başla", "Begin met spelen", "Start playing")},
    {"t": "songs", "items": ["alfabe-1", "alfabe-hepsi", "alfabe-aksan", "alfabe-kick", "alfabe-3lu"]},
  ]}
L = TH['lessons']; lids = [l['id'] for l in L]
if 'ritim-alfabesi' in lids: L[lids.index('ritim-alfabesi')] = lesson
else: L.insert(lids.index('shuffle') + 1, lesson)
json.dump(TH, open('theory.json', 'w'), ensure_ascii=False, indent=1)
print('ok', len(new), 'exercises;', [(t['id'], t['no']) for t in TP if t.get('cat') == 'temel'])
