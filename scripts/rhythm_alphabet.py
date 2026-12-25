"""Ritim alfabesi topic (Groove ve koordinasyon) and its theory lesson (Alper, 25 Dec 2026: "Benny Greb'in Language of
Drumming DVD'sini ve kitabını araştır, bunun gibi egzersizler koy ve açıkla").
Only the method is taken, no exercise is copied (CLAUDE.md): a beat split into four sixteenths gives 16 possible cells
(each spot played or not, all four and none included), split into three triplet notes 8 more; every rhythm on these grids
is a row of such cells, one per beat ("letters"), cells make "words" (a pattern over two or more beats, or a grouping of
3 or 5 sixteenths that crosses the beat), words make "sentences". The cells are named here by their counting syllables
(“1 e”, “& a”...), not by the method's letters; the method's author and the book are not named on the site.
The exercises are my own: the cells on the snare with a quarter-note kick (by the count, hands right on 1 and &, left on
e and a, as in the app's fill sticking), the whole alphabet in four bars, the triplet cells, cells as accents in a stream
of sixteenths, cells on the bass drum, on the hi-hat and as ghost notes in a groove, two-cell words, and groupings of 3,
5 and 3+3+2.
Run from the repo root: python3 scripts/rhythm_alphabet.py (safe to run twice), then the pipeline (CLAUDE.md)."""
import json

P = 'exercises.json'
d = json.load(open(P))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}

# the sixteen sixteenth-note cells, named by their syllables, in the order of the lesson (by how many notes they have)
C = {'1': 'x---', 'e': '-x--', '&': '--x-', 'a': '---x',
     '1 e': 'xx--', 'e &': '-xx-', '& a': '--xx', '1 &': 'x-x-', 'e a': '-x-x', '1 a': 'x--x',
     '1 e &': 'xxx-', 'e & a': '-xxx', '1 & a': 'x-xx', '1 e a': 'xx-x', '1 e & a': 'xxxx', '–': '----'}
# the eight triplet cells
C3 = {'1': 'x--', 'trip': '-x-', 'let': '--x', '1 trip': 'xx-', 'trip let': '-xx', '1 let': 'x-x', '1 trip let': 'xxx', '–': '---'}
Q4 = 'x---' * 4                     # kick on every beat: the clock
Q3 = 'x--' * 4
HH8 = 'x-x-' * 4
BB = '----x-------x---'             # snare on 2 and 4
B13 = 'x-------x-------'            # kick on 1 and 3


def grid_st(bars, key='SN'):
    """sticking by the count: right on 1 and &, left on e and a (where a note is)"""
    return ''.join(''.join(('R' if s % 2 == 0 else 'L') if c not in '-' else ' ' for s, c in enumerate(b[key])) for b in bars)


def alt_st(bars, key='SN'):
    """hand to hand on the triplet grid: R L R L ... through the bar, every note"""
    return ''.join(''.join(('R' if s % 2 == 0 else 'L') if c not in '-' else ' ' for s, c in enumerate(b[key])) for b in bars)


def snare(cells):                   # a bar of four cells on the snare, kick on the beats
    return {"SN": ''.join(C[c] for c in cells), "BD": Q4}


def X(i, lv, goal, title, tip, bars, st=None, sub=4, bpm=60):
    line = {"bars": bars}
    if st: line["st"] = st
    return {"id": i, "cat": "temel", "level": lv, "ts": "4/4", "sub": sub, "bpm": bpm, "goal": goal, "title": title, "tip": tip,
            "lines": [line]}


HOW = T("Yüksek sesle “1 e & a” say ve sadece harfin hecelerinde çal; kick her vuruşta saat gibi. Eller sayıya göre: 1 ve &’de sağ, e ve a’da sol. Çalmadığın yerlerde de el aynı hızla havada iner kalkar: böylece her nota yerine düşer.",
        "Tel hardop “1 e & a” en speel alleen op de lettergrepen van de letter; de kick speelt op elke tel, als een klok. De handen volgen de telling: rechts op 1 en &, links op e en a. Ook waar je niet speelt, beweegt de hand in hetzelfde tempo in de lucht: zo valt elke noot op zijn plek.",
        "Count “1 e & a” out loud and play only on the syllables of the letter; the kick plays every beat, like a clock. The hands follow the count: right on 1 and &, left on e and a. Where you don’t play, the hand keeps moving in the air at the same speed: that way every note lands in its place.")

