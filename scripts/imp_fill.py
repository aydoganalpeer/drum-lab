"""Improvised fills (Alper, 25 Dec 2026): "sadece ölçüler olsun, 2 / 4 / 8 ölçüde bir atak, atağın uzunluğunu seçebilsin,
metronomla devam etsin ve her ölçüyü saysın; istediği ritimle istediği atağı yapsın, sadece beat'ler belli olsun".
The page is built by index.html (builder 'impfill': impState / makeImp / impControls / drawPhrase, the bar number spoken
by barNum); this writes the exercise entry. Run from the repo root (safe to run twice), then the pipeline (CLAUDE.md)."""
import json

P = 'exercises.json'
d = json.load(open(P))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
ex = {"id": "atak-dogacla", "cat": "atak", "builder": "impfill", "level": 3, "bpm": 80, "goal": 110,
      "title": T("Doğaçlama atak: sadece ölçüler", "Fills improviseren: alleen maten", "Improvised fills: just the bars"),
      "tip": T("Nota yok. İstediğin groove’u çal; siyah kutulara gelince istediğin atağı doğaçla ve groove’a geri dön. "
               "Atağın kaç ölçüde bir geleceğini (2, 4, 8) ve ne kadar süreceğini (1 vuruş, 2 vuruş, 1 ölçü, 2 ölçü) seç. "
               "Metronom vuruşları sayar, ses her ölçünün başında ölçü numarasını söyler: kaçıncı ölçüde olduğunu hep bilirsin. "
               "Amaç atağın tam yerinde başlayıp yeni cümlenin 1’ine zamanında dönmek. Önce kısa ataklarla (1 ya da 2 vuruş) başla.",
               "Geen noten. Speel de groove die je wilt; bij de zwarte vakken improviseer je een fill en ga je terug naar de groove. "
               "Kies om de hoeveel maten de fill komt (2, 4, 8) en hoe lang hij duurt (1 tel, 2 tellen, 1 maat, 2 maten). "
               "De metronoom telt de tellen en een stem zegt aan het begin van elke maat het maatnummer: zo weet je altijd waar je bent. "
               "Het doel: de fill precies op zijn plek beginnen en op tijd terug zijn op de 1 van de nieuwe zin. Begin met korte fills (1 of 2 tellen).",
               "No notes. Play any groove you like; when the black boxes come, improvise a fill and go back to the groove. "
               "Choose how often the fill comes (every 2, 4 or 8 bars) and how long it lasts (1 beat, 2 beats, 1 bar, 2 bars). "
               "The metronome counts the beats and a voice says the bar number at the start of every bar, so you always know where you are. "
               "The goal: start the fill right on its spot and be back on the 1 of the new phrase in time. Start with short fills (1 or 2 beats)."),
      "tags": "atak doğaçlama improvize fill improvise improviseren ölçü sayma cümle phrase 2 4 8 ölçü metronom"}
E = d['exercises']; ids = [e['id'] for e in E]
if ex['id'] in ids: E[ids.index(ex['id'])].update(ex)
else: E.insert(ids.index('atak-calisma') + 1 if 'atak-calisma' in ids else len(E), ex)
json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
print('ok', ex['id'])
