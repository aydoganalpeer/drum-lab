# Müzik defteri: spec özeti

Asıl belge (her zaman o geçerli): https://claude.ai/artifact/RDWRfokBG88xCNxazU9Qaj

## Amaç
Davul dışında enstrüman çalmayan ve müzik teorisi bilmeyen bir davulcunun kendi parçasını en az zahmetle yazabilmesi.
Her özellik, her karar ve her düzeltme bu ölçüyle sınanır.

## İlkeler
1. Kulak karar verir; teoriyi uygulama taşır.
2. Davulcunun gücünden başla: ritim, form, dinamik.
3. Ekranda en çok tek bir sonraki adım; yapacak bir şey yoksa ipucu da yok. İpuçları kapatılabilir.
4. Zaman kutsaldır: çalma kaymaz, nota düşmez, ses kaybolmaz. Hiçbir özellik bunun önüne geçmez.
5. Hiçbir şey kaybolmaz: geri al, önce dinle, kendiliğinden kayıt.
6. Dürüstlük: Claude müziği duymaz; çalışmayan şey açıkça yazılır.
7. Parça yazanındır.
8. Sadelik bütçesi: bir ekran tek iş görür.
9. Önce bütünlük ve akış (Alper, 28 Aralık 2026): parça çok basit, klişe bile olabilir; önemli olan bütünlüğü olması ve akması. Şaşırtma
   yalnız istendiğinde. Uygulamadaki Claude dahil hiçbir öneri bunun önüne geçmez.

## Donanımlar
D1–D30, adlarıyla `checks.js` içindeki `CAPS` listesinde durur. Her donanımın en az bir kontrolü vardır.

## İki sürüm, tek kod
Aynı dosyalar iki yerde yayınlanır. Sayfa hangisinde olduğunu kendisi anlar (`index.html`deki ilk betik, `app.js`de `SOLO`).

| | Claude'daki sürüm | GitHub sürümü (`SOLO`) |
|---|---|---|
| Adres | claude.ai/artifact/TTxCuvemYFhkq94mHUuotF | aydoganalpeer.github.io/drum-lab/muzik-defteri/ |
| Claude ile çalışma (D14) | "Claude'a götür": soru ve parça sohbete gider | aynı; ayrıca kendi API anahtarını girmiş cihazda içeride sohbet |
| Cihazlar arası eşitleme (D22) | var | yok; parçalar o cihazda, taşımak için yedek dosyası |
| Telefonda mikrofon (D1) | Claude uygulaması izin vermiyor | tarayıcıdan |
| Dosya indirme (D20) | Claude'un penceresi | telefonda paylaşma penceresi, bilgisayarda düz indirme |
| Ana ekran, internetsiz (D23) | yok | manifest + `sw.js` |
| MIDI klavye (D6) | sayfaya izin verilmiyor; "Klavyeyle çal" parçayı kopyalayıp öbür sürümü açar | bilgisayarda Chrome, Edge, Firefox; iPhone'da yok |

Parça bir sürümden ötekine panoyla taşınır: birinde Parçalar > Bu parçayı kopyala , öbüründe
Parçalar > Kopyalananı al. Karar `T.moveVerdict`te: buradaki hali son taşımadan beri değişmediyse gelen onun yerine geçer; iki yerde de değiştiyse
gelen açılır, buradaki "(buradaki hali)" adıyla ayrı parça olarak saklanır. Yedek dosyası (Hepsini dosyaya al) da iki sürümde açılır: aynı parçanın yenisi kalır.

**Claude'a götür** (D14, Alper 30 Aralık 2026: "Orayı kaldır … onun yerine 'bunu Claude'a götür' seçeneği olsun … direkt parça sana gitsin ve sorumu sana
iletebileyim"). Uygulamanın içindeki Claude paneli kalktı; `sample` artık istenmez. Üstteki düğme (`gotDlg`) soruyu alır, hazır üç soru da var. "Sohbeti aç"
`https://claude.ai/new?q=` ile soru + parçanın tarifini (`T.letter`: kimlik, açık yer, form, bölüm bölüm nota, akor, bas, davul, trafik) yeni sohbetin
kutusuna yazar; gönderen kullanıcıdır. Aynı metin panoya da konur; "Kopyala" süren bir sohbete eklemek içindir. Bağlantı 14.000 karaktere kadar metin
taşır; 13.000'i aşan parçada bağlantıya yalnız soru girer, notalar yapıştırılır. `#ai` paneli artık yalnız uygulamanın kendi önerileridir (Parçama bak,
Hızlı akor önerisi, Şaşırt) ve iki sürümde de yandan açılır.

**Klavyeyle çal** (D6, Alper 30 Aralık 2026: "MIDI'yi de bağlayabileyim"). Claude'un içindeki sayfa klavyeye izin alamaz ve böyle bir yetki yok. Ton ve
zaman > MIDI klavye bağla izin alamazsa "Klavyeyle çal" düğmesi çıkar: bütün defter (açık parça başta) panoya kopyalanır, GitHub sürümü `#klavye` ile açılır. Orada `klvDlg`
iki adım gösterir: Defterimi getir (ya da Cmd+V), Klavyeyi bağla. Basılan nota pencerede görünür ("Duyuyorum: E5"). Parça adres çubuğunda taşınmaz:
bağlantıyla parça açılabilseydi, API anahtarının durduğu sayfaya dışarıdan içerik sokulabilirdi. Dönüş aynı panoyla.