E1 = [snare(['1'] * 4), snare(['e'] * 4), snare(['&'] * 4), snare(['a'] * 4), snare(['1', 'e', '&', 'a'])]
E2 = [snare([c] * 4) for c in ['1 e', 'e &', '& a', '1 &', 'e a', '1 a']] + [snare(['1 &', 'e a', '1 a', 'e &'])]
E3 = [snare([c] * 4) for c in ['1 e &', 'e & a', '1 & a', '1 e a', '1 e & a', '–']] + [snare(['1 e &', 'e & a', '1 & a', '1 e a'])]
ORDER = list(C)
E4 = [snare(ORDER[i:i + 4]) for i in range(0, 16, 4)]
T5 = list(C3)
E5 = [{"SN": C3[c] * 4, "BD": Q3} for c in T5] + [{"SN": ''.join(C3[c] for c in T5[:4]), "BD": Q3}, {"SN": ''.join(C3[c] for c in T5[4:]), "BD": Q3}]


def acc(cell):                      # all sixteenths, the cell's notes accented
    return {"SN": ''.join('X' if ch == 'x' else 'x' for ch in C[cell]) * 4, "BD": Q4}


E6 = [acc(c) for c in ['1', 'e', '&', 'a', '1 &', 'e a', '1 a', '1 & a']]
E7 = [{"HH": HH8, "SN": BB, "BD": C[c] + '----' + C[c] + '----'} for c in ['1 &', '1 a', '1 e', '1 & a', '1 e a', '1 e &', '1 e & a']]
E8 = [{"HH": C[c] * 4, "SN": BB, "BD": B13} for c in ['1', '1 &', '&', '1 & a', '1 e &', '1 e a', '1 e & a']]


def ghost(cell):                    # ghost notes in the cell on 1 and 3, the backbeat on 2 and 4
    g = C[cell].replace('x', 'g')
    return {"HH": HH8, "SN": g + 'X---' + g + 'X---', "BD": B13}


E9 = [ghost(c) for c in ['a', 'e', 'e a', '& a', 'e & a']]
E10 = [snare([p, q, p, q]) for p, q in [('1', '& a'), ('1 a', 'e &'), ('1 &', 'e a'), ('1 e', '& a'), ('1 & a', 'e'), ('1 e a', '&')]]


def groups(sizes_per_bar):           # all sixteenths, an accent at the start of every group
    bars = []
    for sizes in sizes_per_bar:
        s = ''.join('X' + 'x' * (n - 1) for n in sizes)
        assert len(s) == 16, sizes
        bars.append({"SN": s, "BD": Q4})
    return bars


def every(n, nbars):                 # an accent every n sixteenths, until it is back on 1
    return [{"SN": ''.join('X' if (b * 16 + s) % n == 0 else 'x' for s in range(16)), "BD": Q4} for b in range(nbars)]


E11, E12 = every(3, 3), every(5, 5)
E13 = groups([[3, 3, 2, 3, 3, 2], [3, 3, 3, 3, 4], [2, 3, 3, 3, 3, 2]])

