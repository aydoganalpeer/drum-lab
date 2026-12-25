# Drum Lab: çalışma notları

Alper'in (Amsterdam'da davul öğretmeni) öğrencileri için davul pratik uygulaması. Arayüz Türkçe, Hollandaca ve İngilizce.
Alper Türkçe yazar, ona Türkçe ve kısa cevap ver (telefonda okuyor).

**Önce SPEC.md'yi oku** (Alper 14 Aralık 2026'da onayladı): değişmezler, testler, yeni özellik akışı. Her şarkının ve özelliğin
ayrıntısı ve tarihçesi `docs/notes.md`'de: bir şeye dokunmadan önce orada adını ara.

- Canlı site: https://aydoganalpeer.github.io/drum-lab/ (GitHub Pages, repo aydoganalpeer/drum-lab). Paylaşım linkleri `APP_URL`'den.
- Claude artifact kopyası: slug 0a845aa6-41df-43a9-9895-dfd31b05b301. Her yayında repo ile birlikte o da güncellenir
  (değişen dosyalar: genelde exercises.json, index.html).
- Spec belgesi (Alper'in okuduğu, yorum yazdığı): https://claude.ai/artifact/TSQe42uuFZv2oSUtoAvDpe

## Yayın adımları
1. `python3 tests/run.py` (motor değiştiyse hepsi: Chromium + WebKit, ~7 dk; sadece içerik değiştiyse `--quick`). Kırmızı varsa yayın yok.
2. Commit, push.
3. Artifact'i yayınla (sadece değişen dosyalar).
4. Canlı siteyi curl ile kontrol et (GitHub Pages ~40 s).
5. Alper'e kısa sonuç + test satırı.

## Öncelik (Alper, 23 Aralık 2026)
İlk amaç: Alper'in kendi derslerini kolaylaştıran bir araç. Derste her şeyi hızla bulabilsin; öğrenci de aynı yerde anlaşılır
anlatımı ve egzersizleri, notasıyla görüp duyarak, yavaşlatarak, müzikle birlikte çalışabilsin. Herkese açık platform sonra.
Şimdiki iş: içerik (Alper'in gönderdiği şarkılar ve egzersizler). Uzun bir işe girmeden önce (3B gerçekçiliği gibi) bunun bu
amaca hizmet edip etmediğini Alper'e sor; hizmet etmiyorsa baştan söyle.

## Kural 1 (Alper, 16 Aralık 2026): her şeyden önce
Senkron tıkır tıkır, hiç glitch yok, ses hiç kaybolmaz, uygulama akar. Her zaman, her cihazda. Hiçbir özellik bundan önce gelmez;
bozan özellik yayınlanmaz. "Çalışıyor" ancak testler ölçünce denir (SPEC.md değişmez 1-9, `test_play`, `test_sync`, `test_glitch`).
Telefonda görülen her takılma bir teste döner. Motoru ya da ağır bir çizimi (3B) değiştiren her işten sonra bütün testler.

## Kurallar (Alper'in istekleri)
- Mesaj ya da e-posta göndermeden önce mutlaka Alper'e sor.
- Şarkılarda klip değil, **resmi audio / albüm sesi** kullan. Senkronu ofsetle değil, ölçü haritasını (`yt.map`) sesten doğru
  ölçerek kur; şarkı başına ofset yok (`YT_OFF` 0); "Senkron ±" cihaz başına tek ayar (`syncDev`), iPhone/iPad'de
  varsayılanı +0,05 s (`SYNC0`, SPEC.md).
- Şarkı sözü yazma (lrclib'den sadece zaman damgaları). Kitaplardan alıştırma kopyalama; sadece yöntemi al.
- Kaynak notaların, videoların ve transkripsiyon yapanların adı sitede geçmez (21 Guns videosundaki kişinin adı asla).
- Türkçe metinlerde "triole" değil "triplet".
- El renkleri: sağ el turuncu, sol el pembe; davul renkleriyle (`COL`) çakışan renk kullanma.
- Stiller ve Ataklar bölümlerine Alper notaları gönderene kadar yeni içerik ekleme.
- Değişiklikleri ekran görüntüsüyle de kontrol et (testlerdeki `test_shots` 14 sayfayı karşılaştırır; yeni bir sayfa türü
  eklersen oraya da ekle).

## Yapı
- `index.html`: tek sayfalık uygulama (VexFlow 4.2.5 nota, WebAudio ses, YouTube IFrame API). Kod tek bir `{ }` bloğunun içinde.
- `exercises.json`: egzersizler, konular, yollar. `scripts/` içindeki Python betikleri yazar; egzersiz yazan her betikten sonra
  `musescore.py apply`, `song_levels.py --write`, `levels6.py`, `easier.py` ve `song_links.py` (derslerin altındaki şarkılar) çalıştır.
  Notaları gözden geçirmek için `audit_songs.py` (bir şey değiştirmez).
- Şarkı seviyeleri (19 Aralık): `scripts/song_levels.py` şarkının notasından kolay seviyeleri yapar (form, bölüm adları, tekrar/volta
  işaretleri ve ölçü sayısı aynı, harita ortak). `--write` bütün tam şarkılara (kategori `sarki`, `yellow-easy` hariç) `variants` +
  `lvDef` (en üst seviye = şarkının kendisi, `orig`, satırı yok: uygulama şarkının satırlarını kullanır) yazar; sayfa kayıttaki gibi
  açılır, üstte Seviye 1-N. Kurallar (B, Alper'in gösterdiği yöntem): 1 dörtlük zil (açık hi-hat açık kalır, ride ride) + kick ve
  trampet vuruşlarda, atak sekizlik; 2 sekizlik groove, atak yine sekizlik; 3 trampette 16'lık senkoplar ve 16'lık ataklar, kick
  sekizliklerde; sonra kayıttaki gibi. Bir üstüyle aynı çıkan seviye atlanır (düz sekizlik şarkıda 1, 2). Elle ölçüler `OVR`
  (Teen Spirit girişi). Seviye 1 ve 2'de tekrar işareti yok: veride `sim` kalır, seviyede `noSim`, uygulama ölçüyü açık çizer (`prep`).
  Taslaklar `drafts/levels/`, MuseScore: `song_levels.py <id> --mscz DIR`. `theory.json`: teori dersleri.
- MuseScore (`scripts/musescore.py`): Alper notaları MuseScore'da düzeltir. `export` MusicXML verir; geri gelen dosya
  `import <dosya>` (önce rapor, sonra `--write`) ile işlenir: sadece değişen ölçüler değişir, dosya `notation/<id>.musicxml`
  olarak saklanır ve betiklerin ürettiğinin üstüne yazılır (`apply`). Bölüm işaretleri (kutulu adlar) satırları ayırır.
  Senkronlu şarkıda ölçü sayısı değişirse harita yeniden ölçülmeli (import durur). .mscz, MuseScore 4 ile okunur/yazılır
  (`/tmp/ms4/mscore4`, `export --mscz`; kurulum `docs/notes.md`).
- `sw.js`, `manifest.webmanifest`, `icons/`: PWA. `sounds/`: davul ve sayım sesleri.
- `tests/`: testler (`run.py`), sahte YouTube oynatıcısı (`ytmock.js`), onaylı resimler (`baseline/`).

## Motor haritası (index.html)
- `prep(ex)`: JSON'daki ölçüleri çalınabilir dizilere çevirir (`CODE`: x 1, X 2, g 3, o 4, f 5, d 6, D 7, F 8, t 9, s 10, h 11, b 12 ride çanı, c 13 cross-stick; nota başı `KEYV`).
- `drawLine` / `drawLineG`: bir satırı (bölümü) VexFlow ile çizer; `G` sürümü her nota satırından sonra durur.
- Oyuncu (`makePlayer`): `sched` ("Sadece davul", 25 ms'de bir, `LOOK` önceden), `schedY` + `frameY` (şarkıyla, video saatine
  göre), `frame` + `show` (ışık ve kaydırma), `showLine` / `peek` / `bgStep` (bölümler), `preRoll` (davulla başlayan şarkıda
  sayım), `vtime` (YouTube saatini düzgünleştirir), `stop` / `cutBus`.
- `outLat()`: cihazın ses gecikmesi; sesler bu kadar erken planlanır.
- Akıcı çizim (20 Aralık): `clock()` resimler için `vnow()` kullanır (ses saati iPhone'da 10-20 ms basamaklı; aralar
  performance.now() ile doldurulur, saate yavaşça çekilir); 3B çözünürlük `Q3`/`d3(dpr)`/`q3` (kare 18 ms üstü düşür, 8 ms altı artır,
  1-2). Ortak 3B tuval belgede (`canvas.stage3`); hareketli ders figürü onu doğrudan gösterir (`dir3`/`copy3`/`hide3`, `OWN3`,
  `DIR3`), diğer figürler kopyalar. #teshis'te "3B çizim" (`F3`). Test: `tests/test_smooth.py` (`__dlQ3`, `__dlQ3Cost`, `__dlDir3`).
- Reklamlar (20 Aralık): `track` şarkının gerçekten çaldığını izler (durum 1, `isAd` değil: `getVideoData`/`getDuration`, saat
  ilerliyor); `Y.cont` yoksa `schedY` ve `frameY` bekler. Sayımlı başlangıçta `preCheck` (açma sırasında şarkı görülmeli, istenince
  başlamalı), yoksa `adHold`, şarkı gelince `afterAd` baştan başlatır. Sahte oynatıcıda `mockAd` ('frozen:MS' | 'dur:MS'). Test: `tests/test_ads.py`.
- Ses seviyeleri (19 Aralık): `VOL` (LS `vol`: d davul, c metronom = tık + sesli sayım, m müzik; 0-100, 75 eski seviye, kazanç
  `(v/75)²`), `bus(k)` her türe ayrı kazanç, `setVol`; çalarda "Ses seviyesi" düğmesi (`.volb`) ve panel `.mix` (LS `mixOpen`).
  Müzik `Y.player.setVolume` (`applyVol`); iPhone/iPad'de müzik kaydırıcısı davulu+metronomu yükseltir (`balG`), 0'da susturur.
  Çıkış: limiter + yumuşak kırpıcı (`outChain`, kanca `__dlOutChain`). Şarkıyla Çal hazırlık bekler (`songGo`, `busy`).
  Kanca `__dlMix()`. Test: `tests/test_volume.py` (sahte oynatıcıda `mockReady`: hazır olma süresi).
- Kural 1 motoru (16 Aralık): `feedOn`/`feedOff`/`feedAll` (çalan her zamanlayıcı kendi 25 ms zamanlayıcısı, ekran kareleri ve her
  3B kareden önce beslenir; şarkıda da `feedY`), `LOOK` uyarlanır (taban 0,5 s, 3B'de 0,6 s, cihazın son 10 çalmasındaki en uzun takılmanın 1,4 katı `lkFloor`; son takılmanın 2 katı, en çok 1 s; `brace`), `watchAudio`
  (çalarken ses sistemi durursa geri açar), `readySounds`/`prepSounds` (sayfa açılınca hepsi yüklenir; gelmeyen dosya 3 kez,
  her çalmada yeniden denenir), 3B sahnesi sadece hiçbir şey çalmazken ve adım adım kurulur (`quiet`, hum.js `setYield`).
  Çalma kaydı `DIAG` (geç, kayıp, en uzun takılma, ses durması, gelmeyen dosya, senkron, hız): çalardan sonra `.dgw` uyarısı,
  sayfa `#teshis` (en uzun karede ne çalıştığı: Long Animation Frames, `diagWhy`), test kancası `window.__dlDiag()`. Test: `tests/test_glitch.py`.
- Şarkı saati `vtime` (16 Aralık akşam): YouTube'un zamanı geç gelen mesajlarla gelir; son 2 s'nin en tazesi (bizim saate göre en
  büyük fark) esas alınır, saatimiz ona atlamadan, en çok %4 hızlanıp yavaşlayarak yaklaşır (60 ms'den büyük fark ve 0,4 s süren
  atlama hemen alınır). Eski düzen her mesajda %30 düzeltiyordu: Mac'te %70/%90 hızda davul 100 ms'ye kadar oynuyor, ışık geride
  kalıyordu. Sahte oynatıcıda `mockMsg` ('late'/'step') gerçeğe benzer geç mesajlar üretir; test `test_sync` (en çok 35 ms, iki
  komşu not arasında en çok 15 ms oynama).
- Swing'li onaltılıklar (17 Aralık, Scar Tissue): egzersizde `swing` (onaltılığın kesri, 1/3 triplet); nota düz, `SWG` e ve a'yı
  `sched`/`schedY`'de o kadar geç çalar. Test: `test_play` (Scar Tissue, sadece davul).
- Şarkı üstünde beat (`loopSong`) + ölçü döngüsü: şarkı atlamadan sürer, her şarkı ölçüsü döngüdeki ölçü(ler)i çalar (`playM`).
- `wake()`: her çalmada sesi açar: iPhone'da ses oturumu "playback" (`audioSession`; yoksa sessiz `<audio>` döngüsü), durmuş
  sesi yeniden başlatır; sistem sesi durdurursa (`onstatechange`), sayfa dönünce ve dokununca kendiliğinden. Test: `tests/test_audio.py`.
- Şarkı etiketleri: `prep` ölçüye `cue` ('RD'/'HH': sağ el hi-hat ↔ ride geçişi) koyar; `drawLineG` bölüm adını ve "Ride"/"Hi-hat"
  etiketini `.blab` olarak çizer (etiketli satıra 20 px üst bant, `.row.lab`). Test: `tests/test_labels.py`.
- Görünüm (17 Aralık, varsayılan): `ui4()` (LS `ui4`, açık; eski görünüm `#tasarim-kapat`, geri `#tasarim`), `applyUI`, `markTab`, sekmeler
  `#tabs4`, Ayarlar `openSet`, ana sayfa `viewHome4`; CSS `#ui4css` (hepsi `.ui4` ile sınırlı). Test: `tests/test_ui4.py`.
- Ritim alfabesi harf kartları (25 Aralık): egzersizde `letters` (`{lane, mode, cap}`), `drawLetters` (vuruş başına kart, `geo` `mini`),
  `letterKey`, "Harfler / Nota" `.abvw` (LS `letView`); harf tabloları `LET4`/`LET3`. Veri `scripts/rhythm_alphabet.py`. Test: `tests/test_letters.py`.
- Doğaçlama atak (25 Aralık): builder `impfill` (`impState`/`makeImp`/`impControls`), ölçü kutuları `drawPhrase` (`S.ph`), ses her ölçünün
  başında ölçü numarasını söyler (`ex.barNum`, `S.barv`, kanca `__dlSay`). Veri `scripts/imp_fill.py`. Test: `tests/test_impfill.py`.
- Gönder (25 Aralık): `shareBtn(get)` konu, egzersiz (`.acts`, seviye + tempo) ve teori dersi sayfalarında; `navigator.share`, yoksa
  kopyala/WhatsApp paneli (`.shpop`). Test: `tests/test_share.py`.
- Günlük drill (deneme): `#drill`, `#drill-N` (`viewDrills`, `viewDrill`, `drillEx`); veri `drills` (`scripts/drills.py`).
  Test: `tests/test_drill.py`.
- Moeller figürü: `MOE` (3D model, notalardan Down/Up/Tap), `pl.clock()` (oynatıcının salt okunur saati), egzersizde `anim: 'moeller'`;
  konu videosu `vidBox` (`media/`). Veri `scripts/moeller.py`. Test: `tests/test_moeller.py`.
- 3B davulcu: `js/hum.js` (three.js `js/three.module.min.js`, model `media/drummer.txt` ← `scripts/build_human.py`, MakeHuman CC0),
  tek sahne `stage()` (bir WebGL bağlamı; figür resmi kendi tuvaline kopyalar, notları üstüne çizer), `stage3()`/`on3d()`/`time3()`.
  MOE figürü ve LES dersleri (`paint`, `st3`, kamera `makeView().c3`) 3B; "3B insan" anahtarı `moe.3d`; yavaş cihazda 2B. Test: `tests/test_hum.py`.
  Baget kavrayışı `media/grip.json` ← `scripts/grip.py` (derili ağda çözülür); el yakın çekimi `hand3` (adımda `cam3`).
  Model değişince sırayla: `build_human.py` → `grip.py` → `bake_ao.py` (el kıvrımlarının gölgesi, renklere işlenir).
  Önden kamera yukarıdan (16°, Alper'in fotoğrafları); el dönüşü 25° (`RA`); parmaklar bageti sarar (`grip.py` `CURL`).
- Başlangıç dersleri: `LES` (MOE modeli + standart set, adım adım çizim; pedallar `PD`/`foot`/`stroke`, `LES.live` ayaklar;
  el `drawHand`/`drawFulcrum`/`drawGrips`/`drawBalance`, vuruş `strokeArm`), teori bloğu `{t:'fig', steps}`, ders `ex` bloğunda
  `anim: 'pedal' | 'moeller'`, konu `baslangic` (`lessons` listesi), çocukta `basCard`. Veri `scripts/basics.py`. Test: `tests/test_basics.py`.

## Bekleyenler (Alper'den)
- Hysteria: notadaki üçgen nota başlarının anlamı ve okunamayan 16'lık atak ölçüleri (ya da net bir nota dosyası); Scar Tissue ve
  Teen Spirit'in kolay seviyeleri (MuseScore, `Belgeler/MuseScore4/Scores/Drum Lab`).
- "Super Simple Beginner Songs" (5-10 çok kolay şarkı), çocuk şarkılarının 4. seviye notaları, Stiller/Ataklar notaları.
- iPhone'da sesli ekran kaydıyla deneme (senkron, kasma, davulla başlayan şarkıda sayım).
- 3B davulcu iPhone'da: hız ve görünüm (dersler, Moeller, video, yeni baget kavrayışı).
- Bang Bang: kıtalarda notalar bir vuruş kayık mı (senkron denetimi şüphe; `docs/notes.md`)?
- Nota denetimi soruları: Clint Eastwood 23, Yellow 31-32 / 61-62, Faded 21 ve 58.
- Superstition: notada ikinci çizgideki (D5) × ne? Şimdilik hayalet hi-hat (`g`) yazıldı (55, 61, 62, 64, 66-68).
- Kalan kendi ses kayıtları (sayım heceleri), Seven Nation Army beat egzersizi / çocuk şarkısı yeniden kurulsun mu,
  çocuk Billie Jean haritası yeni haritayla güncellensin mi, Radioactive giriş esi.