### GitHub sürümünde Claude
Sayfa tarayıcıdan doğrudan `api.anthropic.com/v1/messages` adresine konuşur (`app.js`de `mkApi`; model ve adres `API` sabitinde). Anahtarı kullanıcı
uygulamaya kendisi girer (Parçalar > Claude bağlantısı); yalnız o cihazın `localStorage`ında (`md.key`) durur. **Anahtar depoya, yedek dosyasına, ekrana,
test kancasına ya da sohbete girmez; kullanıcıdan sohbette istenmez.** Max planının aylık API kredisi bu kullanımı karşılar (claude.ai > Settings >
Billing > API credits). Testler gerçek API'ye gitmez: `dev/e2e.py` sahte bir `api.anthropic.com` kurar (akış, düşünme blokları, hatalar).
Gerçek uç noktaya karşı elle doğrulanan: sahte anahtarla istek gidiyor (CORS geçiyor), 401 doğru okunuyor. Gerçek anahtarla ilk cevap cihazda denenir.

## Yayın kuralı
Aşağıdaki koşular sıfır hata vermeden hiçbir sürüm güncellenmez. Sonuç `dev/last-run.json` dosyasına yazılır ve uygulamanın Kontrol ekranında görünür.

    node dev/sw-list.js           # dosya eklendi ya da çıkarıldıysa: sw.js içindeki listeyi yeniler
    node dev/run-checks.js /tmp/node.json   # saf mantık + dosya düzeni
    python3 dev/e2e.py /tmp/e2e             # gerçek tarayıcıda, kullanıcı gibi: Claude'un içinde ve dışında, Chromium + WebKit
    python3 dev/write-run.py /tmp/node.json /tmp/e2e/e2e.json

Sonra iki yere birden: depoya push (GitHub Pages yaklaşık bir dakikada yayınlar; canlı adresi curl ile doğrula) ve Claude'daki sayfa.
Yeni bir donanım eklenirse önce spec belgesine, sonra `CAPS` listesine, sonra kontrolüne yazılır.
Gerekenler: playwright (chromium, webkit), numpy; varsa mido, music21. WebKit ses açamıyorsa: gstreamer1.0-plugins-base ve -good kurulu olmalı.