new = [
  X("alfabe-1", 2, 90, T("Ritim alfabesi 1: tek notalı harfler", "Ritmisch alfabet 1: letters van één noot", "Rhythm alphabet 1: one-note letters"),
    {k: v + " " + HOW[k] for k, v in T(
      "Bir vuruşun dört onaltılığından (1 e & a) sadece biri çalınır: dört harf. Her ölçüde bir harf: 1, e, &, a. Son ölçüde dördü art arda, her vuruşta başka biri.",
      "Van de vier zestienden van een tel (1 e & a) speel je er maar één: vier letters. Elke maat één letter: 1, e, &, a. In de laatste maat alle vier achter elkaar, op elke tel een andere.",
      "Of the four sixteenths of a beat (1 e & a) you play just one: four letters. One letter per bar: 1, e, &, a. In the last bar all four in a row, a different one on each beat.").items()},
    E1, grid_st(E1)),
  X("alfabe-2", 2, 90, T("Ritim alfabesi 2: iki notalı harfler", "Ritmisch alfabet 2: letters van twee noten", "Rhythm alphabet 2: two-note letters"),
    {k: v + " " + HOW[k] for k, v in T(
      "Dört yerden ikisi: altı harf. Sırayla: “1 e”, “e &”, “& a”, “1 &”, “e a”, “1 a”; son ölçüde dördü karışık. “e a” ve “& a” en zorları: vuruşun kendisinde nota yok, kick tek başına.",
      "Twee van de vier plekken: zes letters. Op volgorde: “1 e”, “e &”, “& a”, “1 &”, “e a”, “1 a”; in de laatste maat vier door elkaar. “e a” en “& a” zijn het lastigst: op de tel zelf staat geen noot, de kick staat alleen.",
      "Two of the four spots: six letters. In order: “1 e”, “e &”, “& a”, “1 &”, “e a”, “1 a”; in the last bar four of them mixed. “e a” and “& a” are the hardest: no note on the beat itself, the kick is on its own.").items()},
    E2, grid_st(E2)),
  X("alfabe-3", 3, 90, T("Ritim alfabesi 3: üç ve dört nota, boş harf", "Ritmisch alfabet 3: drie en vier noten, de lege letter", "Rhythm alphabet 3: three and four notes, the empty letter"),
    {k: v + " " + HOW[k] for k, v in T(
      "Dört yerden üçü: “1 e &”, “e & a”, “1 & a”, “1 e a”; sonra dördü birden (“1 e & a”) ve hiç çalmadan bir ölçü: boş harf de alfabenin parçası, kick sayar. Son ölçüde üç notalıların dördü art arda.",
      "Drie van de vier plekken: “1 e &”, “e & a”, “1 & a”, “1 e a”; dan alle vier (“1 e & a”) en een maat zonder noten: ook de lege letter hoort bij het alfabet, de kick telt door. In de laatste maat de vier letters van drie noten achter elkaar.",
      "Three of the four spots: “1 e &”, “e & a”, “1 & a”, “1 e a”; then all four (“1 e & a”) and a bar with no notes: the empty letter is part of the alphabet too, the kick keeps counting. In the last bar the four three-note letters in a row.").items()},
    E3, grid_st(E3)),
  X("alfabe-hepsi", 3, 100, T("Ritim alfabesi: 16 harf art arda", "Ritmisch alfabet: alle 16 letters achter elkaar", "Rhythm alphabet: all 16 letters in a row"),
    {k: v + " " + HOW[k] for k, v in T(
      "Bütün alfabe dört ölçüde: her vuruşta başka bir harf, tek notalılardan dört notalıya, sonunda boş harf. Onaltılıkla yazılan her ritim bu 16 harften kurulur. Önce yavaş, harfin adını söyleyerek; ezberleyince notaya bakmadan.",
      "Het hele alfabet in vier maten: op elke tel een andere letter, van één noot tot vier, aan het eind de lege letter. Elk ritme in zestienden is uit deze 16 letters gebouwd. Eerst langzaam, terwijl je de naam van de letter zegt; als je ze kent, zonder naar de noten te kijken.",
      "The whole alphabet in four bars: a different letter on every beat, from one note to four, the empty letter at the end. Every rhythm written in sixteenths is built from these 16 letters. Slowly at first, saying the letter’s name; once you know them, without looking at the notes.").items()},
    E4, grid_st(E4)),
  X("alfabe-triplet", 3, 90, T("Ritim alfabesi: triplet harfleri", "Ritmisch alfabet: triolenletters", "Rhythm alphabet: triplet letters"),
    T("Vuruş üçe bölününce (1 trip let) sekiz harf daha çıkar: “1”, “trip”, “let”, “1 trip”, “trip let”, “1 let”, “1 trip let” ve boş harf. Her ölçüde bir harf, son iki ölçüde her vuruşta başka biri. Yüksek sesle “1 trip let” say; eller hiç durmadan sağ–sol sırayla, çalmadığın yerde havada.",
      "Als je de tel in drieën deelt (1 trip let), krijg je nog acht letters: “1”, “trip”, “let”, “1 trip”, “trip let”, “1 let”, “1 trip let” en de lege letter. Elke maat één letter, in de laatste twee maten op elke tel een andere. Tel hardop “1 trip let”; de handen wisselen steeds rechts–links, ook in de lucht waar je niet speelt.",
      "When the beat is split in three (1 trip let) you get eight more letters: “1”, “trip”, “let”, “1 trip”, “trip let”, “1 let”, “1 trip let” and the empty letter. One letter per bar, in the last two bars a different one on every beat. Count “1 trip let” out loud; the hands keep alternating right–left, in the air where you don’t play."),
    E5, alt_st(E5), sub=3),
  X("alfabe-aksan", 3, 100, T("Harfler aksanla: onaltılık içinde", "Letters als accenten: in een stroom zestienden", "Letters as accents: in a stream of sixteenths"),
    T("Bütün onaltılıklar çalınır, harf aksanla duyulur: aksanlı notalar güçlü ve yukarıdan, diğerleri hafif ve alçaktan. Harfler sırayla: 1, e, &, a, “1 &”, “e a”, “1 a”, “1 & a”. Eller sayıya göre sağ–sol hiç değişmez; değişen sadece baget yüksekliği.",
      "Alle zestienden worden gespeeld, de letter hoor je als accent: de geaccentueerde noten hard en van hoog, de andere zacht en van laag. De letters op volgorde: 1, e, &, a, “1 &”, “e a”, “1 a”, “1 & a”. De handen spelen steeds rechts–links volgens de telling; alleen de stokhoogte verandert.",
      "All the sixteenths are played and the letter is heard as accents: the accented notes loud and from high up, the others soft and from low. The letters in order: 1, e, &, a, “1 &”, “e a”, “1 a”, “1 & a”. The hands always play right–left by the count; only the stick height changes."),
    E6, grid_st(E6)),
  X("alfabe-kick", 4, 100, T("Harf bas davulda", "De letter op de bassdrum", "The letter on the bass drum"),
    T("Groove’da harfi kick çalar: hi-hat sekizlik, trampet 2 ve 4’te sabit; kick 1’de ve 3’te bir harf. Sırayla: “1 &” (temel rock beat), “1 a”, “1 e”, “1 & a”, “1 e a”, “1 e &”, “1 e & a”. Her harfi kendi başına tekrar et, sonra art arda. 16’lık kick kombinasyonları konusunda bu yerlerle kurulmuş başka groove’lar var.",
      "In de groove speelt de kick de letter: hi-hat in achtsten, snare vast op 2 en 4; de kick speelt op 1 en 3 een letter. Op volgorde: “1 &” (de basis-rockbeat), “1 a”, “1 e”, “1 & a”, “1 e a”, “1 e &”, “1 e & a”. Herhaal elke letter apart, daarna achter elkaar. In het onderwerp Zestiende kickcombinaties staan meer grooves met deze plekken.",
      "In the groove the kick plays the letter: eighths on the hi-hat, the snare fixed on 2 and 4; the kick plays a letter on 1 and 3. In order: “1 &” (the basic rock beat), “1 a”, “1 e”, “1 & a”, “1 e a”, “1 e &”, “1 e & a”. Repeat each letter on its own, then in a row. The topic Sixteenth-note kick combinations has more grooves built on these spots."),
    E7),
  X("alfabe-hh", 3, 100, T("Harf hi-hat’te", "De letter op de hi-hat", "The letter on the hi-hat"),
    T("Kick 1 ve 3’te, trampet 2 ve 4’te sabit; hi-hat her vuruşta aynı harfi çalar. Sırayla: “1” (dörtlük), “1 &” (sekizlik), “&” (vuruşun arası, disko), “1 & a”, “1 e &”, “1 e a”, “1 e & a” (tek elle onaltılık). Hi-hat harfi değişince groove’un hissi değişir: aynı beat, başka kelime.",
      "Kick op 1 en 3, snare vast op 2 en 4; de hi-hat speelt op elke tel dezelfde letter. Op volgorde: “1” (kwarten), “1 &” (achtsten), “&” (tussen de tellen, disco), “1 & a”, “1 e &”, “1 e a”, “1 e & a” (zestienden met één hand). Als de letter op de hi-hat verandert, verandert het gevoel van de groove: dezelfde beat, een ander woord.",
      "Kick on 1 and 3, the snare fixed on 2 and 4; the hi-hat plays the same letter on every beat. In order: “1” (quarters), “1 &” (eighths), “&” (between the beats, disco), “1 & a”, “1 e &”, “1 e a”, “1 e & a” (one-handed sixteenths). When the hi-hat letter changes, the feel of the groove changes: the same beat, another word."),
    E8),
  X("alfabe-ghost", 5, 90, T("Harf ghost notayla", "De letter als ghostnoten", "The letter as ghost notes"),
    T("Trampet 2 ve 4’te aksanlı; 1’de ve 3’te sol el bir harfi ghost notayla (çok hafif, baget trampetin hemen üstünden) çalar. Sırayla: “a”, “e”, “e a”, “& a”, “e & a”. Hi-hat sekizlik ve kick 1 ve 3’te hiç değişmez. Ghost duyulmayacak kadar hafif değil ama aksanın yanında fısıltı gibi.",
      "Snare met accent op 2 en 4; op 1 en 3 speelt de linkerhand een letter als ghostnoten (heel zacht, de stok vlak boven de snare). Op volgorde: “a”, “e”, “e a”, “& a”, “e & a”. De hi-hat in achtsten en de kick op 1 en 3 veranderen nooit. Een ghostnoot is niet onhoorbaar, maar naast het accent klinkt hij als gefluister.",
      "Accented snare on 2 and 4; on 1 and 3 the left hand plays a letter as ghost notes (very soft, the stick just above the snare). In order: “a”, “e”, “e a”, “& a”, “e & a”. The eighth-note hi-hat and the kick on 1 and 3 never change. A ghost note isn’t inaudible, but next to the accent it sounds like a whisper."),
    E9),
  X("alfabe-kelime", 3, 90, T("Kelimeler: iki harf yan yana", "Woorden: twee letters naast elkaar", "Words: two letters side by side"),
    {k: v + " " + HOW[k] for k, v in T(
      "İki harf sırayla tekrar edince bir kelime olur: 1 ve 3’te bir harf, 2 ve 4’te başka biri. Her ölçüde bir kelime: “1” + “& a”, “1 a” + “e &”, “1 &” + “e a” (bütün onaltılıklar), “1 e” + “& a”, “1 & a” + “e”, “1 e a” + “&”. Kelimenin adını söyleyerek çal; sonra kendi kelimelerini kur.",
      "Als twee letters elkaar afwisselen, ontstaat een woord: op 1 en 3 de ene letter, op 2 en 4 een andere. Elke maat een woord: “1” + “& a”, “1 a” + “e &”, “1 &” + “e a” (alle zestienden), “1 e” + “& a”, “1 & a” + “e”, “1 e a” + “&”. Speel terwijl je het woord zegt; bouw daarna je eigen woorden.",
      "When two letters take turns they make a word: one letter on 1 and 3, another on 2 and 4. One word per bar: “1” + “& a”, “1 a” + “e &”, “1 &” + “e a” (all the sixteenths), “1 e” + “& a”, “1 & a” + “e”, “1 e a” + “&”. Play it while saying the word; then build your own words.").items()},
    E10, grid_st(E10)),
  X("alfabe-3lu", 4, 100, T("Üçlü kelime: vuruşun üstünden geçen aksan", "Woord van drie: een accent dat over de tel heen gaat", "A word of three: an accent that crosses the beat"),
    T("Onaltılıkları hep çal, her üç notada bir aksan. Vuruş dört onaltılık, kelime üç: aksan her vuruşta başka harfe düşer (1, a, &, e…) ve ancak üç ölçüde bir tekrar 1’e gelir. Kick her vuruşta, saymayı bırakma; aksanı “1 2 3, 1 2 3” diye de say. Eller sayıya göre sağ–sol.",
      "Speel steeds alle zestienden, om de drie noten een accent. De tel heeft vier zestienden, het woord drie: het accent valt op elke tel op een andere letter (1, a, &, e…) en komt pas na drie maten weer op 1. De kick speelt op elke tel, blijf tellen; tel het accent ook als “1 2 3, 1 2 3”. De handen rechts–links volgens de telling.",
      "Keep playing all the sixteenths, an accent every three notes. The beat has four sixteenths, the word three: the accent falls on a different letter in every beat (1, a, &, e…) and only lands on 1 again after three bars. The kick plays every beat, keep counting; also count the accent as “1 2 3, 1 2 3”. Hands right–left by the count."),
    E11, grid_st(E11)),
  X("alfabe-5li", 5, 100, T("Beşli kelime", "Woord van vijf", "A word of five"),
    T("Aynı fikir beşle: her beş onaltılıkta bir aksan. Aksanın 1’e dönmesi beş ölçü sürer. Önce aksanları “1 2 3 4 5” diye say, sonra vuruşu (kick) dinleyerek; ikisini birden duymak bu çalışmanın amacı.",
      "Hetzelfde idee met vijf: om de vijf zestienden een accent. Het duurt vijf maten voordat het accent weer op 1 valt. Tel eerst de accenten als “1 2 3 4 5”, daarna luisterend naar de tel (de kick); allebei tegelijk horen is het doel van deze oefening.",
      "The same idea with five: an accent every five sixteenths. It takes five bars for the accent to come back to 1. First count the accents as “1 2 3 4 5”, then listen to the beat (the kick); hearing both at once is the point of this exercise."),
    E12, grid_st(E12)),
  X("alfabe-332", 4, 100, T("Ölçüye sığan kelimeler: 3+3+2", "Woorden die in een maat passen: 3+3+2", "Words that fit a bar: 3+3+2"),
    T("Üçlü kelimeler ikiliyle bitince ölçüye sığar. 1. ölçü: 3+3+2, iki kez. 2. ölçü: 3+3+3+3+4. 3. ölçü: 2+3+3+3+3+2. Aksanlar groove’larda, ataklarda ve Latin ritimlerinde sık duyduğun kalıplar. Onaltılıkları hep çal, aksanı yukarıdan.",
      "Woorden van drie passen in een maat als ze eindigen met een woord van twee. Maat 1: 3+3+2, twee keer. Maat 2: 3+3+3+3+4. Maat 3: 2+3+3+3+3+2. Deze accenten hoor je vaak in grooves, fills en Latijnse ritmes. Speel steeds alle zestienden, het accent van hoog.",
      "Words of three fit a bar when they end with a word of two. Bar 1: 3+3+2, twice. Bar 2: 3+3+3+3+4. Bar 3: 2+3+3+3+3+2. You hear these accents a lot in grooves, fills and Latin rhythms. Keep playing all the sixteenths, the accent from high up."),
    E13, grid_st(E13)),
]
ORD = ['alfabe-1', 'alfabe-2', 'alfabe-3', 'alfabe-hepsi', 'alfabe-triplet', 'alfabe-aksan', 'alfabe-kelime', 'alfabe-hh',
       'alfabe-kick', 'alfabe-3lu', 'alfabe-332', 'alfabe-ghost', 'alfabe-5li']     # easy to hard
new.sort(key=lambda e: ORD.index(e['id']))
steps = [e['id'] for e in new]
E = d['exercises']; ids = [e['id'] for e in E]
at = ids.index('kick-hiphop') + 1 if 'kick-hiphop' in ids else len(E)
for e in new:
    if e['id'] in ids: E[ids.index(e['id'])] = dict(e, **{k: E[ids.index(e['id'])][k] for k in ('easy',) if k in E[ids.index(e['id'])]})
    else: E.insert(at, e); at += 1
    ids = [x['id'] for x in E]
topic = {"id": "ritim-alfabesi", "cat": "temel", "no": 7, "level": 2,
  "title": T("Ritim alfabesi: harfler, kelimeler, cümleler", "Ritmisch alfabet: letters, woorden, zinnen", "Rhythm alphabet: letters, words, sentences"),
  "intro": T(
    "Davul bir dil gibi öğrenilebilir: önce harfler, sonra kelimeler, sonra cümleler. Bir vuruşu dört onaltılığa (1 e & a) bölünce her yer çalınır ya da çalınmaz: 16 ihtimal, yani 16 harf. Üçe bölünce (1 trip let) 8 harf daha. Onaltılık ve triplet ile yazılan her ritim bu harflerden kurulur, vuruş başına bir harf.\nÖnce harfleri trampette, kick vuruşu sayarken çal; sonra harfi aksan yap, bas davula, hi-hat’e ve ghost notaya taşı. Sonunda iki harften kelimeler ve vuruşun üstünden geçen üçlü, beşli kelimeler. Her adımı önce yavaş, yüksek sesle sayarak.",
    "Drummen kun je leren als een taal: eerst letters, dan woorden, dan zinnen. Als je een tel in vier zestienden deelt (1 e & a), wordt elke plek gespeeld of niet: 16 mogelijkheden, dus 16 letters. Deel je in drieën (1 trip let), dan komen er 8 letters bij. Elk ritme in zestienden of triolen is uit deze letters gebouwd, één letter per tel.\nSpeel de letters eerst op de snare terwijl de kick de tel telt; maak de letter daarna een accent, en zet hem op de bassdrum, de hi-hat en als ghostnoten. Tot slot woorden van twee letters en woorden van drie en vijf die over de tel heen gaan. Elke stap eerst langzaam, hardop tellend.",
    "You can learn drumming like a language: first letters, then words, then sentences. Split a beat into four sixteenths (1 e & a) and every spot is either played or not: 16 possibilities, so 16 letters. Split it in three (1 trip let) and there are 8 more. Every rhythm written in sixteenths or triplets is built from these letters, one letter per beat.\nPlay the letters on the snare first while the kick counts the beat; then turn the letter into accents, and move it to the bass drum, the hi-hat and to ghost notes. Finally, words of two letters and words of three and five that cross the beat. Every step slowly at first, counting out loud."),
  "theory": "ritim-alfabesi",
  "steps": [{"ex": s} for s in steps],
  "tags": "ritim alfabesi harf kelime alfabe rhythm alphabet letters words ritmisch alfabet letters woorden onaltılık triplet aksan ghost okuma",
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
EX = lambda bars, cap, sub=4, st=None: {"t": "ex", "cap": cap, "ex": {"ts": "4/4", "sub": sub, "bpm": 60, "lines": [dict({"bars": bars}, **({"st": st} if st else {}))]}}
lesson = {"id": "ritim-alfabesi", "title": T("Ritim alfabesi", "Het ritmische alfabet", "The rhythm alphabet"),
  "intro": T("Vuruş başına bir harf: 16 onaltılık harfi, 8 triplet harfi.", "Eén letter per tel: 16 zestiendenletters, 8 triolenletters.", "One letter per beat: 16 sixteenth-note letters, 8 triplet letters."),
  "blocks": [
    {"t": "p", "text": T(
      "Konuşmayı harflerle öğreniriz; davulda da aynısı olur. Bir vuruşu dört onaltılığa böl ve say: “1 e & a”. Bu dört yerin her biri ya çalınır ya çalınmaz. Bütün ihtimaller 16 tane: tek notalı 4, iki notalı 6, üç notalı 4, dördü birden ve hiç çalmamak. Bunlar ritmin harfleri. Onaltılıkla yazılmış her ritim, vuruş vuruş bu harflerin art arda gelmesidir.",
      "Praten leer je met letters; op de drums gaat het net zo. Deel een tel in vier zestienden en tel: “1 e & a”. Elk van die vier plekken wordt gespeeld of niet. Er zijn 16 mogelijkheden: 4 met één noot, 6 met twee, 4 met drie, alle vier, en helemaal niets. Dat zijn de letters van het ritme. Elk ritme in zestienden is, tel voor tel, een rij van deze letters.",
      "We learn to speak with letters; on the drums it works the same way. Split a beat into four sixteenths and count: “1 e & a”. Each of those four spots is either played or not. There are 16 possibilities: 4 with one note, 6 with two, 4 with three, all four, and nothing at all. Those are the letters of rhythm. Every rhythm written in sixteenths is, beat by beat, a row of these letters.")},
    EX(E4, T("16 harf, vuruş başına bir: 1, e, &, a; 1 e, e &, & a, 1 &; e a, 1 a, 1 e &, e & a; 1 & a, 1 e a, 1 e & a, boş.",
             "16 letters, één per tel: 1, e, &, a; 1 e, e &, & a, 1 &; e a, 1 a, 1 e &, e & a; 1 & a, 1 e a, 1 e & a, leeg.",
             "16 letters, one per beat: 1, e, &, a; 1 e, e &, & a, 1 &; e a, 1 a, 1 e &, e & a; 1 & a, 1 e a, 1 e & a, empty."), st=grid_st(E4)),
    {"t": "h", "text": T("Nasıl çalışılır?", "Hoe oefen je?", "How to practise")},
    {"t": "ul", "items": T(
      ["Önce davulsuz: ayağınla vuruşu say, harfi alkışla ve hecelerini söyle.",
       "Sonra trampette: kick her vuruşta, eller sayıya göre (1 ve &’de sağ, e ve a’da sol). Çalmadığın yerde el havada iner kalkar.",
       "Her harfi bir ölçü tekrar et, sonra dört harfi art arda. Metronomla yavaş başla, harfi bilince hızlan.",
       "Harfi kendi başına bilince taşı: aksan yap, bas davula, hi-hat’e, ghost notaya koy."],
      ["Eerst zonder drums: tel de tel met je voet, klap de letter en zeg de lettergrepen.",
       "Dan op de snare: de kick op elke tel, de handen volgens de telling (rechts op 1 en &, links op e en a). Waar je niet speelt, beweegt de hand in de lucht.",
       "Herhaal elke letter een maat, daarna vier letters achter elkaar. Begin langzaam met de metronoom en ga sneller als je de letter kent.",
       "Ken je de letter op zichzelf, verplaats hem dan: maak er een accent van, zet hem op de bassdrum, de hi-hat, als ghostnoten."],
      ["First without drums: count the beat with your foot, clap the letter and say its syllables.",
       "Then on the snare: the kick on every beat, the hands by the count (right on 1 and &, left on e and a). Where you don’t play, the hand moves in the air.",
       "Repeat each letter for a bar, then four letters in a row. Start slowly with the metronome and speed up once you know the letter.",
       "Once you know a letter on its own, move it: make it an accent, put it on the bass drum, the hi-hat, as ghost notes."])},
    {"t": "h", "text": T("Triplet harfleri", "Triolenletters", "Triplet letters")},
    {"t": "p", "text": T("Vuruşu üçe bölersen (“1 trip let”) üç yerden 8 ihtimal çıkar: shuffle, 6/8 ve swing bu harflerle yazılır.",
                         "Als je de tel in drieën deelt (“1 trip let”), geven drie plekken 8 mogelijkheden: shuffle, 6/8 en swing worden met deze letters geschreven.",
                         "If you split the beat in three (“1 trip let”), three spots give 8 possibilities: the shuffle, 6/8 and swing are written with these letters.")},
    EX(E5[8:], T("8 triplet harfi: 1, trip, let, 1 trip; trip let, 1 let, 1 trip let, boş.", "8 triolenletters: 1, trip, let, 1 trip; trip let, 1 let, 1 trip let, leeg.", "8 triplet letters: 1, trip, let, 1 trip; trip let, 1 let, 1 trip let, empty."), sub=3, st=alt_st(E5[8:])),
    {"t": "h", "text": T("Kelimeler ve cümleler", "Woorden en zinnen", "Words and sentences")},
    {"t": "p", "text": T(
      "Harfler yan yana gelince kelime olur: 1 ve 3’te bir harf, 2 ve 4’te başka biri. Kelime vuruştan farklı uzunlukta da olabilir: her üç onaltılıkta bir aksan, vuruşun üstünden geçer ve üç ölçüde bir 1’e döner. Kelimelerden cümleler kurulur: groove’lar, ataklar, sololar. Bir cümleyi okuyamıyorsan, vuruş vuruş harflerine ayır.",
      "Letters naast elkaar vormen een woord: de ene letter op 1 en 3, een andere op 2 en 4. Een woord kan ook een andere lengte hebben dan de tel: een accent om de drie zestienden gaat over de tel heen en komt na drie maten weer op 1. Van woorden bouw je zinnen: grooves, fills, solo’s. Kun je een zin niet lezen, splits hem dan tel voor tel in letters.",
      "Letters side by side make a word: one letter on 1 and 3, another on 2 and 4. A word can also have a different length than the beat: an accent every three sixteenths crosses the beat and comes back to 1 after three bars. From words you build sentences: grooves, fills, solos. If you can’t read a sentence, split it into letters, beat by beat.")},
    EX(E11, T("Üçlü kelime: her üç onaltılıkta bir aksan, üç ölçüde bir 1’e döner.", "Woord van drie: om de drie zestienden een accent, na drie maten weer op 1.", "A word of three: an accent every three sixteenths, back on 1 after three bars."), st=grid_st(E11)),
    {"t": "h", "text": T("Sette", "Op het drumstel", "On the kit")},
    EX([E7[3]], T("Harf bas davulda: hi-hat sekizlik, trampet 2 ve 4’te, kick 1’de ve 3’te “1 & a”.", "De letter op de bassdrum: hi-hat in achtsten, snare op 2 en 4, kick op 1 en 3 “1 & a”.", "The letter on the bass drum: eighth-note hi-hat, snare on 2 and 4, kick on 1 and 3 “1 & a”.")),
    {"t": "h", "text": T("Çalmaya başla", "Begin met spelen", "Start playing")},
    {"t": "songs", "items": ["alfabe-1", "alfabe-hepsi", "alfabe-kick", "alfabe-3lu"]},
  ]}
L = TH['lessons']; lids = [l['id'] for l in L]
if 'ritim-alfabesi' in lids: L[lids.index('ritim-alfabesi')] = lesson
else: L.insert(lids.index('shuffle') + 1, lesson)
json.dump(TH, open('theory.json', 'w'), ensure_ascii=False, indent=1)
print('ok', len(new), 'exercises;', [(t['id'], t['no']) for t in TP if t.get('cat') == 'temel'])