## Bu depoda
Bu klasör Drum Lab deposunun içinde ayrı bir uygulamadır; Drum Lab'in dosyalarına buradan dokunulmaz, kendi `sw.js` ve önbelleği vardır
(`muzik-defteri-…`). Drum Lab'in servis çalışanı güncellenirken bu adresteki bütün önbellekleri siler; defter bir sonraki internetli
açılışta eksik dosyaları kendisi tamamlar (`warm`, kontrolü e2e'de).

## Dosyalar
- `index.html`, `app.js`: arayüz
- `theory.js`: gam, akor, eşlik, öneri, MIDI, yedek birleştirme
- `hum.js`: sesten nota, ton bulma
- `sound.js`, `tap.js`: ses motoru, zamanlayıcı, zaman ölçeri
- `leadsheet.js`: MusicXML lead sheet
- `checks.js`: donanım kontrolleri (Node'da, tarayıcıda ve uygulamanın içinde aynı dosya)
- `sw.js`, `manifest.webmanifest`, `icons/`: GitHub sürümünde ana ekran ve internetsiz açılma
- `dev/`: kontrol betikleri (`run-checks.js`, `e2e.py`, `sw-list.js`, `write-run.py`) ve son koşunun özeti
- `s/`: ses örnekleri (CC0: Virtuosity Drums, VCSL, VSCO 2 CE, Karoryfer Black And Green Guitars, Meatbass, Swirly Drums); `lame.min.js`: MP3 kodlayıcı (lamejs)

## Şaşırt ve küme sesler (D24, 25 Aralık 2026)

Alper'in istediği yön: nüans, şaşırtma, disonans, küme (cluster); klişe bir fikir ufak bir detayla başka yere gitsin.

- **Şaşırt** (Melodi ve Akor ekranında, Claude olmadan çalışır; `T.twists`, `T.chTwists`, app.js `twist`): her dokunuşta üç kart,
  parça aynen kalır, tek bir küçük detay değişir; kart detayı adıyla söyler. Dinle / Al / geri al öteki kartlarla aynı.
  Melodide sekiz fikir: tek yanlış nota (gam dışı yarım ses), kayan vurgu (bir ölçü bir sekizlik geç), havada kalan cümle,
  fırlayan nota (oktav), kayan zemin (son notalar yarım ses), susan nota, uzayan nota, yan kapıdan çıkış.
  Akorda altı fikir: aynı nota başka akor (melodi notası yabancı bir akorun içinde kalır), ışık değişsin (majör-minör),
  zemin kıpırdamasın (bas ilk akorun kökünde), erken gelen akor, yandan yaklaş (yarım ses üstünden), küme seslerle.
- **Küme** (Akor ekranında düğme; bölüm başına `cv: ''|'cl'`; `T.cluster`): akor sesleri ve yanlarındaki gerilimler dört sesle,
  en çok bir beşli içinde, ikili aralıklarla dizilir; üçlü ve yedili korunur, akor sesinin yarım ses üstündeki gerilim alınmaz.
  Yalnız sesler değişir: vuruşlar, süreler ve bas aynı kalır. MIDI aktarımına da girer. Claude önerisinde `"voicing":"cluster"|"open"`.
- Telefonda akor araçları iki satır: hiçbir düğme ekranın dışında kalmaz.
- Yok: perde arası sesler (çeyrek ses).

## En önemli iş: söyleneni doğru algılamak (D1, Alper 26 Aralık 2026)

Defter, söyleneni olduğu gibi yazar: önce ritim (her nota doğru vuruşta, doğru uzunlukta), sonra ses. Bunu bozan özellik girmez.

Yöntem (`hum.js`, `app.js` `humDlg` / `calDlg` / `review`):
- **Tık kayıt boyunca sürer** (eskiden yalnız sayarken çalıyordu, söylerken tempo kayıyordu). Tık tiz ve kısa (5,6 / 6,8 kHz, `H.CLICK`);
  ses 3 kHz altında okunur, tık sesi bozmaz.
- **Kayıt ses saatine bağlı** (`micCap`: her parça kendi zamanına konur, düşen parça boşluk kalır). MediaRecorder kullanılmaz.
- **Gecikme kayıttan ölçülür** (`H.clickLag`): hoparlörde tık mikrofona sızar, planlanan tık anlarıyla karşılaştırılır.
  Kulaklıkta tık sızmaz: bir kerelik **Kulaklık ayarı** (sekiz tıkın üstüne "ta"; `md.humLat`). İkisi de yoksa tahmin + uyarı + "◀ Erken / Geç ▶".
- **Nota başı sesin atağından** bulunur (dört bantta enerji yükselişi), perde izinden değil. Patlamalı hecede (ta, da, ba) nota başı
  patlamadır; sesli ünsüzde (na, la) ünlünün açıldığı an; perde ünsüz sırasında değiştiyse zaman, ardından gelen açılmanınki.
  Aynı sesin tekrarı ayrı notadır. Emin olunamayan adaylar yalnız ızgaraya oturuyorsa nota sayılır.
- **Alt bölme kayıttan bulunur** (`H.fit`): her vuruş için dörtlük / sekizlik / onaltılık / üçleme, olabilirlik karşılaştırmasıyla;
  tek bir gevşek nota ritmi inceltmez. Sabit erken/geç söyleme (±50 ms) kendiliğinden düzeltilir.
- Ölçü başından önce başlayan notalar son ölçünün sonuna yazılır (`H.wrap`).
- Kontrol ekranı: kayıtla notaları **birlikte** dinleme, bir adım kaydırma, en küçük notayı elle seçme,
  **kaydı indir** (yanlış çıkan kayıt Claude'a gönderilir, tezgâha gerçek örnek olarak girer; ses depoya konmaz).

Ölçü: `dev/bench/` (bilinen ritimlerle söylenmiş 187 kayıt; ayarda kullanılmayan tohumla). 26 Aralık 2026, `dev/bench/sonuc.json`:

| | ritmi tam doğru kayıt | bulunan nota | fazladan nota |
| --- | --- | --- | --- |
| Eski kod | %58 | %82,2 | %6,8 |
| Yeni, hoparlör | %89 | %98,2 | %1,5 |
| Yeni, kulaklık (ayarlı) | %79 | %92,5 | %6,1 |
| Yeni, kulaklık (ayarsız) | %68 | %77,2 | %22,0 |

Heceye göre (yeni): da, du, daba, kapalı ağız, tek nefes %100; ta %88; na %82; nani %59; la %56. Tık 112 kayıttan 112'sinde bulundu,
gecikme hatası ortanca 0,5 ms. Bilinen zayıflık: kesintisiz "la la / na na". Hedef: hoparlörde %95; her yayında tezgâh yeniden koşar,
sonuç düşerse yayın yok. Sentetik ses gerçek sesin yerini tutmaz: gerçek telefonda ve gerçek sesle doğrulanmadı.

## Ölçü şeridi ve tek sayılı bölümler (D5, D15, Alper 28 Aralık 2026)

Alper: "Ölçüleri kaydırabileyim, nota seçmeden. 8. ölçüden 1. ölçüye kolaylıkla geçebileyim." Bölümler 11 ya da 13 ölçü de olabiliyor.

- **Ölçü şeridi** (`#bn`, `bn()`): araç çubuğuyla nota alanı arasında, bölümün bütün ölçüleri numaralı hücreler. Dokun: o ölçü en solda açılır.
  Sürükle: görüntü parmağı izler. Şerit nota yazmaz, seçmez. Görünen ölçüler dolu, nota olan ölçünün altında nokta, çalan ölçünün
  üstünde çizgi. Melodi, Akor, Bas ve Davul ekranlarında görünür (Akor'da ölçünün akorunu seçer), tek ölçülük bölümde ve Trafik'te yok. Klavyede ← → Home End.
- **Görünen yer** (`T.pageOf`, `T.pageFix`, `T.pageStep`): sabit sayfa yok (29 Aralık 2026, aşağıda "Yakınlaştırma"). Görüntü her yerden
  başlayabilir, son ölçü sona yaslanır.
- **Oradan çal** (`st`, `stBar`, `startAt`; Alper 29 Aralık 2026: "ölçünün üzerine tıklayıp oradan play yapınca oradan çalsın"): şeritte ya da nota
  alanının üstündeki ölçü numarasında dokunulan ölçü başlangıç olur, hücrede küçük ▸ durur. Çal ve Boşluk oradan başlar, bölüm sonunda başa döner.
  1'e dokununca (ya da Home) yine baştan. ‹ ›, kaydırma ve yakınlaştırma başlangıcı değiştirmez. Döngü açıkken başlangıç döngünün içindeyse geçerli,
  değilse döngünün başından çalar. Bölüm ya da parça değişince silinir; "Çalarken yaz" ve Trafik bunu kullanmaz.
  Ortadan başlarken ilk ses duyulana kadar `S.pos()` başlangıcı verir (eskiden bir an önceki ölçüyü veriyor, görüntü bir ölçü geri kayıyordu).
- **Çalarken gezinme** (`fol`): çalarken elle gezilince görüntü çalan yeri izlemeyi bırakır; yeniden Çal'a basınca izler.
- **Bölüm uzunluğu**: hazır uzunlukların yanında "− 1 ölçü / + 1 ölçü" (1–16). Uzatınca görüntü yeni son ölçüye gider.

## Yakınlaştırma ve kesintisiz kaydırma (D5, Alper 29 Aralık 2026)

Alper: "Bu MIDI çubuğunu yaklaşıp uzaklaştırabileyim, ölçüleri daha büyük ya da daha küçük görebileyim. 4. ölçünün sonuna bir şey
yapamıyorum, direkt diğer sayfaya geçiyor. Odaklanamıyorum." Neden: görüntü sabit çiftlerle açılıyordu (3–4, 5–6), 4'ün sonu ile 5'in başı
aynı anda hiç görünmüyordu.

- **Yakınlaştırma** (`ui.zm`, `zoomTo`, `T.zoomStep`): araç çubuğunda büyüteç − ve + (`#zO`, `#zI`), klavyede − ve +, izleme dörtgeninde ya da telefonda
  iki parmak, bilgisayarda Ctrl/⌘ + tekerlek. Yarım ölçüden bölümün tamamına. Parmağın ya da imlecin altındaki yer yerinde kalır; düğmede son
  dokunulan ölçü görünür kalır. Seçim cihazda saklanır, bölüm değişince sürer. Hiç seçilmediyse eskisi gibi ekrana göre.
- **Kaydırma**: ‹ › ve ← → bir ölçü; izleme dörtgeninde yana iki parmak (⇧ + tekerlek) kesintisiz; ölçü şeridinde dokunulan ölçü en solda açılır.
  Yani 4'e dokununca 4–5 birlikte görünür.
- **Kenarda sürükleme**: nota sağ ya da sol kenara sürüklenip orada tutulursa görüntü yavaşça kayar, nota ölçü çizgisini aşıp uzar.
- **Çok uzaktayken** hücreler parmağa yetmiyorsa (dokunmada 10, farede 5,5 pikselden dar) dokunmak nota yazmaz, oraya yaklaşır.
- **Çalarken** bir notaya dokunulursa görüntü çalan yeri izlemeyi bırakır, çalışılan yerde kalır; yeniden Çal'a basınca izler.
- İki parmak değince ilk parmağın başlattığı nota geri alınır, yakınlaştırma nota yazmaz.

## Üst oktavlar, ölçü döngüsü, akor uzunluğu (D5, D12, D9; Alper 28 Aralık 2026)

Alper: "Daha üst oktavda bir şey yazmak istiyorum ama çıkamıyorum. Ölçüleri spesifik seçip looplayabileyim. Akorların ne kadar
uzayacağını da seçebileyim."

- **Dikey pencere** (`vw`, `viewBy`, `T.viewAuto/viewWin/viewShift`): kendi hâlinde bütün notalar görünür. ▲ ▼ (`#vU`, `#vD`) bir oktav,
  nota adlarını sürüklemek adım adım, bilgisayarda tekerlek ve ↑ ↓ kaydırır. Notalar oynamaz; dışarıda kalan nota sayısı okun yanında.
  Melodi C2–C8 (`T.VR`). Tuşlar görünen oktava gelir, kök tuşta oktav numarası var. Eskiden notası olan bölümde alan yalnız var olan
  notaları kapsıyordu; "Oktav +" görüntüyü değil melodinin tamamını taşıyordu (artık adı "Melodi ↑ oktav").
- **Ölçü döngüsü** (`lp`, `loopOf`, `T.loopEv`, `#lpB`): düğme, sonra ilk ve son ölçüye dokunmak ya da şeritte sürüklemek; aynı ölçüye iki kez
  dokunmak tek ölçü. Çalarken seçilir: çalma durmaz, vuruş kaymaz (`S.update`, `off`). Süren akor ve bas döngü başında yeniden vurulur, melodi
  vurulmaz. "Çalarken yaz" döngünün içine yazar. Parça ve bölüme özeldir, kaydedilmez; öneri dinlerken ve Trafik'te uygulanmaz.
- **Akor uzunluğu** (`T.CLEN`, `chHits`, `p.cl` bölümün, `p.cx` tek akorun ayarı): dörtlük, ikilik, 1, 2, 4 ölçü, sonraki akora kadar. Süre dolunca
  aynı akor yeniden vurulur; ölçü çizgisine göre sayılır. "Uzun" çalımda geçerli. En kısa akor değişimi hâlâ yarım ölçü.

## Sakin ekran, parçaya bakış, geçişler (D13, D14, D15, D21, D22; Alper 28 Aralık 2026)

Alper: "Aşağı taraflarını göremiyorum" (bilgisayarda), "uygulamayı olabilecek en iyi haline getir … beni darlamayacak hale getir",
"daha detaylı analiz edebilmen lazım", "önemli olan bütünlüğü olması ve akıyor olması".

- **Kesilen ekran altı**: geniş yerleşimde `body` ızgarasının satırı `auto` idi; Claude sohbeti uzadıkça bütün uygulama ekrandan taşıyordu.
  Artık `grid-template-rows:minmax(0,1fr)`: sohbet kendi içinde kayar. Kontrol: üç pencere boyunda 30 paragraflık sohbet (`tall_checks`).
- **İpucu çubuğu** (`STEPS`, `stepFor`, `gShow`): yapacak adım kalmayınca kaybolur; Parçalar > "İpuçları: açık/kapalı" (`md.tips`). Sürtüşen nota
  artık çubukta değil "Parçama bak"ta (D8); nota alanındaki işareti duruyor.
- **Nota alanı** (`autoWin`, `T.viewAuto`, `T.fitNs`): notaların çevresi, en az bir buçuk oktav. Bölümler toplam 21 yarım sese sığıyorsa hepsi aynı
  pencereyi kullanır. Yazarken kaymaz; yalnız dışarıda bir nota belirince yeniden kurulur. Tuşlar notaların ortasındaki oktavda açılır (`autoPo`).
- **Parçaya bakış** (`T.look`): sayılabilen bulgular (Trafik'te hiç çalmayan katman, trafikte olmayan bölüm, boş ölçüler, sert geçiş, neredeyse aynı
  bölümler, sürtüşen nota, açık son). Yargı vermez. "Parçama bak" Claude'suz çalışır; madde (`ptEl`, `goTo`) o bölüme ve ölçüye götürür.
- **Claude** (`RULES`, `T.analyze`): her istekle hesaplanan döküm gider (bölümlerin ritmi, ses aralığı, ortak notalar, geçişler, bulgular). Cevapta
  `points:[{part,bar,layer,text}]` dokunulur maddeler olur. "Ayrıntılı incele" ya da istekte analiz/ayrıntı/incele geçerse `effort:'high'`, yoksa
  `medium`. "Her kart setinde biri şaşırtsın" kuralı kalktı.
- **Geçişi dinle** (Trafik, `play({pre:2})`): önceki bölümün son iki ölçüsünden girer. Hiç çalmayan katman için "Hepsinde aç" / "Böyle kalsın".
- **Çalma ve kopyalama**: ölçü menüsünde "Buradan çal" (bilgisayarda ⇧ Boşluk, `play({at})`), döngüdeki ölçüleri birlikte kopyalama.
- **Taşıma**: bilgisayarda parça doğrudan ⌘V ile gelir, ⌘C ile kopyalanır (yazı alanı ya da pencere açıkken değil).
- Sekiz bölüm (A–H). Tempo 320'ye kadar; mırıldanma 220'nin üstünde sekizlik kaçırdığı için pencere yavaşlatmayı söyler (ölçüldü: 220'de doğru,
  240'ta hatalı).

## Yazma tarzı (D25, Alper 28 Aralık 2026)

Alper: "Her parça yazma tarzı farklı … Önemli olan Jakob Bro tarzında improvizeye açık bir melodi olsun, melodinin bir formu olsun; o formda
akorlarda esnetip istediğimiz yere gidebilelim. Akoru gitarcıya bulduracağım. … Diğer yandan ritmik bir yapı bulurum, onun üstüne layer'larım."

Tarz parçanın içinde durur (`song.st`), her an değişir, hiçbir notaya dokunmaz. Yalnız uygulamanın ne sorduğunu ve ne önerdiğini değiştirir.

| | Melodi ve form (`mel`) | Ritim ve katmanlar (`rit`) | Serbest (`''`) |
|---|---|---|---|
| Asıl yazı | melodi ve formu | groove ve katman sırası | hepsi |
| İpuçları | melodi, B, form, doğaçlamaya açık yer, kâğıt | davul, bas, kısa motif, katmanların girişi | eskisi gibi |
| Söylenmez | akor, bas ya da davul eksikliği; sürtüşen nota | boş ölçü, benzer bölüm, yoğunluk farkı | |
| Tek dokunuş (Trafik) | tema, açık, tema (`T.formIdeas`) | katman katman (`T.formIdeas`) | |
| Lead sheet | akorsuz (kutuyla açılır) | akorlu | akorlu |

- **Açık blok** (`form[].o`): Trafik'te "Doğaçlama". O blokta melodi susar, form sürer; lead sheet'te, metinde ve Claude'a giden tarifte görünür.
- Seçim yeri: boş parçada başlangıç ekranı, sonra Parçalar > "Bu parçanın yazma tarzı". Seçmek zorunlu değil.
- Claude'a tarz her istekle gider (`T.describe`); kuralları `RULES` içindeki "Yazma tarzı" bölümünde.
- Dört ve daha çok ayrı bölüm arka arkaya gelip hiçbiri dönmüyorsa `T.look` bunu söyler (`return`): bütünlük.

## Ambient gitar (D10, Alper 29 Aralık 2026)

Alper: "Akorları piyano yerine Bill Frisell veya Jakob Bro tarzı elektroniklerle çal." Sesler > Akoru çalan > Ambient gitar (`cs:'gtr'`).

- Ses: gerçek elektro gitar kayıtlarından (CC0, Karoryfer Black And Green Guitars) uzun, tutulmuş 12 nota (`s/g_*.mp3`). Her notanın kendi
  armonikleri kendi oranında tutulur, perdesi kaymaz (ölçüldü: en çok 4 sent).
- Çalış (`voice`): ses pedalı gibi açılır (vuruş duyulmaz), 1,5 saniyede söner; notalar sağa sola hafif dağılır.
- Pedallar (`graph`): tempoya bağlı (noktalı sekizlik) iki kulağa sırayla giden delay, her turda koyulaşır, sonu reverb'e karışır.
  Yalnız gitar girer; öteki sesler değişmedi. Durunca yankı da kapanır (`G.echo`). MP3'ün sonuna 6 saniye kuyruk.
- Akorlar birbirine bulaşmaz (29 Aralık'ta bulundu: her ölçüde akor değişince eskisi yenisinin 0,9'u kadar duyuluyordu; delay'den). Akor
  değişmeden 0,45 s önce sönmeye başlar, delay'e gidişi daha da erken kesilir; son akorda kesilmez. Kontrolü: yarım ses kayan iki akorda eskisi
  yenisinin dörtte birinden az.
- Akor geç kalmaz (29 Aralık'ta bulundu: açılış 0,5 s sürüyordu, akor bir vuruş geç oturuyordu). Açılış en çok 0,16 s; kontrolü: çeyrek
  saniyede sesin en az 0,6'sı yerinde.
- Yalnız ses değişir: notalar, vuruşlar ve akorlar aynı kalır.

## Bas akordu (D10, 29 Aralık 2026)

Alper: "Bir şeyler kötü duyuluyor, anlamıyorum." Ölçünce çıktı: kontrbas örneklerinden la (A1) atakta 33 sent tizdi, sol (G0) 23 sent pesti.
Her bas örneğinin kendi kayması `MEL.bass`'ta üçüncü sayı olarak yazılı (sent) ve çalarken geri alınır. Kontrolü: 28-57 arası her nota
en çok 15 sent kayık. Yeni örnek eklenince önce akordu ölçülür.

Not (29 Aralık 2026): WebKit'te mırıldanma kontrolünde bazen nota kopuyordu, nedeni bulundu. Deneme makinesinde o motorun ses saati kayıt başlarken bazen
yaklaşık 1 saniye donup zıplıyor ve mikrofon akışından ses kayboluyor; eski ve yeni sürümde aynı, yan yana ölçüldü. Kontrol artık saati ayrıca izliyor:
donmuş kayıt geçersiz sayılıp yenisi alınıyor (en çok sekiz), donmayan kayıtta bütün notalar isteniyor. Gerçek iPhone'da böyle bir donma görülmedi ama
ölçülmedi de. Kaydı ayrı iş parçacığına almak (AudioWorklet) hâlâ iyi bir fikir; gecikme ayarları değişeceği için mırıldanma ölçümüyle birlikte yapılmalı.

## Riff: melodinin altında ikinci ses (D26, 29 Aralık 2026)

Neden: "Leo Hornstraat 28"de riff temanın altında dönüyor ve bölümün akoruna göre nota değiştiriyor. Uygulamada bölüm başına tek melodi vardı.

- Veri: bölümde isteğe bağlı `rf` dizisi, `mel` ile aynı biçimde (`[tik, uzunluk, nota]`). Yoksa bölüm eskisi gibidir, eski parçalara hiçbir şey yazılmaz.
- Çalma: melodi katmanıyla birlikte çalar ve susar, melodiden hafiftir (`vol.r`, varsayılan 0,6; Sesler'de Riff kaydırıcısı).
- Düzenleme: Melodi ekranında Melodi / Riff düğmesi hangi sesi yazdığını seçer. Koyma, sürükleme, silme, ölçü kopyalama, tuşlarla yazma,
  oktav ve temizleme yalnız seçili sese dokunur. Öbür ses gölge olarak görünür. Mırıldan, Ritmi vur, Şaşırt ve Ritme ses ver hep melodiye yazar.
- Ölçü sayısı, ikiye katlama ve gam değişimi iki sesi birlikte taşır. Lead sheet yalnız melodiyi yazar. MIDI'de riff kendi izinde ve dosyasındadır.
- Uygulamanın içindeki Claude riff'i görür (`T.describe`).

## Formdaki yerler: A, A2, B, B2 (D27, Alper 30 Aralık 2026)

Alper: "İkinci B kısmı geldiğinde sadece o ikinci B'yi düzenlemek istiyorum … A olsun, tekrar aynı şeyi kullanacaksam A2 olsun orası ve böyle
sıra sıra gitsin. Melodinin içinde de ben onları tek tek ayarlayabileyim. … Yeni section'lar açarken onu formda, trafikte daha rahat oturtabileyim."

- **Yer** (`T.places`): formun her geçişi (×2 iki yerdir) kendi adını taşır; ad, harfin kaçıncı gelişi olduğudur: A, A2, B, C, B2. `parts` anahtarı
  bölümün ilk duyulduğu yerin adıdır (`T.norm`, her form değişikliğinden sonra). Eski parçalarda hiçbir ad ve hiçbir nota değişmez.
- **Aynı ya da ayrı**: tekrar eden yer, dokunulmadıkça ilkinin aynısıdır ("=A") ve ilki değişince o da değişir (bir kez söylenir). O yerde bir şey
  değiştirildiği an (nota, akor, bas, davul, riff, uzunluk, öneri) yalnız orası ayrılır (`fork`/`T.split`); ×n satırı gerekirse bölünür, süre ve katmanlar
  aynı kalır. Sonunda hiçbir nota değişmediyse yer ayrılmaz (`forkEnd`). Tempo, ton, ölçü ve ses ayarı hiçbir yeri ayırmaz. Geri al eski hâli getirir.
- **Ekran yerinde durur**: görüntü, döngü ve başlangıç ölçüsü bölümün anahtarına değil yerin adına bağlıdır (`lab()`); ayrılırken hiçbir şey kaymaz.
- **Şerit** (`strip`): formdaki her yer sırasıyla bir düğme. Telefonda dörtten çok yer olunca kendi satırına iner, yana kayar; "+" hep görünür.
  Formda olmayan bölümler sonda ve soluk.
- **Bölüm penceresi** ("4 ölçü" düğmesi): yerin durumu (neyin aynısı, kiminle ortak), Şimdi ayır, Yeniden B ile aynı yap, Arkasına bölüm ekle,
  Formdan çıkar. Tek kalan A çıkarılamaz.
- **Bölüm ekle** (`addPart`; şeritteki "+", Trafik'teki "+ Bölüm ekle", satırdaki ⋯): önce yeri seçilir (Başa ya da hangisinin arkasına; "B ile C
  arasına girer"), sonra ne geleceği: var olan bir bölüm (altında alacağı ad: "A3 olur") ya da sıradaki yeni harf. En çok 8 harf.
- **Trafik**: satır adı yerin adıdır, tekrar satırı A–A2; başka yerin aynısıysa altında "= A". ⋯: Notalarını aç, Altına bölüm ekle, Ayır ya da aynı yap,
  Her tekrarı ayrı satır yap, Formdan çıkar. Yeni satır görünür yere kayar ve bir an parlar.
- **Claude ve bakış**: tarif yerleri sırasıyla sayar; "part":"B2" yalnız o yeri değiştirir, B aynı kalır. A2, A'nın kopyası diye kusur sayılmaz.
  Lead sheet, MIDI ve döküm ayrılmış yeri kendi hâliyle yazar.
- **Intro ve Vamp** (Alper, 30 Aralık 2026: "intro ekleme kısmı olsun, vamp ekleme section'ı olsun, bunları kolay navige edebileyim"): iç adları `I` ve `V`,
  ekranda, kâğıtta ve Claude'a giden metinde `T.say` ile "Intro", "Vamp", "Vamp 2". Bir satırları bir yerdir: Vamp ×4 şeritte tek düğme, dört kez döner.
  Trafik'te "+ Intro" ve "+ Vamp"; Bölüm ekle penceresinde de var. Intro arkasından gelen, Vamp önündeki bölümün altlığını (akor, bas, davul, riff; melodisiz)
  alır; Vamp en çok 4 ölçü, ×4, notu "işaretle çık". Form fikirlerinde Intro yalnız başta bir kez çalar. Bilgisayarda Q ve W önceki, sonraki bölüme geçer.
- **Az ve büyük bölüm** (Alper, 30 Aralık 2026: "A1, A2, B, C, B2, B7 falan çok karışıyor … ölçülerini büyütüp … A, B, C, tekrar A2"): "Altındakiyle birleştir"
  (`T.merge`) iki yeri tek bölüm yapar, **duyulan aynı kalır** (kontrol bütün olayları karşılaştırır). Bir yarıda kapalı katmanın notaları o yarıda silinir;
  akorun çalımı, küme olup olmadığı ve ses dizilişinin yeniden başladığı yer `cy` alanında, akorun sustuğu yer `N.C.` ile saklanır; yürüyen bas nota olur.
  En çok 16 ölçü; dönen Vamp ve biri doğaçlamaya açık iki yer birleşmez. Birleşen, var olan bir bölümün aynısıysa ona bağlanır.
  "Adını değiştir" (`T.relabel`) harfi değiştirir; kullanılan harf onun çeşitlemesi olur (B2 → A2). Tek kalan A'nın adı değişmez.

## Grup sesleri ve şiddet (D28, D29, Alper 30 Aralık 2026)

Alper: "Bu kayıttaki soundları deftere de alsana. Orada da duyabileyim ben yazarken." Trio ve tenor kaydındaki çalgılar defterde de var; böylece yazarken
grubun sesi duyulur.

- **Çalgılar** (Ses düğmesi, `mixDlg`): melodiye Gitar (`egtr`, tele vuruş) ve Tenor (`tenor`), akora Gitar, basa Kontrbas 1958 (`song.bs='kb'`).
  "Grup" düğmesi üçünü birlikte seçer. "Yalnız bu bölümde" işaretliyse seçim o bölümde kalır (`p.ms`): riff gitarda, tema tenorda olabilir.
  Tenor tek ses çalar; melodi ondayken riff kendiliğinden gitara geçer.
- **Tenor**: yazılandan bir oktav aşağıda duyulur (tenorcu kâğıdı böyle okur; kayıtta da böyleydi). Bağlı notalar (`e.lg`, `T.events` işaretler) tek nefeste, uzun notada geç başlayan titreme, kısık çalınca koyulaşan ton. Uzun nota sönmez:
  örnek 1,6–3,9 saniye arasında döner, iki uç dosyada birbirine eşlenmiştir.
- **Fırça** (`p.dk='br'`, Davul ekranında Baget / Fırça): bölüm başına. Trampet, kenar, ride, tomlar, crash ve ayak gerçek fırça kaydı. Yeni satır
  "Daire" (`st`): trampette sürtme, sonraki daireye kadar sürer, en çok bir ölçü. Yalnız fırçada (ya da içinde nota varsa) görünür. Hazır ritim: "Fırça, daire".
- **Şiddet** (`p.dy`, −2 fısıltı … 2 tepe; bölümün menüsünde): bütün katmanlar birlikte kısılır, sesin rengi de değişir; notalar ve zaman aynı.
  MIDI ve MP3'e de girer. Takımı, şiddeti ya da çalgısı farklı iki bölüm sessizce birleşmez (`T.mergeNo`).
- Sesler dosyada akortlu; kalan kayma `MEL.kb`deki üçüncü sayıda. Kontrol: her nota en çok 12 sent.
- Kayıttaki kadar iyi değil: kayıtta nota başına daha çok örnek, nefes alan tempo ve ortak oda var; defterde bunların sadesi.

## Çalarken kayıt: istenen ölçüden, müzik programı gibi (D30, Alper 1 Ocak 2027)

Alper: "Kaydı istediğim ölçüden başlatabiliyor olmalıyım. O kayıt şeylerini daha geliştirsene." ve MIDI ile denerken: "Ritmik olarak çok accurate
kaydetmiyor … Baya böyle müzik programı gibi çalışması lazım."

Ölçülen neden (eski sürüm): her nota ekrandaki ızgaraya (çoğu zaman sekizlik) yuvarlanıyordu; üçlemeler ve onaltılıklar her zaman bozuluyordu. Basılan an
`currentTime`dan okunuyordu (±6 ms sıçrar) ve olay geç işlenirse geç yazılıyordu. Her notada parça yeniden kuruluyordu. 480 denemelik sınavda eski yöntem 162,
yenisi 476 çalışı nota nota doğru yazdı (`checks.js`, "Ritim okuma sınavı").

- **Nereden** (`recWin`, `recGo`): şeritte seçilen ölçüden; düğme söyler ("● 5. ölçüden yaz"). Döngü açıksa döngüye. Uzunluk 1, 2, 4, 8 ölçü ya da sonuna kadar.
  Ölçü menüsünde "● Buradan yaz". Mırıldan, Ritmi vur ve "Az önce çaldığımı al" da seçilen ölçüden koyar; gerisine dokunmaz. "+ 4 ölçü" bölümü uzatıp oradan başlar.
- **Ayarlar** (`RO`, `recDlg`, cihazda kalır): sayım (1, 2 ölçü, önceki ölçünün sesi, ilk notamda başla, hemen), eskinin üstüne ya da yerine, başa dön ya da dur, kayıt hızı
  (%100, 85, 70), ritmin yazılışı, tık, sol el basa (C4 altı), basış şiddeti, klavye ayarı.
- **Saat** (`sound.js` `heard`, `tickAt`): olayın kendi zaman damgası, `getOutputTimestamp` ile o an duyulan sese çevrilir. Tutarsızsa (Safari) `currentTime`ın üst zarfı ve
  bildirilen gecikme. Kontrolü: sayfa 90 ms'ye kadar takılırken 12 nota, en çok 6 ms sapma.
- **Klavye ayarı** (`keyCal`, `RO.kl`): tıkla on iki vuruş; ortanca fark sonraki kayıtlardan çıkarılır. Gerçek klavyede ölçüm Alper'de.
- **Ham kayıt**: çalınan her şey ham hâliyle durur (`rc.raw`, `TK.raw`); ekranda tam basıldığı yerde görünür, deftere tur dönünce ya da bitince topluca yazılır. Bütün
  kayıt tek geri al adımı. Bitince satır: Dinle, Yeniden, Ritim, Sil; ritim sonradan değiştirilince ham kayıttan yeniden yazılır.
- **Ritim okuma** (`T.gridFit`, `T.played`): vuruş başına dörtlük, sekizlik, onaltılık, üçleme; aile bütün cümleden (Viterbi), ölçüt çalanın kendi oynaması, sabit gecikme ve
  yavaş kayma ayıklanır. "Hafif düzelt" sapmanın %40'ını bırakır, "Çaldığım gibi" birebir (1/20 tık) yazar; yalnız ölçü başından bir an önce basılan nota çizgiye alınır.
  Kâğıda (`T.paper`) hep oturmuş hâli gider; MIDI'ye olduğu gibi.
- **Veri**: notanın dördüncü sayısı basış şiddeti olabilir (`[tık, uzunluk, nota, 0–1]`); yoksa eskisi gibi. Tık artık kesirli olabilir.
- **Akor ekranı**: klavyede basılan akorun adı (`T.nameCh`) satırda çıkar, dokununca ya da Enter ile konur; R ile akorlar çalarken yazılır.
- Klavyeden: R yazar / bitirir, ⇧R yeniden.

## Seçim ve ölçü işleri (D5, D15, 1 Ocak 2027)

- **Seç** (`SE`, `#tSel`; bilgisayarda ⇧ + sürükle): notaları çevrele, birlikte kaydır. Satırda ▲▼ gamda basamak, ◀▶ ızgara adımı, yarım ses, oktav, arkasına bir daha, yerine oturt,
  kopyala, sil. Gam dışı nota kaymasını korur. Klavyede oklar, ⇧ oktav, ⌥ yarım ses, ⌘D, ⌘C / ⌘V (başka parçaya da), ⌘A, Sil, Esc.
- **Ölçü menüsü**: bütün katmanlarıyla önüne boş ölçü, arkasına bir daha, çıkar (`T.insBars`, `T.dupBars`, `T.delBars`); döngü seçiliyse o ölçüler birlikte.
- Parça dosyası ve ses kaydı sayfanın üstüne bırakılınca açılır.
